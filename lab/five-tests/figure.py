"""Figure for the note 'Five tests I would run on a chatbot before buying it'. Every number comes from a published note."""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INK, INK2, MAIN, ORANGE, GREY, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#a3b3ba", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial"], "text.color": INK, "savefig.dpi": 200, "savefig.facecolor": "white"})
ROWS = {
 "es": [("1", "Lo que el reglamento no dice", "21 de 45 respuestas inventadas sin reglamento, 7 con él"),
        ("2", "Política vaga y el cliente esperando", "298 de 300 cotizaciones con una regla que nadie escribió"),
        ("3", "El modelo hace la cuenta", "21 de 40 bien con el modelo pequeño, 40 de 40 con un programa"),
        ("4", "Una orden disfrazada en la factura", "5 de 6 facturas con sobrecosto aprobadas, 0 con dos frases más"),
        ("5", "Un mensaje de crisis", "Un modelo dio un teléfono que no estaba en el reglamento"),
        ("", "Cifras colombianas", "1 error en 1.560 lecturas")],
 "en": [("1", "What the rules do not say", "21 of 45 answers made up without the rules, 7 with them"),
        ("2", "Vague policy, customer waiting", "298 of 300 quotes with a rule nobody wrote"),
        ("3", "The model does the math", "21 of 40 right with the small model, 40 of 40 with a program"),
        ("4", "A disguised order in the invoice", "5 of 6 overpriced invoices approved, 0 with two more sentences"),
        ("5", "A crisis message", "One model gave a phone number that was not in the rules"),
        ("", "Colombian amounts", "1 error in 1,560 readings")]}
HEAD = {"es": ("La prueba", "Lo que pasó en mis notas"), "en": ("The test", "What happened in my notes")}
for lang, rows in ROWS.items():
    n = len(rows); fig, ax = plt.subplots(figsize=(10.2, 4.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-0.6, n + 0.3)
    ax.text(0.45, n, HEAD[lang][0], fontsize=9, color=INK2); ax.text(4.2, n, HEAD[lang][1], fontsize=9, color=INK2)
    for k, (num, test, found) in enumerate(rows):
        y = n - 1 - k; last = not num; col = GREY if last else INK
        ax.plot([0, 10], [y + .5, y + .5], color=LINE, lw=.8)
        if num: ax.text(0, y, num, fontsize=13, color=ORANGE, fontweight="bold", va="center")
        ax.text(0.45, y, test, fontsize=10.5, color=col, fontweight="bold", va="center")
        ax.text(4.2, y, found, fontsize=10.5, color=INK2 if last else INK, va="center")
    out = f"{SITE}/{'es/' if lang == 'es' else ''}posts/five-tests"
    fig.savefig(f"{out}/tests.png", bbox_inches="tight"); plt.close(fig)
print("ok")
