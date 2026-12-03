#!/usr/bin/env python3
"""Make the paper's figures, tables and in-text numbers from experiments/results/*.json.

Outputs: paper/figures/*.png
         paper/generated/numbers.tex   (\\newcommand macros for every number quoted in the text)
         paper/generated/*.tex         (tables)
Nothing in paper/figures or paper/generated is edited by hand.
"""
import json
import math
import pathlib
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import Circle

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
FIG = ROOT / "paper" / "figures"
GEN = ROOT / "paper" / "generated"
FIG.mkdir(parents=True, exist_ok=True)
GEN.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID = "#2b2d35", "#6b6e78", "#e4e1d8"
GOLD, TEAL, PLUM, RUST, SLATE = "#c99a1e", "#2f8f88", "#7a5c9e", "#c0532b", "#5b6b8c"
LED = {"wander": "#3d63d8", "eat": "#4f9f43", "seek": "#e08a1e", "starve": "#a8562a", "listen": "#8a63d2", "stream": "#e2561b",
       "slug": "#1fa596", "grow": "#d4ac16", "stalk": "#2b2d35", "spore": "#d52fae"}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.titleweight": "bold",
                     "axes.titlesize": 9.5, "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 220})

T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}


def tq(n, z=1.959964):
    """Two-sided t quantile for a mean of n values (df = n - 1): exact table for n <= 10, Cornish-Fisher beyond (error < 0.002)."""
    if z == 1.959964 and n in T95:
        return T95[n]
    v = n - 1
    return z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v ** 2) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3)
NUM = {}  # macro name -> text
DROPPED = []  # knee cells with no crossing (logged, not silent)
SKIPPED = []  # parts of a full run that could not be made


def load(name):
    return json.loads((RES / f"{name}.json").read_text())


def mean(a):
    a = [x for x in a if x is not None]
    return sum(a) / len(a) if a else float("nan")


def sd(a):
    a = [x for x in a if x is not None]
    if len(a) < 2:
        return 0.0
    m = mean(a)
    return math.sqrt(sum((x - m) ** 2 for x in a) / (len(a) - 1))


def ci(a):
    a = [x for x in a if x is not None]
    return tq(len(a)) * sd(a) / math.sqrt(len(a)) if len(a) > 1 else 0.0


def agg(rows, key, by, err=ci):
    d = defaultdict(list)
    for r in rows:
        d[r[by]].append(r[key])
    xs = sorted(d)
    return xs, [mean(d[x]) for x in xs], [err(d[x]) for x in xs]


def num(name, value, fmt="{:.2f}"):
    NUM[name] = fmt.format(value) if not isinstance(value, str) else value


def board(ax, AW, AH):
    ax.set_xlim(-AW / 2, AW / 2); ax.set_ylim(AH / 2, -AH / 2); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color(GRID)


def robots(ax, units, color_of, r=1.0, lw=1.1):
    for u in units:
        ax.add_patch(Circle((u[0], u[1]), r * 0.92, facecolor="#f4f2ec", edgecolor=color_of(u), linewidth=lw))


def ledcol(u):
    if u[2] == "grow":
        k = u[3]; c0 = matplotlib.colors.to_rgb(LED["grow"]); return tuple(c0[i] + (0.75 - c0[i]) * k for i in range(3))
    return LED.get(u[2], MUTED)


# ---------------- Fig 2: v1 slug speed vs shape (oracle COM, unicycle, scent at infinity) ----------------
def fig_slug():
    rows = load("slug_vs_lag")
    lagged = [r for r in rows if r["lag"] != "round"]
    rnd = [r for r in rows if r["lag"] == "round"]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.5))
    for ax, key, lab in [(axs[0], "speedFrac", "Speed / wheel speed"), (axs[1], "LW", "Length / width")]:
        xs, m, s = agg(lagged, key, "lag", err=sd)
        ax.errorbar(xs, m, yerr=s, color=TEAL, marker="o", ms=4, lw=1.6, capsize=2)
        base = mean([r[key] for r in rnd])
        ax.axhline(base, color=MUTED, ls="--", lw=1)
        ax.text(0.02, base, " round preset", va="bottom", ha="left", color=MUTED, fontsize=8, transform=ax.get_yaxis_transform())
        ax.set_xlabel("Tail lag")
        ax.set_ylabel(lab)
    axs[0].set_title("Teardrops are slower...")
    axs[1].set_title("...but more elongated")
    fig.tight_layout()
    fig.savefig(FIG / "fig_slug_tradeoff.png")
    plt.close(fig)
    by = defaultdict(list)
    for r in lagged:
        by[r["lag"]].append(r)
    num("vOneSpeedNoLag", 100 * mean([r["speedFrac"] for r in by[0]]), "{:.0f}")
    num("vOneSpeedLagHigh", 100 * mean([r["speedFrac"] for r in by[0.95]]), "{:.0f}")
    num("vOneLWNoLag", mean([r["LW"] for r in by[0]]))
    num("vOneLWLagHigh", mean([r["LW"] for r in by[0.95]]))
    num("vOneLWLagHighSD", sd([r["LW"] for r in by[0.95]]))
    num("vOneHeadTail", mean([r["head"] / r["tail"] for r in by[0.95] if r["tail"] > 0]), "{:.1f}")
    num("vOneRoundLW", mean([r["LW"] for r in rnd]))


# ---------------- Table: v4 slug on own maps vs oracle ----------------
def tab_slug4():
    rows = load("slug_maps_vs_oracle")
    deg = lambda r: bool(r.get("extra")) or r.get("mhz") == 0.25
    arms = [("Own maps", lambda r: not r["oracle"] and not deg(r)), ("Oracle", lambda r: r["oracle"]), ("Degraded maps", lambda r: deg(r))]
    out = [r"\begin{tabular}{@{}r l l r r r@{}}", r"\toprule",
           r"$N$ & Skin & COM from & Speed / wheel speed & Length / width & Share in largest body \\", r"\midrule"]
    for n in (10, 20, 50):
        for skin in (0.08, 0.35):
            for lab, f in arms:
                v = [r for r in rows if r["n"] == n and r["skin"] == skin and f(r)]
                if not v:
                    continue
                c = lambda k, fm: f"{fm.format(mean([r[k] for r in v]))} $\\pm$ {fm.format(ci([r[k] for r in v]))}"
                out.append(f"{n} & {skin:.2f} r & {lab} & {c('speedFrac', '{:.3f}')} & {c('LW', '{:.2f}')} & {c('bodyShare', '{:.2f}')} \\\\")
        out.append(r"\addlinespace")
    out[-1] = r"\bottomrule"
    out.append(r"\end{tabular}")
    (GEN / "tab_slug4.tex").write_text("\n".join(out) + "\n")
    g = lambda n, sk, f, k: [r[k] for r in rows if r["n"] == n and r["skin"] == sk and f(r)]
    own, orc, dg = arms[0][1], arms[1][1], arms[2][1]
    num("vFourSpeedOwn", mean(g(50, 0.08, own, "speedFrac")), "{:.3f}")
    num("vFourSpeedOracle", mean(g(50, 0.08, orc, "speedFrac")), "{:.3f}")
    num("vFourSpeedDeg", mean(g(50, 0.08, dg, "speedFrac")), "{:.3f}")
    num("vFourBodyOwn", 100 * mean(g(50, 0.08, own, "bodyShare")), "{:.0f}")
    num("vFourBodyOracle", 100 * mean(g(50, 0.08, orc, "bodyShare")), "{:.0f}")
    num("vFourBodyDeg", 100 * mean(g(50, 0.08, dg, "bodyShare")), "{:.0f}")
    num("vFourBodyDegTwenty", 100 * mean(g(20, 0.08, dg, "bodyShare")), "{:.0f}")
    num("vFourBodyOwnTen", 100 * mean(g(10, 0.08, own, "bodyShare")), "{:.0f}")
    num("vFourLWOwn", mean(g(50, 0.08, own, "LW")))
    num("vFourLWOracle", mean(g(50, 0.08, orc, "LW")))
    num("vFourLWOwnThick", mean(g(50, 0.35, own, "LW")))
    num("vFourSpeedOwnThick", mean(g(50, 0.35, own, "speedFrac")), "{:.3f}")
    num("vFourHTOwn", mean(g(50, 0.08, own, "headTail")))


