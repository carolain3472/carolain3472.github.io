"""Three ways to give the same 15 notes to a model, on 30 questions.
  rag  : the notes cut into paragraphs; a word search (BM25) returns the closest ones, up to BUDGET words
  wiki : a model compiles the notes into linked topic pages once; at question time the model reads the index,
         picks pages, and answers with them, up to BUDGET words
  guiada: the same, with a wiki compiled from a prompt that hinted the topics of the questions (see COMPILE)
  todo : the 15 notes complete (about 16,000 words), as a reference
Usage: python3 experiment.py compile | MODEL
"""
import sys, json, re, math, unicodedata, collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".."); from llm import ask
from questions import Q
D = json.load(open("corpus.json"))
BUDGET = 2500   # words of context for rag and wiki (about 15 % of the corpus)

def doc(s): return f"### Nota [{s}]: {D[s]['title']} (publicada {D[s]['date']})\n\n{D[s]['text']}"
ALL = "\n\n".join(doc(s) for s in D)

# ---------- rag
def norm(w): return unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode()
STOP = set(norm(w) for w in "de la que el en y a los del se las por un para con no una su al lo como mas pero sus le ya o este si porque esta entre cuando muy sin sobre tambien me hasta hay donde quien desde todo nos durante todos uno les ni contra otros ese eso ante ellos e esto mi antes algunos que unos yo otro otras otra el tanto esa estos mucho cual poco ella estar estas algunas algo nosotros es son fue era ser ha han cada cuantas cuantos cuanto cuanta en".split())
def toks(t): return [w for w in re.findall(r"[a-z0-9]+", norm(t)) if w not in STOP]
CHUNKS = []
for s in D:
    cur = []
    for p in [p for p in re.split(r"\n\s*\n", D[s]["text"]) if p.strip()]:
        if cur and len(" ".join(cur).split()) + len(p.split()) > 180: CHUNKS.append((s, "\n\n".join(cur))); cur = []
        cur.append(p)
    if cur: CHUNKS.append((s, "\n\n".join(cur)))
TT = [toks(D[s]["title"] + " " + c) for s, c in CHUNKS]
DF = collections.Counter(w for t in TT for w in set(t)); AVG = sum(map(len, TT)) / len(TT)
def bm25(q, k1=1.5, b=0.75):
    qt = toks(q); out = []
    for i, t in enumerate(TT):
        tf = collections.Counter(t)
        out.append(sum(math.log(1 + (len(TT) - DF[w] + .5) / (DF[w] + .5)) * tf[w] * (k1 + 1) / (tf[w] + k1 * (1 - b + b * len(t) / AVG)) for w in qt if w in tf))
    return out
def rag_context(q):
    sc = bm25(q); used, parts, picked = 0, [], []
    for i in sorted(range(len(CHUNKS)), key=lambda i: -sc[i]):
        s, c = CHUNKS[i]; n = len(c.split())
        if used + n > BUDGET: continue
        parts.append(f"### Fragmento de la nota [{s}]: {D[s]['title']} (publicada {D[s]['date']})\n\n{c}"); used += n; picked.append(i)
    return "\n\n".join(parts), picked

