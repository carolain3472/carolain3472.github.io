"""Figure for the grader note: the 27 'false statement' flags, checked by hand, by arm."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INK, INK2, MAIN, ORANGE, GREY, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#a3b3ba", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial"], "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK, "savefig.dpi": 200, "savefig.facecolor": "white"})
F = json.load(open("false_flags.json"))
ARMS = ["rag", "wiki", "guiada", "todo"]
CL = [("cierto", GREY), ("sin_fuente", INK2), ("error", ORANGE)]
T = {"es": dict(rows=["Fragmentos (RAG)", "Wiki", "Wiki armada sabiendo\nlas preguntas", "Las 15 notas completas"],
                cl={"cierto": "El dato está en las notas", "sin_fuente": "Afirmación sin respaldo", "error": "Error de verdad"},
                x="Respuestas que el calificador marcó con un dato falso (27 de 240), revisadas a mano"),
     "en": dict(rows=["Chunks (RAG)", "Wiki", "Wiki built knowing\nthe questions", "All 15 notes"],
                cl={"cierto": "The detail is in the notes", "sin_fuente": "Unsupported claim", "error": "Real error"},
                x="Answers the grader flagged with a false detail (27 of 240), checked by hand")}
for lang, t in T.items():
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    for y, arm in enumerate(ARMS[::-1]):
        left = 0
        for c, col in CL:
            n = sum(1 for k, v in F.items() if k.split("|")[1] == arm and v["clase"] == c)
            if n:
                ax.barh(y, n, left=left, height=.56, color=col, edgecolor="white", linewidth=2, label=t["cl"][c] if y == 0 or True else None)
                ax.text(left + n / 2, y, str(n), ha="center", va="center", fontsize=10, color="white" if c != "cierto" else INK, fontweight="bold")
                left += n
    h, l = ax.get_legend_handles_labels(); seen = {}
    for hh, ll in zip(h, l): seen.setdefault(ll, hh)
    ax.legend([seen[t["cl"][c]] for c, _ in CL], [t["cl"][c] for c, _ in CL], ncol=3, frameon=False, fontsize=9.5,
              loc="lower left", bbox_to_anchor=(0, 1.0), handlelength=1.2)
    ax.set_yticks(range(4)); ax.set_yticklabels(t["rows"][::-1], fontsize=10.5)
    ax.set_xlim(0, 8.5); ax.set_xticks(range(0, 9, 2)); ax.set_xlabel(t["x"], fontsize=9)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE); ax.tick_params(left=False)
    fig.tight_layout()
    d = os.path.join(SITE, "es/posts/grader-check" if lang == "es" else "posts/grader-check"); os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, "flags.png")); plt.close(fig)
print("ok")