# ---------------- Fig: map quality vs comms and sensing ----------------
def fig_maps():
    rows = load("maps_vs_comms")
    axes = [("loss", "Message loss (%)", False), ("mhz", "Message rate (Hz)", True),
            ("drift", "Compass drift (deg/√s)", False), ("pairerr", "Pairing error (%)", False)]
    fig, axs = plt.subplots(2, 4, figsize=(7.0, 3.7), sharey="row")
    for j, (k, lab, logx) in enumerate(axes):
        sub = [r for r in rows if r["axis"] == k]
        xs, m, s = agg(sub, "complete", "value")
        axs[0, j].errorbar(xs, [100 * v for v in m], yerr=[100 * v for v in s], color=TEAL, marker="o", ms=3.5, lw=1.5, capsize=2, label="complete")
        xs, m, s = agg(sub, "spurious", "value")
        axs[0, j].errorbar(xs, [100 * v for v in m], yerr=[100 * v for v in s], color=RUST, marker="s", ms=3, lw=1.2, capsize=2, label="spurious")
        xs, m, s = agg(sub, "comErr", "value")
        axs[1, j].errorbar(xs, m, yerr=s, color=GOLD, marker="o", ms=3.5, lw=1.5, capsize=2)
        axs[1, j].set_xlabel(lab)
        if logx:
            for a in (axs[0, j], axs[1, j]):
                a.set_xscale("log"); a.set_xticks([0.5, 1, 2, 5, 10]); a.set_xticklabels(["0.5", "1", "2", "5", "10"])
    axs[0, 0].set_ylabel("Share of map (%)")
    axs[1, 0].set_ylabel("COM error (r)")
    axs[0, 0].legend(fontsize=7.5, loc="center left")
    fig.tight_layout()
    fig.savefig(FIG / "fig_maps_vs_comms.png")
    plt.close(fig)
    pick = lambda ax, v, key: [r[key] for r in rows if r["axis"] == ax and r["value"] == v]
    num("mapCompleteDefault", 100 * mean(pick("mhz", 5, "complete")), "{:.0f}")
    num("mapComErrDefault", mean(pick("mhz", 5, "comErr")))
    num("mapComErrHalfHz", mean(pick("mhz", 0.5, "comErr")))
    num("mapCompleteHalfHz", 100 * mean(pick("mhz", 0.5, "complete")), "{:.0f}")
    num("mapCompleteLossSixty", 100 * mean(pick("loss", 60, "complete")), "{:.0f}")
    num("mapComErrLossSixty", mean(pick("loss", 60, "comErr")))
    for v, nm in ((0, "Zero"), (1, "One"), (2, "Two"), (5, "Five"), (10, "Ten"), (20, "Twenty")):
        num(f"pairCom{nm}", mean(pick("pairerr", v, "comErr")))
        num(f"pairMap{nm}", mean(pick("pairerr", v, "mapErr")))
    num("spurDefault", 100 * mean(pick("mhz", 5, "spurious")), "{:.0f}")
    num("mapErrDefault", mean(pick("mhz", 5, "mapErr")))
    num("bytesDefault", mean(pick("mhz", 5, "bytesPerRobotPerS")) / 1000, "{:.1f}")
    num("bytesOneHz", mean(pick("mhz", 1, "bytesPerRobotPerS")) / 1000, "{:.1f}")
    num("comErrDriftFive", mean(pick("drift", 5, "comErr")))


# ---------------- Fig: the hop-count scaling law ----------------
def knee(xs, ys, level=0.9):
    """Lowest message rate where mean completeness reaches `level` (log-linear interpolation)."""
    pts = sorted(zip(xs, ys))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < level <= y1:
            f = (level - y0) / (y1 - y0)
            return math.exp(math.log(x0) + f * (math.log(x1) - math.log(x0)))
    if pts and pts[0][1] >= level:
        DROPPED.append("complete at the slowest rate")
        return None  # already complete at the slowest rate tried
    DROPPED.append("never reaches the level")
    return None