# ---------- wiki
# The first version of this prompt listed example topics that matched the questions. That wiki is kept as
# wiki_guiada.json and run as a separate arm ("guiada"), because it answers another question: what happens when
# whoever builds the wiki already knows what will be asked.
COMPILE = """Vas a convertir un conjunto de notas en una wiki interna para que otro modelo responda preguntas con ella.
Escribe en español entre 20 y 30 páginas:
- una página por nota, con lo esencial y TODOS los números importantes tal como aparecen (no redondees ni cambies cifras);
- y páginas de temas que crucen varias notas, los que tú consideres útiles.
Cada página tiene como máximo 220 palabras y este formato exacto:

=== PAGINA: identificador-corto
TITULO: ...
RESUMEN: una línea
FUENTES: identificadores de las notas, separados por comas
ENLACES: identificadores de otras páginas relacionadas, separados por comas

texto de la página, citando la nota entre corchetes, por ejemplo [hidden-order]

Escribe solo las páginas, nada más."""
def compile_wiki():
    out, ms, cost = ask(ALL, COMPILE, "claude-sonnet-5-5")
    pages = {}
    for blk in re.split(r"^=== PAGINA:\s*", out, flags=re.M)[1:]:
        pid, rest = blk.split("\n", 1); f = dict(re.findall(r"^(TITULO|RESUMEN|FUENTES|ENLACES):\s*(.*)$", rest, re.M))
        body = re.split(r"^ENLACES:.*$", rest, maxsplit=1, flags=re.M)[-1].strip()
        pages[pid.strip()] = dict(title=f.get("TITULO", ""), summary=f.get("RESUMEN", ""), sources=f.get("FUENTES", ""), links=f.get("ENLACES", ""), body=body)
    json.dump(dict(pages=pages, raw=out, cost=cost, ms=ms), open("wiki.json", "w"), ensure_ascii=False, indent=1)
    print(len(pages), "pages", sum(len(p["body"].split()) for p in pages.values()), "words  cost", round(cost, 3))

PICK = """Tienes el índice de una wiki interna. Escoge las páginas que hay que leer para responder la pregunta.
Responde solo con JSON: {"paginas": ["id", "id", ...]}, de la más útil a la menos útil, máximo 12."""
def wiki_context(q, model, f="wiki.json"):
    W = json.load(open(f))["pages"]
    idx = "\n".join(f"- {k}: {p['title']}. {p['summary']} (enlaces: {p['links']})" for k, p in W.items())
    out, ms, cost = ask(f"ÍNDICE\n{idx}\n\nPREGUNTA\n{q}", PICK, model)
    m = re.search(r"\{.*\}", out, re.S)
    try: ids = [i for i in json.loads(m.group(0))["paginas"] if i in W]
    except Exception: ids = []
    used, parts, picked = 0, [], []
    for i in ids:
        n = len(W[i]["body"].split())
        if used + n > BUDGET: continue
        parts.append(f"### Página [{i}]: {W[i]['title']} (fuentes: {W[i]['sources']})\n\n{W[i]['body']}"); used += n; picked.append(i)
    return "\n\n".join(parts), picked, cost, ms

SYSTEM = """Respondes preguntas sobre las notas publicadas de una investigadora, usando solo el material que se te da.
Sé breve y concreto. Da los números exactos que aparezcan. Cita entre corchetes la nota de donde sale cada dato.
Si el material no alcanza para responder, dilo."""

def run(job):
    model, arm, k = job; typ, q, pts = Q[k]; extra_cost = extra_ms = 0
    if arm == "rag": ctx, picked = rag_context(q); picked = [CHUNKS[i][0] for i in picked]
    elif arm == "wiki": ctx, picked, extra_cost, extra_ms = wiki_context(q, model)
    elif arm == "guiada": ctx, picked, extra_cost, extra_ms = wiki_context(q, model, "wiki_guiada.json")
    else: ctx, picked = ALL, list(D)
    out, ms, cost = ask(f"MATERIAL\n\n{ctx}\n\nPREGUNTA\n{q}", SYSTEM, model)
    return dict(model=model, arm=arm, q=k, type=typ, question=q, context_words=len(ctx.split()), picked=picked,
                answer=out, ms=ms + extra_ms, cost=cost + extra_cost)

if __name__ == "__main__":
    if sys.argv[1] == "compile": compile_wiki(); sys.exit()
    if sys.argv[1] == "--show":
        for k in (0, 16):
            print(Q[k][1]); c, p = rag_context(Q[k][1]); print("RAG picked", [CHUNKS[i][0] for i in p], len(c.split()), "words\n")
        print(len(CHUNKS), "chunks"); sys.exit()
    model = sys.argv[1]
    jobs = [(model, arm, k) for arm in ("rag", "wiki", "guiada", "todo") for k in range(len(Q))]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(run, jobs))
    json.dump(R, open(f"answers_{model}.json", "w"), ensure_ascii=False, indent=1)
    print(model, "cost", round(sum(r["cost"] for r in R), 3), "empty", sum(not r["answer"] for r in R))
