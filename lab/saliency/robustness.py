"""Adversarial robustness of the 5 PneumoniaMNIST models (128 px test set, 624 X-rays).

Budgets are L-infinity, counted in gray levels of the 8-bit image (1 level = 1/255).
For each budget we compare three perturbations of the same size:
  * random  : every pixel moves +eps or -eps at random (the same size as FGSM, no direction)
  * FGSM    : one step in the sign of the gradient of the loss (Goodfellow et al., 2015)
  * PGD     : 20 small steps with projection back into the budget, random start (Madry et al., 2018)
Every attacked image is also rounded back to 8 bits, as it would be if it were saved as PNG.

Also:
  * the smallest budget that flips each correctly classified X-ray (PGD, rounded to 8 bits),
  * which way the flips go (normal -> pneumonia or pneumonia -> normal),
  * the confidence of the model on the flipped answer,
  * transfer: X-rays attacked on model s0, shown to models s1-s4.

Writes results/robustness.json.
"""
import json, time
import numpy as np, torch, torch.nn.functional as F
from train import load, model, norm, RUNS, HERE, DEV

SEEDS = [0, 1, 2, 3, 4]
EPS = [0.25, 0.5, 1, 2, 3, 4, 6, 8]          # gray levels
STEPS, BS, BOOT = 20, 208, 1000


def net(tag):
    m = model(); m.load_state_dict(torch.load(f"{RUNS}/{tag}.pt", map_location="cpu")); return m.to(DEV).eval()


def q8(x):
    return (x * 255).round() / 255


@torch.no_grad()
def predict(m, x):
    out = [m(norm(x[i:i + BS].to(DEV))).float().softmax(1).cpu() for i in range(0, len(x), BS)]
    return torch.cat(out)


def grad(m, x, y):
    x = x.clone().to(DEV).requires_grad_(True)
    loss = F.cross_entropy(m(norm(x)), y.to(DEV), reduction="sum")
    g, = torch.autograd.grad(loss, x)
    return g.cpu()


def attack(m, x, y, eps, kind, gen):
    e = eps / 255
    out = []
    for i in range(0, len(x), BS):
        xb, yb = x[i:i + BS], y[i:i + BS]
        if kind == "random":
            s = torch.randint(0, 2, xb.shape, generator=gen).float() * 2 - 1
            xa = xb + e * s
        elif kind == "fgsm":
            xa = xb + e * grad(m, xb, yb).sign()
        else:  # pgd
            xa = (xb + (torch.rand(xb.shape, generator=gen) * 2 - 1) * e).clamp(0, 1)
            for _ in range(STEPS):
                xa = xa + (2.5 * e / STEPS) * grad(m, xa, yb).sign()
                xa = torch.min(torch.max(xa, xb - e), xb + e).clamp(0, 1)
        out.append(xa.clamp(0, 1))
    return torch.cat(out)


def boot_mean(v, rng):
    v = np.asarray(v, float)
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(BOOT)]
    return [float(v.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def main():
    x, y = load(128)["test"]
    rng = np.random.default_rng(0)
    res = {"eps": EPS, "steps": STEPS, "n": len(y), "n_pneumonia": int(y.sum()), "models": {}}
    adv0 = {}
    for s in SEEDS:
        t = time.time(); m = net(f"real_s{s}"); gen = torch.Generator().manual_seed(s)
        p0 = predict(m, x); pred0 = p0.argmax(1); ok = (pred0 == y)
        r = {"clean_acc": float(ok.float().mean()), "acc": {}, "acc_float": {}, "flip": {}, "conf_wrong": {}}
        min_eps = torch.full((len(y),), float("inf"))
        for kind in ("random", "fgsm", "pgd"):
            r["acc"][kind], r["acc_float"][kind] = [], []
            for e in EPS:
                xa = attack(m, x, y, e, kind, gen)
                pf = predict(m, xa).argmax(1)
                pa = predict(m, q8(xa)); pq = pa.argmax(1)
                r["acc_float"][kind].append(float((pf == y).float().mean()))
                r["acc"][kind].append(float((pq == y).float().mean()))
                if kind == "pgd":
                    flipped = ok & (pq != y)
                    min_eps[flipped & torch.isinf(min_eps)] = e
                    r["flip"][str(e)] = {"normal_to_pneumonia": int((flipped & (y == 0)).sum()),
                                         "pneumonia_to_normal": int((flipped & (y == 1)).sum())}
                    if flipped.any():
                        c = pa[flipped].max(1).values.numpy()
                        r["conf_wrong"][str(e)] = {"mean": float(c.mean()), "share_over_95": float((c > 0.95).mean()), "n": int(flipped.sum())}
                    if s == 0 and e in (1, 2, 4): adv0[e] = q8(xa)
        r["min_eps"] = [None if np.isinf(v) else float(v) for v in min_eps[ok].tolist()]
        r["min_eps_class"] = y[ok].tolist()
        fl = np.array([v if v is not None else np.inf for v in r["min_eps"]])
        r["share_flipped_by"] = {str(e): boot_mean(fl <= e, rng) for e in EPS}
        res["models"][f"s{s}"] = r
        print(f"s{s} clean {r['clean_acc']:.3f}  pgd q8 {[round(a, 3) for a in r['acc']['pgd']]}  "
              f"random {[round(a, 3) for a in r['acc']['random']]}  {time.time() - t:.0f}s", flush=True)
    # transfer: attacked on s0, shown to s1..s4
    res["transfer"] = {}
    for s in SEEDS[1:]:
        m = net(f"real_s{s}"); ok = predict(m, x).argmax(1) == y
        res["transfer"][f"s{s}"] = {"clean_acc": float(ok.float().mean()),
                                   **{str(e): float((predict(m, adv0[e]).argmax(1) == y).float().mean()) for e in adv0}}
    print("transfer", res["transfer"])
    json.dump(res, open(f"{HERE}/results/robustness.json", "w"), indent=1)


if __name__ == "__main__":
    main()