def _lsq(X, y):
    import numpy as np
    X = np.asarray(X, float); y = np.asarray(y, float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b
    r2 = 1 - (res @ res) / (((y - y.mean()) ** 2).sum())
    return b, r2


def fig_scaling():
    import numpy as np
    rows = load("scaling")
    main = [r for r in rows if r.get("elong", 1) == 1 and r["loss"] == 10]
    held = [r for r in rows if not (r.get("elong", 1) == 1 and r["loss"] == 10)]
    def knees(sub_rows, keyf):
        out = []
        for key in sorted({keyf(r) for r in sub_rows}):
            sub = [r for r in sub_rows if keyf(r) == key]
            xs, m, _ = agg(sub, "complete", "mhz")
            k = knee(xs, m)
            top = max(r["mhz"] for r in sub)  # h measured where the body is intact (fastest rate), not averaged over broken bodies
            out.append((key, mean([r["hop"] for r in sub if r["mhz"] == top]), sub[0]["loss"] / 100, k, xs, m))
        return out
    K = knees(main, lambda r: (r["n"], r["ttl"]))
    H = knees(held, lambda r: (r["n"], r["ttl"], r["loss"], r.get("elong", 1)))
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.8))
    colors = {20: GOLD, 35: SLATE, 50: TEAL, 100: PLUM}
    styles = {2: ":", 4: "-", 8: "--"}
    for (n, T), h, p, k, xs, m in K:
        axs[0].plot(xs, [100 * v for v in m], color=colors[n], ls=styles[T], marker="o", ms=2.2, lw=1.1, label=f"N={n}, T={T:g} s")
    axs[0].axhline(90, color=MUTED, lw=0.8, ls="--")
    axs[0].set_xscale("log"); axs[0].set_xticks([0.25, 0.5, 1, 2, 4]); axs[0].set_xticklabels(["0.25", "0.5", "1", "2", "4"]); axs[0].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axs[0].set_xlabel("Message rate f (Hz)"); axs[0].set_ylabel("Map complete (%)")
    axs[0].legend(fontsize=5.2, ncol=2, loc="lower right")
    axs[0].set_title("Completeness collapses below a knee")
    fit = [(n, T, h, p, k) for (n, T), h, p, k, _, _ in K if k is not None]
    lk = np.log([q[4] for q in fit]); lh = np.log([q[2] for q in fit]); lT = np.log([q[1] for q in fit]); lN = np.log([q[0] for q in fit])
    one = np.ones(len(fit))
    bF, r2F = _lsq(np.c_[one, lh, lT], lk)                      # free exponents: k = A h^b T^c
    bT, r2T = _lsq(np.c_[one, lT], lk)                          # T only
    bN, r2N = _lsq(np.c_[one, lN, lT], lk)                      # N instead of h
    lin = np.log([q[2] / (2 * q[1] * (1 - q[3])) for q in fit])
    cL = float(np.mean(lk - lin)); r2L = 1 - ((lk - lin - cL) ** 2).sum() / ((lk - lk.mean()) ** 2).sum()   # v2 law: k = C h/(2T(1-p))
    sq = np.log([math.sqrt(q[2]) / (q[1] * (1 - q[3])) for q in fit])
    cS = float(np.mean(lk - sq)); r2S = 1 - ((lk - sq - cS) ** 2).sum() / ((lk - lk.mean()) ** 2).sum()   # sqrt(h)/T
    pred = lambda h, T, p: math.exp(bF[0]) * h ** bF[1] * T ** bF[2]
    for n, T, h, p, k in fit:
        axs[1].plot(pred(h, T, p), k, marker={2: "^", 4: "o", 8: "s"}[T], color=colors[n], ms=5, ls="none")
    herr = []
    for (n, T, loss, el), h, p, k, _, _ in H:
        if k is None:
            continue
        pk = pred(h, T, p) * (1 - 0.1) / (1 - p)  # main grid has 10% loss; held-out loss levels test the 1/(1-p) factor
        herr.append((n, T, loss, el, h, pk, k))
        axs[1].plot(pk, k, marker="*", color=RUST, ms=8, ls="none")
    allv = [pred(q[2], q[1], q[3]) for q in fit] + [q[4] for q in fit] + [x[5] for x in herr] + [x[6] for x in herr]
    lim = max(allv) * 1.15
    axs[1].plot([0, lim], [0, lim], color=MUTED, lw=0.8, ls="--")
    axs[1].set_xlim(0, lim); axs[1].set_ylim(0, lim)
    axs[1].set_xlabel(r"Fitted $A\,h^{b}\,T^{c}/(1-p)$ (Hz)"); axs[1].set_ylabel("Measured knee (Hz)")
    axs[1].set_title(f"Free fit: h^{bF[1]:.2f} T^{bF[2]:.2f}; stars held out")
    fig.tight_layout(); fig.savefig(FIG / "fig_scaling.png"); plt.close(fig)
    num("scaleCount", str(len(fit))); num("scaleExpH", bF[1]); num("scaleExpT", bF[2]); num("scaleRtwoFree", r2F)
    num("scaleRtwoT", r2T); num("scaleRtwoLin", r2L); num("scaleRtwoSqrt", r2S); num("scaleRtwoN", r2N); num("scaleExpN", bN[1])
    num("scaleHeldCount", str(len(herr)))
    if DROPPED:
        print(f"scaling: {len(DROPPED)} knee cell(s) dropped:", ", ".join(sorted(set(DROPPED))))
    num("scaleDropped", str(len(DROPPED)))
    # h averaged over every rate (as in iteration 01) for comparison
    hall = {}
    for r in main:
        hall.setdefault((r["n"], r["ttl"]), []).append(r["hop"])
    lhA = np.log([mean(hall[(q[0], q[1])]) for q in fit])
    bA, _ = _lsq(np.c_[one, lhA, lT], lk)
    num("scaleExpHAll", bA[1])
    # seed bootstrap: resample seeds within each (N, T) cell, recompute knees and h, refit
    import random
    rng = random.Random(7); bh, bt = [], []
    cells = {}
    for r in main:
        cells.setdefault((r["n"], r["ttl"]), {}).setdefault(r["seed"], []).append(r)
    for _ in range(1000):
        pts = []
        for key, bys in cells.items():
            seeds = list(bys); pick = [rng.choice(seeds) for _ in seeds]
            sub = [r for s in pick for r in bys[s]]
            xs, m, _ = agg(sub, "complete", "mhz")
            k = knee(xs, m)
            if k is None:
                continue
            top = max(r["mhz"] for r in sub)
            pts.append((math.log(k), math.log(mean([r["hop"] for r in sub if r["mhz"] == top])), math.log(key[1])))
        if len(pts) >= 4:
            b, _ = _lsq(np.c_[np.ones(len(pts)), [q[1] for q in pts], [q[2] for q in pts]], [q[0] for q in pts])
            bh.append(b[1]); bt.append(b[2])
    DROPPED.clear()
    bh.sort(); bt.sort()
    num("scaleExpHLo", bh[int(0.025 * len(bh))]); num("scaleExpHHi", bh[int(0.975 * len(bh)) - 1])
    num("scaleExpTLo", bt[int(0.025 * len(bt))]); num("scaleExpTHi", bt[int(0.975 * len(bt)) - 1])
    if herr:
        rel = [abs(x[6] - x[5]) / x[6] for x in herr]
        num("scaleHeldErr", 100 * mean(rel), "{:.0f}"); num("scaleHeldErrMax", 100 * max(rel), "{:.0f}")
        el = [x for x in herr if x[3] > 1]
        if el:
            num("scaleHeldHopMax", max(x[4] for x in el), "{:.1f}")
    num("hopTwenty", mean([q[2] for q in fit if q[0] == 20]), "{:.1f}")
    num("hopFifty", mean([q[2] for q in fit if q[0] == 50]), "{:.1f}")
    num("hopHundred", mean([q[2] for q in fit if q[0] == 100]), "{:.1f}")
    kf = [q for q in fit if q[0] == 50 and q[1] == 4]
    if kf:
        num("kneeFiftyFour", kf[0][4])
    tab = [r"\begin{tabular}{@{}r r r r r r@{}}", r"\toprule", r"$N$ & $T$ (s) & Loss & Blob aspect & Hop eccentricity $h$ & Measured knee (Hz) \\", r"\midrule"]
    for n, T, h, p, k in fit:
        tab.append(f"{n} & {T:g} & {100*p:.0f}\\% & 1 & {h:.1f} & {k:.2f} \\\\")
    tab.append(r"\midrule")
    for n, T, loss, el, h, pk, k in herr:
        tab.append(f"{n} & {T:g} & {loss}\\% & {el:g} & {h:.1f} & {k:.2f} (fit {pk:.2f}) \\\\")
    tab += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_scaling.tex").write_text("\n".join(tab) + "\n")


# ---------------- Fig + table: life-cycle outcomes ----------------
CONDS = [("default", "Own maps", TEAL), ("oraclepos", "Oracle: exact positions", INK), ("oracle", "Oracle: touching body, no memory", RUST), ("oracleslug", "Oracle: slug robots only (v2)", PLUM), ("nomap", "Touch only, no map", SLATE), ("slowcomms", "0.5 Hz messages", GOLD), ("norelay", "No relay", "#b08a5a"), ("photo", "Lone phototaxis, no relay", "#7a9e3a")]


