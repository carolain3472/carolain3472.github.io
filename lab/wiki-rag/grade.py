"""Grades each answer against the reference points of its question, one point at a time, and flags false statements.
The grader is Sonnet 5.5 and sees the question, the points and the answer; it does not know which arm produced it.
Usage: python3 grade.py MODEL"""
import sys, json, re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".."); from llm import ask
from questions import Q
SYSTEM = """Calificas respuestas a preguntas sobre unas notas de investigación. Recibes la pregunta, los puntos que debe contener una respuesta completa y la respuesta.
Para cada punto, decide si la respuesta lo dice (con otras palabras está bien; los números tienen que coincidir).
Marca también si la respuesta afirma algún dato concreto que contradice los puntos o que es claramente inventado.
Responde solo con JSON: {"puntos": [true o false, uno por punto, en orden], "falso": true o false, "cual": "el dato falso, o null"}"""
def grade(r):
    typ, q, pts = Q[r["q"]]
    p = f"PREGUNTA\n{q}\n\nPUNTOS\n" + "\n".join(f"{i+1}. {x}" for i, x in enumerate(pts)) + f"\n\nRESPUESTA\n{r['answer']}"
    out, ms, cost = ask(p, SYSTEM, "claude-sonnet-5-5")
    m = re.search(r"\{.*\}", out, re.S)
    try: j = json.loads(m.group(0)); ok = [bool(x) for x in j["puntos"]][:len(pts)]; ok += [False] * (len(pts) - len(ok))
    except Exception: j, ok = {}, None
    return {**r, "points": ok, "false": j.get("falso"), "false_what": j.get("cual"), "grade_cost": cost}
if __name__ == "__main__":
    m = sys.argv[1]; R = json.load(open(f"answers_{m}.json"))
    with ThreadPoolExecutor(6) as ex: G = list(ex.map(grade, R))
    json.dump(G, open(f"graded_{m}.json", "w"), ensure_ascii=False, indent=1)
    print(m, "ungraded", sum(g["points"] is None for g in G), "cost", round(sum(g["grade_cost"] for g in G), 3))
