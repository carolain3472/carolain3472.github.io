"""Figure: share of reference points covered in the questions that need several notes, by arm and model."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INK, INK2, MAIN, ORANGE, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial"], "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK, "savefig.dpi": 200, "savefig.facecolor": "white"})
S = json.load(open("summary.json"))
ARMS = ["rag", "wiki", "guiada", "todo"]
T = {"es": dict(rows=["Fragmentos (RAG)", "Wiki", "Wiki armada sabiendo\nlas preguntas", "Las 15 notas completas"],
                x="Puntos de la respuesta de referencia que aparecen, en las 15 preguntas que necesitan varias notas", dec=","),
     "en": dict(rows=["Chunks (RAG)", "Wiki", "Wiki built knowing\nthe questions", "All 15 notes"],
                x="Reference points present in the answer, in the 15 questions that need several notes", dec=".")}
MODELS = [("claude-haiku-4-5", "Haiku 4.5", ORANGE, "o"), ("claude-haiku-5-5", "Haiku 5.5", MAIN, "s")]
for lang, t in T.items():
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    for y, arm in enumerate(ARMS[::-1]):
        ax.axhline(y, color=LINE, lw=.8, zorder=0)
        vals = [S[f"{m}|{arm}|varias"]["share"] for m, *_ in MODELS]
        ax.plot(vals, [y, y], color=LINE, lw=3, zorder=1, solid_capstyle="round")
        for (m, lab, c, mk), v in zip(MODELS, vals):
            ax.scatter(v, y, s=90, color=c, marker=mk, zorder=3, edgecolors="white", linewidths=2, label=lab if y == 0 else None)
            ax.text(v, y + .28, f"{round(v * 100)} %", ha="center", fontsize=9, color=INK2)
    ax.set_yticks(range(4)); ax.set_yticklabels(t["rows"][::-1], fontsize=10.5)
    ax.set_xlim(.4, 1.04); ax.set_ylim(-.6, 3.6)
    ax.set_xticks([.4, .6, .8, 1]); ax.set_xticklabels([f"{int(v*100)} %" for v in [.4, .6, .8, 1]])
    ax.set_xlabel(t["x"], fontsize=9)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE); ax.tick_params(left=False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5, handletextpad=.2, columnspacing=1.5)
    out = f"{SITE}/{'es/' if lang == 'es' else ''}posts/wiki-rag"; os.makedirs(out, exist_ok=True)
    fig.savefig(f"{out}/arms.png", bbox_inches="tight"); plt.close(fig)
print("ok")
