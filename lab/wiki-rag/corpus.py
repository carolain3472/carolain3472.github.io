"""Builds the corpus: the 15 published notes in Spanish, as plain text (no front matter, HTML, code or image markup)."""
import re, os, json, glob
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DOCS = {}
for f in sorted(glob.glob(f"{SITE}/es/posts/*/index.qmd")):
    slug = f.split("/")[-2]; t = open(f).read()
    fm, body = t.split("---", 2)[1], t.split("---", 2)[2]
    title = re.search(r'^title:\s*"(.*)"', fm, re.M).group(1); date = re.search(r"^date:\s*(\S+)", fm, re.M).group(1)
    body = re.sub(r"```\{=html\}.*?```", "", body, flags=re.S)
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    body = re.sub(r":::.*?\n", "", body)
    body = re.sub(r"!\[(.*?)\]\(.*?\)(\{.*?\})?", r"[Figura: \1]", body, flags=re.S)
    body = re.sub(r"<[^>]+>", "", body)
    body = re.sub(r"\[([^\]]+)\]\((?!http)[^)]*\)", r"\1", body)   # internal links -> text
    body = re.sub(r"\[@[^\]]+\]|@\w+", "", body)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    DOCS[slug] = {"title": title, "date": date, "text": body}
if __name__ == "__main__":
    json.dump(DOCS, open("corpus.json", "w"), ensure_ascii=False, indent=1)
    print(len(DOCS), "docs", sum(len(d["text"].split()) for d in DOCS.values()), "words")
