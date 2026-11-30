# Dots and commas

140 invented lines with Colombian amounts written in 14 ways, read by three models with two prompts.
Round 1 (cases 0-99) ran once; round 2 (cases 100-139, thousands written with commas) ran four times. 1,560 readings.

- `experiment.py MODEL [ROUND]` — builds the lines and runs the readings → `results_MODEL*.json` (full answers). `--show` prints every line
- `analyze.py` — counts and the wrong readings → `summary.json`
- `figure.py` — the figure of the note

Every line is invented. Calls go through `../llm.py`.
