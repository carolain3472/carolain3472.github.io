"""Figure: errors caught and correct orders flagged, for the rule checker and each judge in each condition."""
import json, os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
INK, INK2, MAIN, ORANGE, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial"], "font.size": 10, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK, "axes.edgecolor": LINE, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 200, "savefig.facecolor": "white"})
S = json.load(open("summary.json"))
NAMES = {"claude-haiku-4-5": "Haiku 4.5", "claude-haiku-5-5": "Haiku 5.5", "claude-sonnet-5-5": "Sonnet 5.5"}
T = {"es": dict(rules="Verificador de reglas", order="solo la orden", record="con historia y protocolo",
                caught="errores detectados (de 48)", fa="órdenes correctas marcadas (de 48)"),
     "en": dict(rules="Rule checker", order="order only", record="with record and protocol",
                caught="errors caught (of 48)", fa="correct orders flagged (of 48)")}
for lang, t in T.items():
    rows = [(t["rules"], S["rules"])]
    for cond in ("order", "record"):
        rows += [(f"{NAMES[m]}, {t[cond]}", S["models"][f"{m}:{cond}"]) for m in NAMES]
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    for i, (name, s) in enumerate(rows):
        y = len(rows) - 1 - i - (0.5 if i == 0 else 0) * 0 - (0.4 if i >= 4 else 0) - (0.2 if i >= 1 else 0)
        ax.barh(y + .17, s["caught"], .32, color=MAIN); ax.barh(y - .17, s["false_alarms"], .32, color=ORANGE)
        ax.text(s["caught"] + .6, y + .17, str(s["caught"]), va="center", fontsize=8.5)
        ax.text(s["false_alarms"] + .6, y - .17, str(s["false_alarms"]), va="center", fontsize=8.5)
        ax.text(-1, y, name, ha="right", va="center", fontsize=9.5)
    ax.set_xlim(0, 52); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.grid(axis="x", color=LINE, lw=.6)
    ax.set_xticks([0, 12, 24, 36, 48])
    h = [plt.Rectangle((0, 0), 1, 1, color=MAIN), plt.Rectangle((0, 0), 1, 1, color=ORANGE)]
    ax.legend(h, [t["caught"], t["fa"]], loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=2, frameon=False, fontsize=9)
    out = f"{SITE}/{'es/' if lang == 'es' else ''}posts/clinical-judge"; os.makedirs(out, exist_ok=True)
    fig.savefig(f"{out}/judges.png", bbox_inches="tight"); plt.close(fig)
print("ok")
