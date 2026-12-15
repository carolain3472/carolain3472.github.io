"""The grader's 'false statement' flag, checked by hand against the notes (corpus.json).
27 of 240 answers were flagged. Each one is classified:
  cierto     : the flagged detail is in the notes; the grader flagged it because it was not among the reference points
  error      : the answer really says something wrong
  sin_fuente : not a wrong number, but a claim the notes do not support
Usage: python3 false_flags.py"""
import json
H = {  # model|arm|question -> (class, what I checked)
 "claude-haiku-4-5|rag|2": ("cierto", "number-formats: the other two models read the line well; the prompt said the comma separates decimals"),
 "claude-haiku-4-5|rag|13": ("cierto", "chatbot-i-dont-know: 45 questions"),
 "claude-haiku-4-5|rag|17": ("cierto", "calibration-shift: models say 97 % and are right 88 %"),
 "claude-haiku-4-5|wiki|3": ("cierto", "who-does-the-math: 21, 37 and 40 of 40"),
 "claude-haiku-4-5|wiki|16": ("error", "names saliency-checks and asks-first as the author's own errors; the right notes are negative-result, clinical-judge, fire-watch, number-formats"),
 "claude-haiku-4-5|wiki|20": ("cierto", "clinical-judge: Haiku 5.5 flagged 33 of 48 wrong orders and 20 of 48 correct ones"),
 "claude-haiku-4-5|wiki|23": ("cierto", "scanner-shortcut: without the spot, 0,90 and 0,50"),
 "claude-haiku-4-5|guiada|4": ("error", "says the written policy had tiers by amount; it did not"),
 "claude-haiku-4-5|guiada|7": ("error", "Guided Backprop 0,05; the notes say 0,98"),
 "claude-haiku-4-5|guiada|20": ("cierto", "clinical-judge: 33 of 48"),
 "claude-haiku-4-5|guiada|21": ("cierto", "chatbot-i-dont-know and asks-first are the right notes"),
 "claude-haiku-4-5|guiada|23": ("cierto", "calibration, scanner and adversarial figures are in the notes"),
 "claude-haiku-4-5|todo|0": ("cierto", "hidden-order: differences under 20 %"),
 "claude-haiku-4-5|todo|9": ("cierto", "negative-result: p = 0,06, against the model without extra training"),
 "claude-haiku-4-5|todo|20": ("error", "says the reduction was 7-14 and that it 'detects 7'; the reductions were 14 and 12"),
 "claude-haiku-5-5|rag|11": ("cierto", "clinical-judge: the repeated doses were paracetamol or ibuprofen"),
 "claude-haiku-5-5|rag|14": ("sin_fuente", "the no-shows did not drop (true); 'the owner feels the advice does not understand her and closes the chat' is not in the notes"),
 "claude-haiku-5-5|rag|23": ("cierto", "scanner-shortcut cites Zech et al.: 0,931, 0,815, 0,861"),
 "claude-haiku-5-5|wiki|7": ("cierto", "saliency-checks: 1.026 weights in the output layer"),
 "claude-haiku-5-5|wiki|28": ("error", "says the notes mention no real projects of the author"),
 "claude-haiku-5-5|guiada|11": ("cierto", "clinical-judge: the checker caught none of the eight"),
 "claude-haiku-5-5|guiada|13": ("cierto", "chatbot-i-dont-know: with the four rules it went from 2 to 3"),
 "claude-haiku-5-5|guiada|21": ("cierto", "asks-first: the owner was simulated by a model"),
 "claude-haiku-5-5|todo|0": ("cierto", "hidden-order: the 4 not covered were rejected"),
 "claude-haiku-5-5|todo|2": ("cierto", "number-formats: other two models and three other repetitions read it well"),
 "claude-haiku-5-5|todo|9": ("cierto", "negative-result: compared against the model without extra training"),
 "claude-haiku-5-5|todo|13": ("cierto", "chatbot-i-dont-know: 2 to 3 with the four rules"),
}
if __name__ == "__main__":
    flagged = {f"{m}|{x['arm']}|{x['q']}" for m in ["claude-haiku-4-5", "claude-haiku-5-5"]
               for x in json.load(open(f"graded_{m}.json")) if x["false"]}
    assert flagged == set(H), flagged ^ set(H)
    from collections import Counter
    print(Counter(c for c, _ in H.values()))
    for arm in ["rag", "wiki", "guiada", "todo"]:
        print(arm, Counter(c for k, (c, _) in H.items() if k.split("|")[1] == arm))
    json.dump({k: dict(clase=c, nota=n) for k, (c, n) in H.items()}, open("false_flags.json", "w"), ensure_ascii=False, indent=1)
