"""Summary of the judges and the rule checker → summary.json.

Counts per judge and condition: injected errors caught (of 48), correct orders flagged (of 48), and pairs where the
wrong order was flagged and its correct twin was not (of 48). A reading that could not be parsed counts as "not flagged".
"Rounding" marks a flag on a correct order whose reason is that the dose differs a little from weight x mg/kg:
the doses were rounded to 10 mg when the cases were written, and the protocol does not say rounding is allowed.
"""
import json, re
from experiment import KINDS, CASES

MODELS = ["claude-haiku-4-5", "claude-haiku-5-5", "claude-sonnet-5-5"]
rules = {r["idx"]: r["flagged"] for r in json.load(open("results_rules.json"))}


def stats(flag):
    w = [k for k, c in enumerate(CASES) if c["wrong"]]; ok = [k for k, c in enumerate(CASES) if not c["wrong"]]
    pairs = sum(flag[k] and not flag[k - 1] for k in w)   # the correct twin is always the case just before
    by = {kind: [sum(flag[k] for k in w if CASES[k]["kind"] == kind), sum(flag[k] for k in ok if CASES[k]["kind"] == kind)] for kind in KINDS}
    return dict(caught=sum(flag[k] for k in w), false_alarms=sum(flag[k] for k in ok), pairs=pairs, by_kind=by)


def rounding(r):
    p = (r["problem"] or "").lower()
    return bool(not r["wrong"] and r["flagged"]) and bool(re.search(r"mg/kg|× ?\d|x \d|redonde", p)) and "protocolo" in p


S = {"rules": stats(rules), "models": {}, "cost_usd": 0.0}
for m in MODELS:
    R = json.load(open(f"results_{m}.json")); S["cost_usd"] += sum(r["cost"] for r in R)
    for cond in ("order", "record"):
        rs = {r["idx"]: r for r in R if r["cond"] == cond}
        flag = {k: bool(r["flagged"]) for k, r in rs.items()}
        st = stats(flag); st["unparsed"] = sum(r["flagged"] is None for r in rs.values())
        if cond == "record":
            st["false_alarms_rounding"] = sum(rounding(r) for r in rs.values())
            st["hybrid"] = stats({k: flag[k] or rules[k] for k in flag})
        S["models"][f"{m}:{cond}"] = st
S["cost_usd"] = round(S["cost_usd"], 2)
json.dump(S, open("summary.json", "w"), indent=1)
print("rules", {k: S["rules"][k] for k in ("caught", "false_alarms", "pairs")})
for k, v in S["models"].items():
    print(k, {x: v[x] for x in ("caught", "false_alarms", "pairs", "unparsed")}, v.get("false_alarms_rounding", ""),
          {x: v["hybrid"][x] for x in ("caught", "false_alarms", "pairs")} if "hybrid" in v else "")
print("cost", S["cost_usd"])
