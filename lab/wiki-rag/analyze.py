"""Summary: share of reference points covered and complete answers, by model, arm and type.\nThe grader's 'false statement' flag is not used: it only saw the reference points, not the notes, and flagged many true details."""
import json
from questions import Q
MAN = json.load(open("manual.json"))
S = {}
for m in ["claude-haiku-4-5", "claude-haiku-5-5"]:
    G = json.load(open(f"graded_{m}.json"))
    for x in G:   # apply the manual resolution of the points where two grading passes disagreed
        x["points"] = [MAN.get(f"{m}|{x['arm']}|{x['q']}|{i}", p) for i, p in enumerate(x["points"])]
    for arm in ["rag", "wiki", "guiada", "todo"]:
        for typ in ["una", "varias", "all"]:
            g = [x for x in G if x["arm"] == arm and (typ == "all" or x["type"] == typ)]
            pts = sum(sum(x["points"]) for x in g); tot = sum(len(x["points"]) for x in g)
            S[f"{m}|{arm}|{typ}"] = dict(n=len(g), points=pts, total=tot, share=round(pts / tot, 3),
                complete=sum(all(x["points"]) for x in g),
                words=round(sum(x["context_words"] for x in g) / len(g)), cost=round(sum(x["cost"] for x in g), 3),
                sec=round(sum(x["ms"] for x in g) / len(g) / 1000, 1))
json.dump(S, open("summary.json", "w"), ensure_ascii=False, indent=1)
for k, v in S.items(): print(f"{k:32s} pts {v['points']:3d}/{v['total']:3d} {v['share']:.2f}  complete {v['complete']:2d}/{v['n']}  words {v['words']}  cost {v['cost']}  s {v['sec']}")
