# Chunks or a wiki?

Code and data for the note "Chunks or a wiki? 30 questions about 15 documents and four ways of giving them to a model".

| File | What it is |
|---|---|
| `corpus.py` → `corpus.json` | The 15 published notes in Spanish, as plain text |
| `questions.py` | 30 questions (15 single-note, 15 multi-note) and the reference points for each |
| `experiment.py` | The four arms: `rag` (BM25 over ~180-word chunks, 2,500 words), `wiki`, `guiada` and `todo`; `compile` builds the wiki |
| `wiki.json` | Wiki compiled by Sonnet 5.5 with a neutral prompt (25 pages) |
| `wiki_guiada.json` | First wiki, from a prompt whose example topics matched the questions (28 pages). Kept as its own arm |
| `answers_MODEL.json` | 120 answers per model, with the context size and the chunks or pages used |
| `grade.py` → `graded_MODEL.json` | Point-by-point grading by Sonnet 5.5 |
| `regrade_varias.json` | Second grading pass on the multi-note answers (373 of 390 points agree) |
| `manual.json` | The 17 disagreeing points, decided by reading the answer |
| `false_flags.py` / `false_flags.json` | The 27 answers the grader flagged as containing a false detail, checked by hand against the notes (21 true, 5 real errors, 1 unsupported) |
| `figure_grader.py` | Figure `flags.png` for the note on the grader |
| `analyze.py` → `summary.json` | Summary by model, arm and question type |
| `figure.py` | The figure |

Run: `python3 corpus.py`, `python3 experiment.py compile`, `python3 experiment.py claude-haiku-5-5`, `python3 grade.py claude-haiku-5-5`, `python3 analyze.py`, `python3 figure.py`. Model calls go through `../llm.py`.
