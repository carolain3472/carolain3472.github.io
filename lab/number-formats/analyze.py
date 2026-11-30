"""Counts by format, model and prompt → summary.json, and every wrong reading printed in full."""
import json, glob, collections
R = [r for f in sorted(glob.glob("results_*.json")) for r in json.load(open(f))]
by = collections.defaultdict(lambda: [0, 0])
for r in R:
    for k in (("format", r["format"]), ("model", r["model"]), ("system", r["system"])):
        by[k][0] += r["ok"]; by[k][1] += 1
wrong = [{k: r[k] for k in ("model", "system", "format", "text", "true", "read", "raw")} for r in R if not r["ok"]]
S = dict(readings=len(R), correct=sum(r["ok"] for r in R), cost_usd=round(sum(r["cost"] for r in R), 2),
         by={f"{a}:{b}": v for (a, b), v in by.items()}, wrong=wrong)
json.dump(S, open("summary.json", "w"), ensure_ascii=False, indent=1)
print(S["readings"], S["correct"], S["cost_usd"]); [print(w) for w in wrong]