def binom_two_sided(k, n):
    """Exact two-sided sign/McNemar test p-value for k of n discordant pairs."""
    if n == 0:
        return 1.0
    from math import comb
    tail = sum(comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def paired(rows, a, b, key):
    """Pair runs of conditions a and b by (n, seed). Returns list of (va, vb)."""
    A = {(r["n"], r["seed"]): r for r in rows if r["cond"] == a}
    B = {(r["n"], r["seed"]): r for r in rows if r["cond"] == b}
    return [(key(A[k]), key(B[k])) for k in sorted(A) if k in B]


def succ_at(r, front=5.0, share=0.5):
    return r["frontDist"] is not None and r["frontDist"] <= front and r["culminatedFrac"] >= share


def fig_cycle():
    rows = load("cycle_outcomes")
    sizes = sorted({r["n"] for r in rows})
    conds = [c for c in CONDS if any(r["cond"] == c[0] for r in rows)]
    allconds = conds
    conds = [c for c in conds if c[0] != "oracle"]  # the memoryless oracle is in the tables, not the figure
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.6))
    w = 0.8 / len(conds)
    for k, (cond, lab, col) in enumerate(conds):
        xs = [i + (k - (len(conds) - 1) / 2) * w for i in range(len(sizes))]
        ks = [sum(1 for r in rows if r["n"] == n and r["cond"] == cond and r["success"]) for n in sizes]
        ns = [sum(1 for r in rows if r["n"] == n and r["cond"] == cond) for n in sizes]
        lo_hi = [wilson(a, b) for a, b in zip(ks, ns)]
        y = [100 * a / b for a, b in zip(ks, ns)]
        axs[0].bar(xs, y, width=w, color=col, label=lab)
        axs[0].errorbar(xs, y, yerr=[[100 * (a / b - l) for (l, h), a, b in zip(lo_hi, ks, ns)], [100 * (h - a / b) for (l, h), a, b in zip(lo_hi, ks, ns)]], ls="none", color=MUTED, lw=0.7, capsize=1.5)
        cul = [[r["culminatedFrac"] for r in rows if r["n"] == n and r["cond"] == cond] for n in sizes]
        axs[1].errorbar(xs, [100 * mean(c) for c in cul], yerr=[100 * ci(c) for c in cul], color=col, marker="o", ms=3.2, ls="none", capsize=2)
        bf = [[r["bodyFrac"] for r in rows if r["n"] == n and r["cond"] == cond] for n in sizes]
        axs[2].errorbar(xs, [100 * mean(c) for c in bf], yerr=[100 * ci(c) for c in bf], color=col, marker="s", ms=3, ls="none", capsize=2)
    for a in axs:
        a.set_xticks(range(len(sizes))); a.set_xticklabels([str(n) for n in sizes]); a.set_xlabel("Swarm size N"); a.set_ylim(0, 105)
    axs[0].set_ylabel("Runs that succeed (%)"); axs[0].set_title("Success (Wilson 95% CI)")
    axs[1].set_ylabel("Swarm that culminated (%)"); axs[1].set_title("Who made it")
    axs[2].set_ylabel("First culminating body (% of N)"); axs[2].set_title("Size of the first body")
    fig.legend(*axs[0].get_legend_handles_labels(), fontsize=6.5, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.savefig(FIG / "fig_cycle_outcomes.png")
    plt.close(fig)
    keys = [("success", "Success", lambda v: f"{100 * mean([1.0 if x else 0.0 for x in v]):.0f}\\%"),
            ("culminatedFrac", "Culminated", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("joinedFrac", "Joined", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("retention", "Kept", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("bodyFrac", "First body", lambda v: f"{100 * mean(v):.0f}\\%"),
            ("maxSlugs", "Slugs", lambda v: f"{mean(v):.1f}"),
            ("frontDist", "Front (r)", lambda v: f"{mean(v):.1f}"),
            ("tGrow", "Culm.\\ (s)", lambda v: f"{mean(v):.0f}")]
    conds = allconds
    out = [r"\begin{tabular}{@{}l r " + "r " * len(keys) + "@{}}", r"\toprule",
           "Condition & $N$ & " + " & ".join(k[1] for k in keys) + r" \\", r"\midrule"]
    for cond, lab, _ in conds:
        for n in sizes:
            sub = [r for r in rows if r["n"] == n and r["cond"] == cond]
            cells = []
            for key, _, f in keys:
                v = [r[key] for r in sub if r[key] is not None]
                cells.append(f(v) if v else "--")
            out.append(f"{lab if n == sizes[0] else ''} & {n} & " + " & ".join(cells) + r" \\")
        out.append(r"\addlinespace")
    out[-1] = r"\bottomrule"
    out.append(r"\end{tabular}")
    (GEN / "tab_cycle.tex").write_text("\n".join(out) + "\n")
    for cond, nm in (("default", "Own"), ("oraclepos", "OraclePos"), ("oracle", "Oracle"), ("oracleslug", "OracleSlug"), ("slowcomms", "Slow"), ("norelay", "NoRelay"), ("nomap", "NoMap"), ("photo", "Photo")):
        sub = [r for r in rows if r["cond"] == cond]
        if not sub:
            continue
        num(f"succ{nm}", 100 * mean([1.0 if r["success"] else 0.0 for r in sub]), "{:.0f}")
        num(f"cul{nm}", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}")
        num(f"slugs{nm}", mean([r["maxSlugs"] for r in sub]), "{:.1f}")
        num(f"front{nm}", mean([r["frontDist"] for r in sub if r["frontDist"] is not None]), "{:.1f}")
        num(f"joined{nm}", 100 * mean([r["joinedFrac"] for r in sub]), "{:.0f}")
        num(f"kept{nm}", 100 * mean([r["retention"] for r in sub]), "{:.0f}")
        num(f"body{nm}", 100 * mean([r["bodyFrac"] for r in sub]), "{:.0f}")
        num(f"bodyHalf{nm}", str(sum(1 for r in sub if r["bodyFrac"] >= 0.5)))
        k = sum(1 for r in sub if r["success"])
        lo, hi = wilson(k, len(sub))
        num(f"succ{nm}Lo", 100 * lo, "{:.0f}"); num(f"succ{nm}Hi", 100 * hi, "{:.0f}")
        num(f"runs{nm}", str(len(sub))); num(f"wins{nm}", str(k))
    num("jumpRunsOwn", str(sum(1 for r in rows if r["cond"] == "default" and r.get("blockedJumps", 0) > 0)))
    # paired comparisons against own maps (same n, seed)
    for b, nm in (("oraclepos", "OraclePos"), ("oracle", "Oracle"), ("oracleslug", "OracleSlug"), ("nomap", "NoMap"), ("slowcomms", "Slow"), ("norelay", "NoRelay"), ("photo", "Photo")):
        s = paired(rows, "default", b, lambda r: r["success"])
        if not s:
            continue
        ownwin = sum(1 for x, y in s if x and not y); othwin = sum(1 for x, y in s if y and not x)
        num(f"mc{nm}Own", str(ownwin)); num(f"mc{nm}Other", str(othwin))
        num(f"mc{nm}P", binom_two_sided(min(ownwin, othwin), ownwin + othwin), "{:.2g}")
        d = [y - x for x, y in paired(rows, "default", b, lambda r: r["culminatedFrac"])]
        num(f"dCul{nm}", 100 * mean(d), "{:+.1f}"); num(f"dCul{nm}Lo", 100 * (mean(d) - ci(d)), "{:+.1f}"); num(f"dCul{nm}Hi", 100 * (mean(d) + ci(d)), "{:+.1f}")
        pos = sum(1 for x in d if x > 0); neg = sum(1 for x in d if x < 0)
        num(f"sign{nm}Pos", str(pos)); num(f"sign{nm}Neg", str(neg)); num(f"sign{nm}P", binom_two_sided(min(pos, neg), pos + neg), "{:.2g}")
        dj = [y - x for x, y in paired(rows, "default", b, lambda r: r["joinedFrac"])]
        dk = [y - x for x, y in paired(rows, "default", b, lambda r: r["retention"])]
        num(f"dJoin{nm}", 100 * mean(dj), "{:+.1f}"); num(f"dKept{nm}", 100 * mean(dk), "{:+.1f}")
    # threshold sweep: how many runs succeed under other definitions of success
    th = [r"\begin{tabular}{@{}l " + "r " * 9 + "@{}}", r"\toprule",
          r"Front within ($r$): & \multicolumn{3}{c}{3} & \multicolumn{3}{c}{5 (default)} & \multicolumn{3}{c}{7} \\",
          r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}\cmidrule(l){8-10}",
          r"Culminated share $\geq$: & 0.3 & 0.5 & 0.7 & 0.3 & 0.5 & 0.7 & 0.3 & 0.5 & 0.7 \\", r"\midrule"]
    for cond, lab, _ in conds:
        sub = [r for r in rows if r["cond"] == cond]
        th.append(lab + " & " + " & ".join(str(sum(1 for r in sub if succ_at(r, f, sh))) for f in (3, 5, 7) for sh in (0.3, 0.5, 0.7)) + r" \\")
    th += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_thresh.tex").write_text("\n".join(th) + "\n")
    for n in sizes:
        sub = [r for r in rows if r["cond"] == "default" and r["n"] == n]
        num(f"succOwnN{['', 'Twenty', 'ThirtyFive', 'Fifty', 'Eighty'][sizes.index(n) + 1]}", 100 * mean([1.0 if r["success"] else 0.0 for r in sub]), "{:.0f}")
    num("cycleSeeds", str(len({r["seed"] for r in rows})))
    # first culminating body and slugs per run, own maps
    own = [r for r in rows if r["cond"] == "default" and r["success"]]
    if own:
        bf = sorted(r["bodyFrac"] for r in own)
        num("bodyMedOwnSucc", 100 * bf[len(bf) // 2], "{:.0f}")
    # own maps pooled over every distinct run (cycle_outcomes + the extra seeds in cycle_robust)
    try:
        rob = load("cycle_robust")
        seen = {(r["n"], r["seed"]): r["success"] for r in rows if r["cond"] == "default"}
        for r in rob:
            if r["cond"] == "default":
                seen.setdefault((r["n"], r["seed"]), r["success"])
        num("pooledOwnRuns", str(len(seen))); num("pooledOwnWins", str(sum(seen.values())))
        num("pooledOwnPct", 100 * sum(seen.values()) / len(seen), "{:.0f}")
    except FileNotFoundError:
        pass
    num("cycleHorizon", str(rows[0].get("T", 600)))


ROBUST = [("default", "Default"), ("pair1", "Pairing error 1\\%"), ("pair2", "Pairing error 2\\%"), ("pair5", "Pairing error 5\\%"),
          ("lossy", "60\\% message loss"), ("settle30", "Settle time 30 s"), ("nolightlimit", "Unlimited light range"),
          ("hearall", "Hears while driving"), ("nolisten", "Deaf, no listening pauses"),
          ("deafnb", "Deaf while a neighbour drives"), ("pair15", "Pairing error 15\\%"), ("yb15", "Compass bias 15$^\\circ$"), ("yb30", "Compass bias 30$^\\circ$"),
          ("lampnoisy", "Lamp range 30 $r$, 30$^\\circ$ noise"), ("hz1", "1 Hz unicast"), ("hz1t8", "1 Hz unicast, $T=8$ s"), ("bcast", "1 Hz broadcast, $T=8$ s")]
T90 = {10: 1.833, 20: 1.729, 40: 1.685}
MARGIN = 0.10  # equivalence margin on culminated share (pre-registered)


def equiv(d):
    """Paired 90% CI of the mean difference; equivalent if it lies inside +-MARGIN (two one-sided tests at 5%)."""
    m = mean(d); h = tq(len(d), 1.644854) * sd(d) / math.sqrt(len(d))
    return m - h, m + h, (m - h > -MARGIN and m + h < MARGIN)


def tab_robust():
    allrows = load("cycle_robust")
    rows = [r for r in allrows if r["n"] in (20, 50)]
    sizes = [20, 50]
    num("robSeeds", str(len({r["seed"] for r in rows})))
    assert all(len([r for r in rows if r["cond"] == c and r["n"] == n]) == len({r["seed"] for r in rows}) for c, _ in ROBUST for n in sizes), "tab_robust: a row has a different number of seeds than robSeeds"
    out = [r"\begin{tabular}{@{}l " + "r r r " * len(sizes) + "@{}}", r"\toprule",
           " & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{$N={n}$}}" for n in sizes) + r" \\",
           "".join(f"\\cmidrule(lr){{{2 + 3 * i}-{4 + 3 * i}}}" for i in range(len(sizes))),
           "Condition & " + " & ".join(["Success (95\\% CI)", "Culminated", "$\\Delta$ paired"] * len(sizes)) + r" \\", r"\midrule"]
    eqrows = []
    for cond, lab in ROBUST:
        cells = []
        for n in sizes:
            sub = [r for r in rows if r["cond"] == cond and r["n"] == n]
            if not sub:
                cells += ["--"] * 3; continue
            k = sum(1 for r in sub if r["success"]); lo, hi = wilson(k, len(sub))
            cells.append(f"{k}/{len(sub)} ({100*lo:.0f}--{100*hi:.0f}\\%)")
            cells.append(f"{100*mean([r['culminatedFrac'] for r in sub]):.0f}\\%")
            if cond == "default":
                cells.append("--")
            else:
                d = [y - x for x, y in paired([r for r in rows if r["n"] == n], "default", cond, lambda r: r["culminatedFrac"])]
                lo90, hi90, eq = equiv(d)
                cells.append(f"{100*mean(d):+.0f} $\\pm$ {100*ci(d):.0f}" + ("$^\\equiv$" if eq else ""))
                eqrows.append((cond, n, eq, lo90, hi90))
            nm = {"default": "Def", "pair1": "PairOne", "pair2": "PairTwo", "pair5": "PairFive", "lossy": "Lossy", "settle30": "Settle", "nolightlimit": "NoLim", "hearall": "HearAll", "nolisten": "NoListen",
                  "deafnb": "DeafNb", "pair15": "PairFifteen", "yb15": "YbFifteen", "yb30": "YbThirty", "lampnoisy": "LampNoisy", "hz1": "HzOne", "hz1t8": "HzOneT", "bcast": "Bcast"}[cond]
            if cond != "default":
                num(f"rob{nm}{sz_name(n)}Lo", 100 * lo90, "{:+.0f}"); num(f"rob{nm}{sz_name(n)}Hi", 100 * hi90, "{:+.0f}")
                num(f"rob{nm}{sz_name(n)}Eq", "yes" if eq else "no")
            sz = {20: "Twenty", 50: "Fifty"}.get(n, str(n))
            num(f"rob{nm}{sz}", str(k)); num(f"rob{nm}{sz}Cul", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}")
        out.append(lab + " & " + " & ".join(cells) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_robust.tex").write_text("\n".join(out) + "\n")
    num("eqMargin", 100 * MARGIN, "{:.0f}")
    num("eqCount", str(sum(1 for e in eqrows if e[2]))); num("eqTotal", str(len(eqrows)))
    by = defaultdict(list)
    for r in rows:
        by[(r["n"], r["seed"])].append(r)
    bb = [r["bytesPerS"] for r in rows if r["cond"] == "bcast" and r["n"] == 50 and "bytesPerS" in r]
    bd = [r["bytesPerS"] for r in rows if r["cond"] == "default" and r["n"] == 50 and "bytesPerS" in r]
    if bb:
        num("bytesBcastFifty", mean(bb), "{:.0f}"); num("kbitBcastFifty", mean(bb) * 50 * 8 / 1000, "{:.0f}")
    if bd:
        num("bytesDefFifty", mean(bd), "{:.0f}"); num("kbitDefFifty", mean(bd) * 50 * 8 / 1000, "{:.0f}")


def tab_radio():
    """Buildable radio at every size; every hardware stress at once, for own maps and touch-only; mechanism contrasts under broadcast."""
    rows = load("cycle_robust")
    out = [r"\begin{tabular}{@{}l r r r r@{}}", r"\toprule", r"Comparison (20 seeds each) & $N$ & Culminated & $\Delta$ paired (95\% CI) & 90\% CI within $\pm$10? \\", r"\midrule"]
    def line(lab, a, b, n, nm):
        sub = [r for r in rows if r["n"] == n]
        d = [y - x for x, y in paired(sub, a, b, lambda r: r["culminatedFrac"])]
        if not d:
            return
        lo, hi, eq = equiv(d)
        cb = mean([r["culminatedFrac"] for r in sub if r["cond"] == b])
        out.append(f"{lab} & {n} & {100*cb:.0f}\\% & {100*mean(d):+.1f} ({100*(mean(d)-ci(d)):+.1f} to {100*(mean(d)+ci(d)):+.1f}) & {'yes' if eq else 'no'} ({100*lo:+.0f} to {100*hi:+.0f}) \\\\")
        num(f"{nm}{sz_name(n)}D", 100 * mean(d), "{:+.1f}"); num(f"{nm}{sz_name(n)}Lo", 100 * (mean(d) - ci(d)), "{:+.1f}"); num(f"{nm}{sz_name(n)}Hi", 100 * (mean(d) + ci(d)), "{:+.1f}")
        num(f"{nm}{sz_name(n)}Cul", 100 * cb, "{:.0f}"); num(f"{nm}{sz_name(n)}Eq", "yes" if eq else "no")
        num(f"{nm}{sz_name(n)}EqLo", 100 * lo, "{:+.0f}"); num(f"{nm}{sz_name(n)}EqHi", 100 * hi, "{:+.0f}")
    for n in (20, 35, 50, 80):
        line("1 Hz broadcast vs.\\ 5 Hz default", "default", "bcast", n, "radio")
    num("radioEqList", ", ".join(str(n) for n in (20, 35, 50, 80) if NUM.get(f"radio{sz_name(n)}Eq") == "yes") or "none")
    out.append(r"\midrule")
    for n in (20, 50):
        line("All stresses at once vs.\\ default", "default", "combo", n, "combo")
        line("All stresses: touch-only vs.\\ own maps", "combo", "combonomap", n, "comboNoMap")
    out.append(r"\midrule")
    for b, lab, nm in (("bcastpos", "exact positions", "bcPos"), ("bcastwin", "touching body, remembered", "bcWin"), ("bcastposc", "positions of members in contact", "bcPosC"), ("bcastnomap", "touch-only steering", "bcNoMap")):
        line("Broadcast: " + lab + " vs.\\ own maps", "bcast", b, 50, nm)
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_radio.tex").write_text("\n".join(out) + "\n")
    bs = [r["bytesSlug"] for r in rows if r["cond"] == "bcast" and r["n"] == 50 and r.get("bytesSlug") is not None]
    if bs:
        num("bytesBcastSlugFifty", mean(bs), "{:.0f}")
    bd = [r["bytesSlug"] for r in rows if r["cond"] == "default" and r["n"] == 50 and r.get("bytesSlug") is not None]
    if bd:
        num("bytesDefSlugFifty", mean(bd), "{:.0f}")


HELD = [("default", "Own maps"), ("oraclepos", "Exact positions"), ("oraclewin", "Touching body, remembered for $T$"), ("nomap", "Touch-only steering")]


def tab_held():
    """Held-out seeds 121-220 (declared before running): do the main contrasts replicate?"""
    rows = load("cycle_held")
    out = [r"\begin{tabular}{@{}l r r r r@{}}", r"\toprule", r"Condition (seeds 121--220, 40 runs) & Success & Culminated & $\Delta$ vs.\ own maps (95\% CI) & Original seeds \\", r"\midrule"]
    orig = load("cycle_outcomes") + load("cycle_mech")
    for cond, lab in HELD:
        sub = [r for r in rows if r["cond"] == cond]
        k = sum(1 for r in sub if r["success"])
        cells = [f"{k}/{len(sub)}", f"{100*mean([r['culminatedFrac'] for r in sub]):.0f}\\%"]
        nm = {"default": "Own", "oraclepos": "Pos", "oraclewin": "Win", "nomap": "NoMap"}[cond]
        num(f"held{nm}Cul", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}"); num(f"held{nm}Succ", str(k)); num(f"held{nm}Runs", str(len(sub)))
        if cond == "default":
            cells += ["--", "--"]
        else:
            d = [y - x for x, y in paired(rows, "default", cond, lambda r: r["culminatedFrac"])]
            do = [y - x for x, y in paired(orig, "default", cond, lambda r: r["culminatedFrac"])]
            cells += [f"{100*mean(d):+.1f} ({100*(mean(d)-ci(d)):+.1f} to {100*(mean(d)+ci(d)):+.1f})", f"{100*mean(do):+.1f}"]
            num(f"held{nm}D", 100 * mean(d), "{:+.1f}"); num(f"held{nm}DLo", 100 * (mean(d) - ci(d)), "{:+.1f}"); num(f"held{nm}DHi", 100 * (mean(d) + ci(d)), "{:+.1f}")
        out.append(lab + " & " + " & ".join(cells) + r" \\")
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_held.tex").write_text("\n".join(out) + "\n")
    sf = [r["stalkFrac"] for r in rows if r["cond"] == "default" and r.get("stalkFrac") is not None]
    num("stalkMean", 100 * mean(sf), "{:.0f}"); num("stalkZero", 100 * sum(1 for x in sf if x == 0) / len(sf), "{:.0f}")


def sz_name(n):
    return {20: "Twenty", 35: "ThirtyFive", 50: "Fifty", 80: "Eighty"}.get(n, str(n))


MECH = [("ttl1", "Entry lifetime 1 s"), ("ttl2", "Entry lifetime 2 s"), ("ttl8", "Entry lifetime 8 s"),
        ("oracleposf", "Exact positions, refreshed at 4 Hz"), ("oracleposc", "Exact positions, map members in contact only"),
        ("oraclewin", "Touching body, remembered for $T$"), ("oraclelp", "Touching body, no memory, COM low-pass ($\\tau = T$)"), ("refr0", "Refractory 0 s"), ("refr1", "Refractory 1 s"), ("food", "Start with food (3 patches)"), ("feed", "Start with food (6 patches, 4$\\times$ longer)")]


def tab_mech():
    """Mechanism and biology ablations, paired against own maps (default) from cycle_outcomes on the same (N, seed)."""
    rows = load("cycle_mech") + [r for r in load("cycle_outcomes") if r["cond"] in ("default", "oraclepos", "oracle")]
    out = [r"\begin{tabular}{@{}l r r r r r@{}}", r"\toprule",
           r"Condition (40 runs) & Success & Culminated & $\Delta$ culminated vs.\ own maps (95\% CI) & McNemar own:other & First body \\", r"\midrule"]
    names = {"ttl1": "TtlOne", "ttl2": "TtlTwo", "ttl8": "TtlEight", "oracleposf": "PosF", "oracleposc": "PosC", "oraclewin": "Win", "refr0": "RefrZero", "refr1": "RefrOne", "food": "Food", "oraclelp": "Lp", "feed": "Feed"}
    for cond, lab in [("default", "Own maps (entry lifetime 4 s, refractory 4 s)")] + MECH[:7] + [("SEP", "")] + MECH[7:]:
        if cond == "SEP":
            out.append(r"\midrule"); continue
        sub = [r for r in rows if r["cond"] == cond]
        if not sub:
            continue
        k = sum(1 for r in sub if r["success"])
        cells = [f"{k}/{len(sub)}", f"{100*mean([r['culminatedFrac'] for r in sub]):.0f}\\%"]
        if cond == "default":
            cells += ["--", "--"]
        else:
            d = [y - x for x, y in paired(rows, "default", cond, lambda r: r["culminatedFrac"])]
            s = paired(rows, "default", cond, lambda r: r["success"])
            ow = sum(1 for x, y in s if x and not y); ot = sum(1 for x, y in s if y and not x)
            cells += [f"{100*mean(d):+.1f} ({100*(mean(d)-ci(d)):+.1f} to {100*(mean(d)+ci(d)):+.1f})", f"{ow}:{ot}"]
            nm = names[cond]
            num(f"mech{nm}Succ", str(k)); num(f"mech{nm}Cul", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}")
            num(f"mech{nm}D", 100 * mean(d), "{:+.1f}"); num(f"mech{nm}DLo", 100 * (mean(d) - ci(d)), "{:+.1f}"); num(f"mech{nm}DHi", 100 * (mean(d) + ci(d)), "{:+.1f}")
            num(f"mech{nm}McP", binom_two_sided(min(ow, ot), ow + ot), "{:.2g}")
            num(f"mech{nm}Body", 100 * mean([r["bodyFrac"] for r in sub]), "{:.0f}")
            ts = [r["tSlug"] for r in sub if r["tSlug"] is not None]
            num(f"mech{nm}TSlug", mean(ts), "{:.0f}")
            tp = [r["tPace"] for r in sub if r["tPace"] is not None]
            num(f"mech{nm}TPace", mean(tp), "{:.0f}")
        cells.append(f"{100*mean([r['bodyFrac'] for r in sub]):.0f}\\%")
        out.append(lab + " & " + " & ".join(cells) + r" \\")
    ts = [r["tSlug"] for r in rows if r["cond"] == "default" and r["tSlug"] is not None]
    num("mechOwnTSlug", mean(ts), "{:.0f}")
    num("mechOwnTPace", mean([r["tPace"] for r in rows if r["cond"] == "default" and r["tPace"] is not None]), "{:.0f}")
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_mech.tex").write_text("\n".join(out) + "\n")


DIM = [("dim", "Own maps + light fit across the map"), ("dimind", "Own maps, each robot on its own temporal gradient"), ("dimperm", "Own maps + fit to shuffled levels"),
       ("dimnofit", "Own maps, random fixed heading"), ("dimphoto", "Lone run-and-tumble, no relay"), ("dimnomap", "Touch-only steering"),
       ("dimlo", "Half gradient: own maps + fit"), ("dimindlo", "Half gradient: own temporal gradient"), ("dimphotolo", "Half gradient: lone run-and-tumble"),
       ("dimhi", "Double gradient: own maps + fit"), ("dimindhi", "Double gradient: own temporal gradient"), ("dimphotohi", "Double gradient: lone run-and-tumble")]


def tab_dim():
    rows = load("cycle_dim")
    sizes = sorted({r["n"] for r in rows})
    out = [r"\begin{tabular}{@{}l " + "r r " * len(sizes) + "r@{}}", r"\toprule",
           " & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{$N={n}$}}" for n in sizes) + r" & \\",
           "".join(f"\\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(sizes))),
           "Arm & " + " & ".join(["Success", "Culm."] * len(sizes)) + r" & $\Delta$ culm.\ vs.\ first row (95\% CI) \\", r"\midrule"]
    names = {"dim": "Fit", "dimnofit": "NoFit", "dimphoto": "Photo", "dimnomap": "NoMap", "dimind": "Ind", "dimperm": "Perm",
             "dimlo": "LoFit", "dimindlo": "LoInd", "dimphotolo": "LoPhoto", "dimhi": "HiFit", "dimindhi": "HiInd", "dimphotohi": "HiPhoto"}
    rows = [r for r in rows if r["cond"] in names]
    for cond, lab in DIM:
        cells = []
        for n in sizes:
            sub = [r for r in rows if r["cond"] == cond and r["n"] == n]
            cells += [f"{sum(1 for r in sub if r['success'])}/{len(sub)}", f"{100*mean([r['culminatedFrac'] for r in sub]):.0f}\\%"]
        sub = [r for r in rows if r["cond"] == cond]
        nm = names[cond]
        num(f"dim{nm}Cul", 100 * mean([r["culminatedFrac"] for r in sub]), "{:.0f}"); num(f"dim{nm}Succ", str(sum(1 for r in sub if r["success"])))
        num(f"dim{nm}Runs", str(len(sub)))
        ref = {"lo": "dimlo", "hi": "dimhi"}.get(cond[-2:], "dim") if cond not in ("dimphoto",) else "dim"
        if cond in (ref,):
            cells.append("--")
        else:
            d = [y - x for x, y in paired(rows, ref, cond, lambda r: r["culminatedFrac"])]
            cells.append(f"{100*mean(d):+.1f} ({100*(mean(d)-ci(d)):+.1f} to {100*(mean(d)+ci(d)):+.1f})")
            num(f"dim{nm}D", 100 * mean(d), "{:+.1f}"); num(f"dim{nm}DLo", 100 * (mean(d) - ci(d)), "{:+.1f}"); num(f"dim{nm}DHi", 100 * (mean(d) + ci(d)), "{:+.1f}")
        out.append(lab + " & " + " & ".join(cells) + r" \\")
        if cond in ("dimnomap", "dimphotolo"):
            out.append(r"\midrule")
    out += [r"\bottomrule", r"\end{tabular}"]
    (GEN / "tab_dim.tex").write_text("\n".join(out) + "\n")
    num("dimSeeds", str(len({r["seed"] for r in rows})))
    assert all(len([r for r in rows if r["cond"] == c and r["n"] == n]) == len({r["seed"] for r in rows}) for c, _ in DIM for n in sizes), "tab_dim: a row has a different number of seeds"


def wilson(k, n, z=1.96):
    """95% Wilson score interval for k successes in n runs."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load_site_r():
    return 5.0


# ---------------- Teaser: one life cycle ----------------
def stage_picks(rec):
    frames = rec["frames"]
    picks = []
    feed = [f for f in frames if f["lead"] == 0 and f["cyc"] == 1 and f["foods"]]
    if feed:
        picks.append(("Feed", feed[len(feed) // 3]))
    if rec.get("wave") is not None:
        picks.append(("Starve & stream", frames[rec["wave"]]))
    # first cycle only, and each stage's window ends when the lead stage first moves past it
    first = {}
    for i, f in enumerate(frames):
        if f["cyc"] == 1:
            first.setdefault(f["lead"], i)
    for stage, name, frac in ((2, "Slug", 2 / 3), (3, "Culminate", 1 / 2), (4, "Stalk & spores", 1 / 2)):
        if stage not in first:
            continue
        end = min([first[s2] for s2 in first if s2 > stage] + [len(frames)])
        fs = [f for f in frames[first[stage]:end] if f["lead"] == stage and f["cyc"] == 1]
        if fs:
            picks.append((name, fs[min(len(fs) - 1, int(len(fs) * frac))]))
    return picks


def draw_frame(ax, rec, f, pulses=True):
    AW, AH = rec["AW"], rec["AH"]
    board(ax, AW, AH)
    lx, ly = f["lamp"]
    for k, a in ((2.0, 0.12), (1.4, 0.18), (1.0, 0.3)):
        ax.add_patch(Circle((lx, ly), rec["siteR"] * k, facecolor="#f6d77a", edgecolor="none", alpha=a))
    for x, y, a in f["foods"]:
        ax.add_patch(Circle((x, y), 2.5 * math.sqrt(max(0.15, a)), facecolor="#8cc97a", edgecolor="#4f8f43", linewidth=0.8))
    if pulses:
        for u in f["u"]:
            if 0 <= u[5] < 0.9:
                ax.add_patch(Circle((u[0], u[1]), 1 + u[5] * rec["hear"], facecolor="none", edgecolor=LED["stream"], alpha=0.5 * (1 - u[5] / 0.9), linewidth=0.7))
    robots(ax, f["u"], ledcol)
    for u in f["u"]:
        if u[7]:
            ax.add_patch(Circle((u[0], u[1]), 1.5, facecolor="none", edgecolor=LED["stream"], linewidth=1.0))


def fig_teaser():
    rec = load("rec_v4")
    picks = stage_picks(rec)
    fig, axs = plt.subplots(1, len(picks), figsize=(7.2, 1.45))
    for ax, (name, f) in zip(axs, picks):
        draw_frame(ax, rec, f)
        ax.set_title(f"{name} ({f['t']:.0f} s)", fontsize=8.5, color=INK)
    fig.tight_layout(pad=0.3, w_pad=0.4)
    fig.savefig(FIG / "fig_teaser.png", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def fig_waves():
    rec = load("rec_v4")
    f = rec["frames"][rec["wave"]]
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    draw_frame(ax, rec, f)
    ax.set_title(f"Relay waves and streams, t = {f['t']:.0f} s", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_waves.png")
    plt.close(fig)
    num("waveT", f["t"], "{:.0f}")


# ---------------- Fig: one robot's believed map vs truth ----------------
def fig_mapsnap():
    snap = load("rec_v4")["snap"]
    fig, ax = plt.subplots(figsize=(3.3, 2.9))
    ax.set_aspect("equal"); ax.grid(False); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    true = {i: (u[0], u[1]) for i, u in enumerate(snap["u"])}
    known = {m[0] for m in snap["map"] if m[0] in true}
    robots(ax, [u for i, u in enumerate(snap["u"]) if i in known], lambda u: LED["slug"], lw=1.2)
    ox, oy = snap["x"], snap["y"]
    for i, dx, dy in snap["map"]:
        if i not in true:
            continue
        gx, gy = ox + dx, oy + dy
        tx, ty = true[i]
        ax.plot([gx, tx], [gy, ty], color=PLUM, lw=0.6, alpha=0.6)
        ax.add_patch(Circle((gx, gy), 0.85, facecolor="none", edgecolor=PLUM, linewidth=0.9, linestyle=(0, (2, 1.5))))
    me = snap["u"][snap["id"]]
    ax.add_patch(Circle((me[0], me[1]), 1.35, facecolor="none", edgecolor=INK, linewidth=1.6))
    ax.plot([snap["tc"]["x"]], [snap["tc"]["y"]], marker="X", color=INK, ms=8, mew=0)
    ax.plot([snap["ec"]["x"]], [snap["ec"]["y"]], marker="X", color=PLUM, ms=8, mew=0)
    xs = [u[0] for i, u in enumerate(snap["u"]) if i in known]; ys = [u[1] for i, u in enumerate(snap["u"]) if i in known]
    ax.set_xlim(min(xs) - 3, max(xs) + 3); ax.set_ylim(max(ys) + 3, min(ys) - 3)
    ax.set_title(f"Robot #{snap['id']}'s map holds {snap['know']} robots\n({snap['truth']} in its blob); COM off by {snap['comErr']:.1f} r", fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "fig_map_snapshot.png")
    plt.close(fig)
    num("snapComErr", snap["comErr"], "{:.1f}")


def write_numbers():
    # a partial run (e.g. `plot.py teaser`) keeps the numbers it did not recompute
    import re
    path = GEN / "numbers.tex"
    old = {}
    if path.exists():
        for line in path.read_text().splitlines():
            m = re.match(r"\\newcommand\{\\(\w+)\}\{(.*)\}$", line)
            if m:
                old[m.group(1)] = m.group(2)
    merged = {**old, **NUM} if PARTIAL else dict(NUM)
    NUM.clear(); NUM.update(merged)
    lines = ["% Generated by experiments/plot.py from experiments/results/*.json. Do not edit by hand."]
    for k in sorted(NUM):
        lines.append(f"\\newcommand{{\\{k}}}{{{NUM[k]}}}")
    (GEN / "numbers.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    import sys
    want = set(sys.argv[1:])
    for name, f in [("slug", fig_slug), ("slug4", tab_slug4), ("maps", fig_maps), ("scaling", fig_scaling), ("cycle", fig_cycle), ("robust", tab_robust),
                    ("mech", tab_mech), ("dim", tab_dim), ("radio", tab_radio), ("held", tab_held),
                    ("teaser", fig_teaser), ("waves", fig_waves), ("snap", fig_mapsnap)]:
        if not want or name in want:
            try:
                f()
            except FileNotFoundError as e:
                print("skipped", name, "(missing", pathlib.Path(e.filename).name + ")")
                SKIPPED.append(name)
    # A full run rewrites numbers.tex from scratch, so no stale macro survives. A partial run, or a full run where a part
    # was skipped (run `node experiments/record.mjs` first for the teaser, waves and snapshot), keeps the numbers it did not recompute.
    PARTIAL = bool(want) or bool(SKIPPED)
    if SKIPPED and not want:
        print("WARNING: kept old numbers for skipped parts:", ", ".join(SKIPPED))
    write_numbers()
    print("figures written to", FIG, "and numbers to", GEN / "numbers.tex")
