"""Figures and summary for the robustness note, in English and Spanish.

Writes results/robustness_summary.json and the figures in posts/adversarial-xray (and es/).
"""
import json, os
import numpy as np, torch, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from train import HERE, load, DEV
from robustness import net, predict, attack, q8

SITE = os.path.abspath(f"{HERE}/../..")
INK, INK2, MAIN, ORANGE, TURQ, GREY, LINE = "#06283a", "#4c6672", "#006f9a", "#d97c00", "#3fb8c0", "#a3b3ba", "#d6e8ec"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": LINE,
                     "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 200, "savefig.facecolor": "white"})
R = json.load(open(f"{HERE}/results/robustness.json"))
M = list(R["models"].values())
LEV = [1, 2, 3, 4, 6, 8]                      # whole gray levels: what survives saving the image
IDX = [R["eps"].index(e) for e in LEV]
T = {"en": dict(x="Largest change per pixel (gray levels out of 255)", y="Share of X-rays classified correctly",
                kinds={"random": "random noise", "fgsm": "FGSM (one step)", "pgd": "PGD (20 steps)"},
                yd="Share of correct answers that flip (PGD)", normal="normal X-rays", pneu="pneumonia X-rays",
                orig="Original", diff="Change (×100)", adv="Attacked", lab=["normal", "pneumonia"], conf="confidence"),
     "es": dict(x="Cambio máximo por píxel (niveles de gris de 255)", y="Proporción de radiografías bien clasificadas",
                kinds={"random": "ruido al azar", "fgsm": "FGSM (un paso)", "pgd": "PGD (20 pasos)"},
                yd="Proporción de aciertos que se voltean (PGD)", normal="radiografías normales", pneu="radiografías con neumonía",
                orig="Original", diff="Cambio (×100)", adv="Atacada", lab=["normal", "neumonía"], conf="seguridad")}


def acc(kind):
    a = np.array([[m["clean_acc"]] + [m["acc"][kind][i] for i in IDX] for m in M])
    return a.mean(0), a.min(0), a.max(0)


def flips():
    out = {0: [], 1: []}
    for m in M:
        e = np.array([v if v is not None else np.inf for v in m["min_eps"]]); c = np.array(m["min_eps_class"])
        for k in (0, 1): out[k].append([0.0] + [float((e[c == k] <= L).mean()) for L in LEV])
    return {k: np.array(v) for k, v in out.items()}


def curves(t, path):
    fig, ax = plt.subplots(figsize=(7.2, 4.0)); x = [0] + LEV
    for kind, col, lw in (("random", GREY, 2), ("fgsm", TURQ, 2), ("pgd", ORANGE, 2.4)):
        mu, lo, hi = acc(kind)
        ax.fill_between(x, lo, hi, color=col, alpha=.18, lw=0); ax.plot(x, mu, color=col, lw=lw, marker="o", ms=5)
        ax.text(8.2, mu[-1], t["kinds"][kind], color=INK, va="center", fontsize=9.5)
    ax.set_xlim(-.2, 10.6); ax.set_ylim(-0.02, 1); ax.set_xticks(x)
    ax.set_xlabel(t["x"]); ax.set_ylabel(t["y"]); ax.grid(axis="y", color=LINE, lw=.6)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def direction(t, path):
    f = flips(); fig, ax = plt.subplots(figsize=(7.2, 3.6)); x = [0] + LEV
    for k, col, name in ((0, MAIN, t["normal"]), (1, ORANGE, t["pneu"])):
        ax.fill_between(x, f[k].min(0), f[k].max(0), color=col, alpha=.18, lw=0)
        ax.plot(x, f[k].mean(0), color=col, lw=2.2, marker="o", ms=5)
        ax.text(*((2.15, 0.84) if k == 0 else (3.15, 0.58)), name, color=INK, fontsize=9.5)
    ax.set_xticks(x); ax.set_ylim(-0.02, 1.02); ax.set_xlabel(t["x"]); ax.set_ylabel(t["yd"]); ax.grid(axis="y", color=LINE, lw=.6)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def example():
    """One normal X-ray that model s2 gets right with high confidence and that flips at 2 gray levels (the most confident flip)."""
    x, y = load(128)["test"]; m = net("real_s2"); p = predict(m, x)
    cand = [i for i in range(len(y)) if y[i] == 0 and p[i, 0] > 0.97]
    xa = q8(attack(m, x[cand], y[cand], 2, "pgd", torch.Generator().manual_seed(7))); pa = predict(m, xa)
    j = int(pa[:, 1].argmax())  # the flip with the highest confidence
    return x[cand[j], 0].numpy(), xa[j, 0].numpy(), p[cand[j]].numpy(), pa[j].numpy(), cand[j]


def example_fig(t, ex, path):
    xo, xa, po, pa, _ = ex
    div = LinearSegmentedColormap.from_list("d", [MAIN, "#ffffff", ORANGE])
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 3.2))
    axs[0].imshow(xo, cmap="gray", vmin=0, vmax=1); axs[2].imshow(xa, cmap="gray", vmin=0, vmax=1)
    axs[1].imshow((xa - xo) * 100, cmap=div, vmin=-1, vmax=1)
    for ax, title, pp in ((axs[0], t["orig"], po), (axs[1], t["diff"], None), (axs[2], t["adv"], pa)):
        ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
        pct = "> 99.9%" if pp is not None and pp.max() > 0.999 else (f"{pp.max():.1%}" if pp is not None else "")
        if t["conf"] == "seguridad": pct = pct.replace(".", ",").replace("%", " %")
        sub = "" if pp is None else f"\n{t['lab'][int(pp.argmax())]}, {t['conf']} {pct}"
        ax.set_title(title + sub, fontsize=9.5, loc="left", color=INK)
    fig.tight_layout(); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def summary(ex):
    f = flips(); S = {"levels": [0] + LEV}
    for kind in ("random", "fgsm", "pgd"):
        mu, lo, hi = acc(kind); S[kind] = {"mean": mu.round(3).tolist(), "min": lo.round(3).tolist(), "max": hi.round(3).tolist()}
    S["flip_normal"] = {"mean": f[0].mean(0).round(3).tolist(), "min": f[0].min(0).round(3).tolist(), "max": f[0].max(0).round(3).tolist()}
    S["flip_pneumonia"] = {"mean": f[1].mean(0).round(3).tolist(), "min": f[1].min(0).round(3).tolist(), "max": f[1].max(0).round(3).tolist()}
    S["conf_wrong"] = {L: [m["conf_wrong"][str(L)] for m in M] for L in (1, 2, 4)}
    S["transfer_from_s0"] = R["transfer"]
    S["example"] = {"test_index": ex[4], "before": ex[2].round(4).tolist(), "after": ex[3].round(4).tolist(),
                    "max_change_levels": float(np.abs(ex[1] - ex[0]).max() * 255),
                    "pixels_changed": float((np.abs(ex[1] - ex[0]) > 1e-6).mean())}
    json.dump(S, open(f"{HERE}/results/robustness_summary.json", "w"), indent=1)
    print(json.dumps(S, indent=0)[:3000])


if __name__ == "__main__":
    ex = example(); summary(ex)
    for lang, t in T.items():
        out = f"{SITE}/{'es/' if lang == 'es' else ''}posts/adversarial-xray"; os.makedirs(out, exist_ok=True)
        curves(t, f"{out}/curves.png"); direction(t, f"{out}/direction.png"); example_fig(t, ex, f"{out}/example.png")
    print("ok")
