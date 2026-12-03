# Clinical judge with injected errors

48 invented patients, each with a correct medication order and a copy with one injected error (six kinds, eight each).
Three models review the 96 orders as a hospital pharmacist, seeing only the order or the order with the record and protocol.
A rule checker reviews the same orders; it deliberately has no rule for the sixth kind (dose repeated too early).
The protocol is a simplification written for this test, not a clinical guideline.

- `experiment.py --show | --rules | MODEL` — builds the cases, runs the rule checker or a model → `results_*.json` (full answers)
- `analyze.py` — caught, false alarms, pairs, and the rule + model combination → `summary.json`
- `figure.py` — the figure of the note

Calls go through `../llm.py`. Inspired by the paired fault-injection design of Ghafouri (2026), arXiv 2611.33012.
