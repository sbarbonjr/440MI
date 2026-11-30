"""Generate the offline/online and stream-mining figures of the Class 29 slides.

Run from anywhere with the project environment:  python presentations/generate_class29_figures.py

All data are synthetic and seeded; every figure says so on its face. The scores are computed by
actually training the models (scikit-learn for the three-learner comparison, River for the tree and anomaly figures).

Figures
-------
class29_three_learners.pdf   Rolling accuracy of one neural network trained in three ways (frozen
                             batch, periodic retraining, online) on one stream with two drifts.
class29_cost.pdf             Operation counts: full-history retraining versus one update per example.
class29_hoeffding_tree.pdf   Decision regions of a Hoeffding tree after more and more examples.
class29_hoeffding_bound.pdf  The Hoeffding bound as a function of the number of examples.
class29_virtual_real_drift.pdf  The same classifier under virtual and under real drift.
class29_anomaly.pdf          Anomaly scores of online Half-Space Trees on a two-dimensional stream.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patheffects import withStroke
from river import anomaly, tree
from sklearn.neural_network import MLPClassifier

OUT = Path(__file__).resolve().parent / "images"
OUT.mkdir(exist_ok=True)

BLUE, GOLD, GREEN, RED = "#12355B", "#C98A2E", "#2F6B4F", "#A23B2A"
GRAY, MUTED, HAIR = "#4B5563", "#6B7280", "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": BLUE, "axes.labelcolor": BLUE,
    "axes.edgecolor": HAIR, "xtick.color": GRAY, "ytick.color": GRAY, "pdf.fonttype": 42,
})


def finish(fig, name, note, layout=True):
    if layout:
        fig.tight_layout(pad=0.4, rect=(0, 0.045, 1, 1))
    fig.text(0.995, 0.005, note, ha="right", va="bottom", fontsize=6.8, color=MUTED, style="italic")
    fig.savefig(OUT / name)
    plt.close(fig)


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)


# ------------------------------------------------------------ batch versus online on one stream
def three_learners(n=30_000, drifts=(10_000, 20_000), first=2_000, every=6_000, window=2_000, lr=0.05):
    """The same neural network, trained in three ways: only the training procedure differs."""
    rng = np.random.default_rng(7)
    X = rng.uniform(-1, 1, (n, 2))
    u, v = X.T
    curve = lambda a, b: b > 0.55 * np.sin(2 * np.pi * a)
    y = np.select([np.arange(n) < drifts[0], np.arange(n) < drifts[1]],
                  [curve(u, v), curve(v, u)], ~curve(u, v)).astype(int)
    flip = rng.random(n) < 0.05                      # 5 % label noise: no model can exceed 0.95 on average
    y = np.where(flip, 1 - y, y)

    layers = (32, 32)
    batch = lambda a, b: MLPClassifier(layers, learning_rate_init=0.01, max_iter=1000, n_iter_no_change=50,
                                       random_state=0).fit(X[a:b], y[a:b])    # many epochs over a stored set
    online = MLPClassifier(layers, solver="sgd", learning_rate_init=lr, momentum=0, nesterovs_momentum=False,
                           batch_size=1, shuffle=False, random_state=0)      # one SGD step per example

    hits = {k: np.full(n, np.nan) for k in ("frozen", "periodic", "online")}
    frozen = periodic = batch(0, first)
    starts = list(range(first, n, every))
    for a in starts:                                  # each block is predicted before it is used
        b = min(a + every, n)
        if a > first:
            periodic = batch(a - window, a)
        hits["frozen"][a:b] = frozen.predict(X[a:b]) == y[a:b]
        hits["periodic"][a:b] = periodic.predict(X[a:b]) == y[a:b]
    online.partial_fit(X[:1], y[:1], classes=[0, 1])
    for t in range(1, n):                             # test, then train
        if t >= first:
            hits["online"][t] = online.predict(X[t:t + 1])[0] == y[t]
        online.partial_fit(X[t:t + 1], y[t:t + 1])

    stable = slice(6_000, drifts[0])                  # stationary stretch, every model fitted to this concept
    ceiling = hits["frozen"][stable].mean()
    plateau = hits["online"][stable].mean()
    print(f"stationary accuracy: batch {ceiling:.3f}, online {plateau:.3f}")

    fig, ax = plt.subplots(figsize=(9.4, 2.7))
    k = 500
    for d in drifts:
        ax.axvline(d / 1000, color=GOLD, lw=1.4, ls="--")
        ax.text(d / 1000 + 0.2, 1.09, "sudden real drift", fontsize=7.6, va="top")
    ax.axhline(ceiling, color=BLUE, lw=1.1, ls=":")
    ax.text(0.2, ceiling + 0.015, f"batch upper bound: {ceiling:.2f}", fontsize=8, color=BLUE, fontweight="bold")
    ax.annotate("", (7.2, ceiling), (7.2, plateau), arrowprops={"arrowstyle": "<->", "color": RED, "lw": 1.4,
                                                              "shrinkA": 0, "shrinkB": 0})
    ax.text(7.2, plateau - 0.17, f"gap: online {plateau:.2f}", fontsize=8, color=RED, fontweight="bold", ha="center")
    for a in starts[1:]:
        ax.plot(a / 1000, 0.025, marker="^", color=GOLD, ms=7, clip_on=False)
    for key, col, lab in (("frozen", GRAY, "batch, frozen"),
                          ("periodic", GOLD, "batch, retrained every 6 000"),
                          ("online", GREEN, "online, updated at every example")):
        h = hits[key][first:]
        roll = np.convolve(h, np.ones(k) / k, mode="valid")
        ax.plot((np.arange(len(roll)) + first + k) / 1000, roll, color=col, lw=1.8, label=lab)
        print(f"{key:9s} mean accuracy after the first {first} examples: {h.mean():.3f}")
    ax.plot([], [], "^", color=GOLD, ms=6, label="retraining")
    ax.set_xlim(0, n / 1000)
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("examples seen (thousands)")
    ax.set_ylabel(f"accuracy (last {k})")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.07), frameon=False, fontsize=7.8, ncol=2)
    clean(ax)
    finish(fig, "class29_three_learners.pdf",
           "synthetic data, 5 % label noise; one network (two layers of 32 units), scikit-learn: Adam, many epochs (batch); one-pass SGD (online)")


# ------------------------------------------------------------ cost of staying up to date
def cost(n=100_000, every=10_000):
    t = np.arange(0, n + 1, 100)
    k = t // every
    batch_total = every * k * (k + 1) / 2
    fig, ax = plt.subplots(figsize=(9.4, 3.0))
    ax.step(t / 1000, batch_total / 1000, where="post", color=BLUE, lw=2.4)
    ax.plot(t / 1000, t / 1000, color=GREEN, lw=2.4)
    for end, col, lab in ((batch_total[-1], BLUE, "batch"), (n, GREEN, "online")):
        ax.plot(n / 1000, end / 1000, "o", color=col, ms=7, clip_on=False)
        ax.text(n / 1000 + 1.8, end / 1000, f"{lab}\n{end / 1000:.0f} thousand", color=col, fontsize=10,
                fontweight="bold", va="center")
    for m in (1, 2, 3):                               # the first retrainings, spelled out
        total = every * m * (m + 1) / 2 / 1000
        terms = " + ".join(str(every * i // 1000) for i in range(1, m + 1))
        ax.annotate(f"{terms} = {total:.0f}" if m > 1 else f"{total:.0f}", (m * every / 1000, total),
                    xytext=(m * every / 1000 - 4, 120 + 85 * (m - 1)), fontsize=8.5, ha="center",
                    arrowprops={"arrowstyle": "-", "color": HAIR})
    ax.set_xlim(0, n / 1000)
    ax.set_ylim(0, 580)
    ax.set_xlabel("examples arrived (thousands)")
    ax.set_ylabel("training examples processed\n(cumulative, thousands)")
    clean(ax)
    fig.tight_layout(pad=0.4, rect=(0, 0.045, 0.9, 1))
    finish(fig, "class29_cost.pdf", "schematic operation counts for one pass per retraining, not measured run times",
           layout=False)


# ------------------------------------------------------------ Hoeffding tree
def hoeffding_tree():
    rng = np.random.default_rng(3)
    snaps = (500, 5_000, 50_000)
    X = rng.uniform(0, 1, (snaps[-1], 2))
    truth = lambda u, v: (v > 0.5 + 0.3 * np.sin(2 * np.pi * u))
    y = truth(X[:, 0], X[:, 1])
    model = tree.HoeffdingTreeClassifier(grace_period=100, delta=1e-5, leaf_prediction="mc")
    g = np.linspace(0, 1, 110)
    cmap = ListedColormap(["#7F97B2", "#F6B24A"])           # gray-blue against orange
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.0))
    seen = 0
    for ax, n in zip(axes, snaps):
        for t in range(seen, n):
            model.learn_one({"a": X[t, 0], "b": X[t, 1]}, bool(y[t]))
        seen = n
        Z = np.array([[bool(model.predict_one({"a": u, "b": v})) for u in g] for v in g])
        acc = (Z == truth(*np.meshgrid(g, g))).mean()
        ax.imshow(Z, origin="lower", extent=(0, 1, 0, 1), cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
        ax.plot(g, 0.5 + 0.3 * np.sin(2 * np.pi * g), color="black", lw=2.0, ls="--",
                path_effects=[withStroke(linewidth=4.5, foreground="white")])
        ax.set_title(f"{n:,} examples".replace(",", " ") + f"\n{model.n_leaves} leaves, {acc:.0%} of the area correct",
                     fontsize=8.6)
        ax.set_xticks([])
        ax.set_yticks([])
        print(n, model.n_leaves, round(acc, 3))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.08, wspace=0.12)
    finish(fig, "class29_hoeffding_tree.pdf",
           "synthetic data; dashed: true boundary; River 0.22 HoeffdingTreeClassifier(grace_period=100, delta=1e-5)", layout=False)


def hoeffding_bound(delta=1e-7):
    n = np.arange(50, 10_001)
    eps = np.sqrt(np.log(1 / delta) / (2 * n))
    fig, ax = plt.subplots(figsize=(4.4, 2.7))
    ax.plot(n, eps, color=BLUE, lw=2)
    for m in (200, 1000, 5000):
        e = np.sqrt(np.log(1 / delta) / (2 * m))
        ax.plot(m, e, "o", color=GOLD, ms=6)
        ax.annotate(f"n = {m}\n" + r"$\epsilon$ = " + f"{e:.3f}", (m, e), xytext=(7, 5),
                    textcoords="offset points", fontsize=7.6)
    ax.set_xlim(0, 10_000)
    ax.set_ylim(0, 0.42)
    ax.set_xlabel("examples at the leaf, n")
    ax.set_ylabel(r"bound $\epsilon$")
    clean(ax)
    finish(fig, "class29_hoeffding_bound.pdf", r"computed from the formula: R = 1, $\delta = 10^{-7}$")


# ------------------------------------------------------------ virtual versus real drift
def virtual_real(n=110):
    rng = np.random.default_rng(5)
    c0, c1 = np.array([-1.1, -0.65]), np.array([1.1, 0.65])
    X = np.vstack([c0 + rng.normal(0, 0.42, (n, 2)), c1 + rng.normal(0, 0.42, (n, 2))])
    y = np.repeat([0, 1], n)
    w = c1 - c0                                        # learned boundary: w . x = 0
    along = np.array([w[1], -w[0]]) / np.linalg.norm(w)
    th = np.radians(75)                                # real drift: the true boundary rotates
    w_new = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) @ w
    y_new = (X @ w_new > 0).astype(int)
    panels = (("Before", X, y, "learned boundary", GRAY),
              (r"Virtual drift: $P(\mathbf{x})$ changes", X + 1.25 * along, y, "boundary still valid", GREEN),
              (r"Real drift: $P(y\mid\mathbf{x})$ changes", X, y_new, "same inputs, new boundary", RED))
    xs = np.linspace(-3.0, 3.0, 2)
    line = -w[0] * xs / w[1]
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.0))
    for ax, (title, P, lab, note, col) in zip(axes, panels):
        ax.fill_between(xs, -6, line, color="#E3EAF3", lw=0, zorder=0)    # region predicted as class 0
        ax.fill_between(xs, line, 6, color="#F7EBD6", lw=0, zorder=0)     # region predicted as class 1
        ax.plot(xs, line, "--", color=GRAY, lw=1.3, zorder=1)
        if col == RED:
            ax.plot(xs, -w_new[0] * xs / w_new[1], color=RED, lw=1.8, zorder=1)
            ax.plot([], [], "--", color=GRAY, lw=1.3, label="learned")
            ax.plot([], [], color=RED, lw=1.8, label="new true")
            ax.legend(loc="lower right", fontsize=7.6, frameon=True, edgecolor=HAIR, handlelength=1.6)
        wrong = (P @ w > 0).astype(int) != lab
        for k, colour, marker in ((0, BLUE, "o"), (1, GOLD, "^")):
            m = (lab == k) & ~wrong
            ax.scatter(*P[m].T, s=13, c=colour, marker=marker, linewidths=0, zorder=2)
            m = (lab == k) & wrong
            ax.scatter(*P[m].T, s=34, c=colour, marker=marker, edgecolors=RED, linewidths=1.3, zorder=3)
        share = wrong.mean()
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.text(0.03, 0.96, f"{note}\nerrors: {share:.0%}", transform=ax.transAxes, va="top", fontsize=8.4,
                color=col, fontweight="bold",
                bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": col, "lw": 1.0}, zorder=5)
        ax.set_xlim(-2.6, 2.6)
        ax.set_ylim(-2.7, 2.7)
        ax.set_xticks([])
        ax.set_yticks([])
        print(title, f"errors {share:.3f}")
    finish(fig, "class29_virtual_real_drift.pdf",
           "illustrative synthetic data; shape and fill: true class; background: model prediction; red outline: error; real drift: boundary rotated 75 degrees")


# ------------------------------------------------------------ streaming anomaly detection
def anomalies(n=3_000):
    rng = np.random.default_rng(11)
    X = np.empty((n, 2))
    odd = rng.random(n) < 0.03
    odd[:300] = False
    centres = np.array([[0.3, 0.35], [0.7, 0.65]])
    X[:] = centres[rng.integers(0, 2, n)] + rng.normal(0, 0.055, (n, 2))
    X[odd] = rng.uniform(0.02, 0.98, (odd.sum(), 2))
    model = anomaly.HalfSpaceTrees(n_trees=50, height=7, window_size=250, seed=4)
    s = np.zeros(n)
    for t in range(n):                                # score, then learn
        x = {"a": X[t, 0], "b": X[t, 1]}
        s[t] = model.score_one(x)
        model.learn_one(x)
    keep = np.arange(n) >= 300
    cmap = LinearSegmentedColormap.from_list("score", ["#C9D6E5", GOLD, RED])
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.4, 3.0), gridspec_kw={"width_ratios": [1, 1.75]})
    order = np.argsort(s[keep])
    p = a.scatter(*X[keep][order].T, c=s[keep][order], cmap=cmap, s=7, linewidths=0)
    a.set_xticks([])
    a.set_yticks([])
    a.set_title("Observations, coloured by score", fontsize=9, loc="left")
    fig.colorbar(p, ax=a, fraction=0.046, pad=0.03).outline.set_visible(False)
    idx = np.arange(n)
    b.plot(idx[keep & ~odd], s[keep & ~odd], "o", ms=1.8, color="#9DB2CB", label="regular")
    b.plot(idx[keep & odd], s[keep & odd], "o", ms=3.4, color=RED, label="injected anomaly")
    b.set_title("Score of each observation, before learning it", fontsize=9, loc="left")
    b.set_xlabel("position in the stream")
    b.set_ylim(0.62, 1.09)
    b.legend(loc="upper left", frameon=False, fontsize=7.8, ncol=2, markerscale=1.5)
    clean(b)
    print("median score regular / injected:", np.median(s[keep & ~odd]).round(3), np.median(s[keep & odd]).round(3))
    finish(fig, "class29_anomaly.pdf",
           "synthetic data; River 0.22 HalfSpaceTrees(n_trees=50, height=7, window_size=250); first 300 used as warm-up")


if __name__ == "__main__":
    three_learners()
    cost()
    hoeffding_tree()
    hoeffding_bound()
    anomalies()
    virtual_real()
    print("figures written to", OUT)
