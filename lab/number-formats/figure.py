"""Figure: one example of each format and how many readings were right."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from experiment import CASES

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INK, INK2, MAIN, ORANGE, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial"], "text.color": INK, "savefig.dpi": 200, "savefig.facecolor": "white"})
S = json.load(open("summary.json"))
EX = {"puntos_miles": "$7.917.394", "puntos_y_coma": "$5.639.790,61", "un_grupo": "$65.500", "un_grupo_sin_signo": "733.000",
      "apostrofe": "$5'188.000", "millones_palabra": "$7,8 millones", "mil_palabra": "$481 mil", "k": "133k",
      "dolares_al_lado": "USD 2,420.00 · TRM 4.161,29 · $10.070.321,80", "formato_ee_uu": "1,124,834.87 COP",
      "coma_un_grupo": "$88,000", "coma_un_grupo_csv": "631,000 COP", "coma_varios_grupos": "$5,662,895", "millones_punto": "$1.6 millones"}
T = {"es": dict(right="lecturas correctas", of="de", title="Cómo venía escrito"),
     "en": dict(right="correct readings", of="of", title="How it was written")}
order = list(dict.fromkeys(c["format"] for c in CASES))
for lang, t in T.items():
    fig, ax = plt.subplots(figsize=(8.2, 5.6)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(-0.6, len(order) + 0.4)
    ax.text(0, len(order), t["title"], fontsize=9, color=INK2); ax.text(10, len(order), t["right"], fontsize=9, color=INK2, ha="right")
    for k, f in enumerate(order):
        y = len(order) - 1 - k; ok, n = S["by"][f"format:{f}"]
        ax.plot([0, 10], [y - .5, y - .5], color=LINE, lw=.8)
        ax.text(0, y, EX[f], fontsize=11, family="monospace", va="center")
        ax.text(10, y, f"{ok} {t['of']} {n}", fontsize=10.5, va="center", ha="right",
                color=ORANGE if ok < n else INK, fontweight="bold" if ok < n else "normal")
    out = f"{SITE}/{'es/' if lang == 'es' else ''}posts/number-formats"; os.makedirs(out, exist_ok=True)
    fig.savefig(f"{out}/formats.png", bbox_inches="tight"); plt.close(fig)
print("ok")
