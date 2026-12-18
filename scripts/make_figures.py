#!/usr/bin/env python3
"""
Generate every figure in the manuscript from the CSV files in ../data.

Usage (from the project root):
    python scripts/make_figures.py

Requirements: Python >= 3.9, numpy, pandas, matplotlib (tested with
numpy 2.x, pandas 2.x/3.x, matplotlib 3.x).

Every numerical value plotted comes from a CSV row that names its primary
source (BibTeX key + table/section locator), except Figures 1 and 5 (conceptual diagrams) and Figure 8, which is an
analytic illustration of Eq. (compounding error) and uses no empirical data. fig7_system_mapping (Figure 6 in the revised paper) and the
solid arrows of Figure 1 are computed from the authors' coding in data/system_mapping.csv
(protocol: coding/CODING_PROTOCOL.md). The script also writes data/scaling_sensitivity.csv
(Table 3) and data/dependency_shares.csv (Figure 6b).
Figures are written to ../figures as both vector PDF (for LaTeX) and PNG.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Style: one validated categorical palette (fixed order), one sequential ramp,
# recessive grid and axes, text in neutral ink (never series colour).
# ---------------------------------------------------------------------------
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
BLUE_RAMP = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7",
             "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95"]
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
GRID, AXIS = "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2,
    "axes.titlesize": 10,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelcolor": INK2,
    "ytick.labelcolor": INK2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "figure.facecolor": "white",
})

LAYERS = [
    "Mathematical & computational foundations",
    "Symbolic AI & knowledge representation",
    "Statistical machine learning",
    "Deep representation learning",
    "Attention mechanisms",
    "Transformers & scalable sequence models",
    "Foundation models & SSL pretraining",
    "Generative foundation models & LLMs",
    "Aligned & augmented systems",
    "Multimodal & embodied AI",
    "Agentic AI systems",
]
MECHANISMS = ["Scaling", "Alignment", "Retrieval &\nexternal knowledge",
              "Architectural\nefficiency", "Generative\nmechanisms",
              "Safety, security,\nsustainability,\ngovernance"]


def save(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print(f"  wrote figures/{name}.pdf and .png")


# ---------------------------------------------------------------------------
# Figure 1 - The Layered Abstraction Framework (conceptual diagram)
# ---------------------------------------------------------------------------
def fig_framework() -> None:
    """Trunk-and-branch structure (revised after peer review).

    Solid arrows: component dependency, drawn where most coded systems whose
    primary layer is the upper node rely on the lower node (Figure 6b,
    data/system_mapping.csv). Dashed grey arrows: historical, limitation-driven
    succession without component dependency, or an optional input. Dotted
    orange arrow: reuse / re-emergence of a lower layer inside later systems.
    """
    fig, ax = plt.subplots(figsize=(7.4, 7.4))
    ax.set_xlim(-1.5, 12.2)
    ax.set_ylim(-2.3, 11.3)
    ax.axis("off")
    h, step = 0.62, 0.98
    Y = {k: (k - 1) * step for k in range(1, 9)}
    Y[9] = Y[10] = Y[8] + 1.25
    Y[11] = Y[9] + 1.25
    TX, TW = 0.3, 5.6                      # trunk boxes
    X = {k: (TX, TW) for k in range(1, 9)}
    X[9], X[10], X[11] = (TX, 2.75), (TX + 2.85, 2.75), (TX, TW)
    names = {1: "Mathematical & computational foundations", 2: "Symbolic AI & knowledge representation",
             3: "Statistical machine learning", 4: "Deep representation learning", 5: "Attention mechanisms",
             6: "Transformers & scalable sequence models", 7: "Foundation models & large-scale pretraining",
             8: "Generative foundation models & LLMs", 9: "Aligned &\naugmented systems",
             10: "Multimodal &\nembodied AI", 11: "Agentic AI systems"}
    for k in range(1, 12):
        x, w = X[k]
        ax.add_patch(FancyBboxPatch((x, Y[k]), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=BLUE_RAMP[k - 1], ec="white", lw=1.5, zorder=2))
        txt = "white" if k >= 6 else INK
        ax.text(x + 0.12, Y[k] + h / 2, f"L{k}", va="center", ha="left", fontsize=7.8,
                fontweight="bold", color=txt, zorder=3)
        ax.text(x + (0.55 if k == 9 else 0.72), Y[k] + h / 2, names[k], va="center", ha="left",
                fontsize=6.0 if k in (9, 10) else 6.6,
                color=txt, zorder=3, linespacing=1.0)
    ax.text(TX + TW, Y[1] - 0.12, "L1 is used by every layer and is not coded", ha="right", va="top",
            fontsize=5.6, color=INK2, style="italic", zorder=3)

    def arrow(p0, p1, kind):
        sty = {"dep": dict(color=INK, lw=1.3, ls="-"),
               "hist": dict(color=MUTED, lw=1.2, ls=(0, (3, 2))),
               "reuse": dict(color=CAT[1], lw=1.3, ls=(0, (1, 1.4)))}[kind]
        ax.annotate("", xy=p1, xytext=p0, zorder=1,
                    arrowprops=dict(arrowstyle="-|>", shrinkA=0, shrinkB=0, **sty))

    cx = TX + TW / 2
    for a, b in [(2, 3), (3, 4)]:
        arrow((cx, Y[a] + h), (cx, Y[b]), "hist")
    for a in range(4, 8):
        arrow((cx, Y[a] + h), (cx, Y[a + 1]), "dep")
    arrow((1.6, Y[8] + h), (1.6, Y[9]), "dep")                 # L8 -> L9
    arrow((4.6, Y[8] + h), (4.6, Y[10]), "dep")                # L8 -> L10
    arrow((1.6, Y[9] + h), (1.6, Y[11]), "dep")                # L9 -> L11
    arrow((4.6, Y[10] + h), (4.6, Y[11]), "hist")              # L10 -> L11 (optional)
    # reuse edge in the left margin: later systems -> L2
    ax.plot([-0.45, -0.45], [Y[11] + h / 2, Y[2] + h / 2 + 0.05], color=CAT[1], lw=1.3, ls=(0, (1, 1.4)))
    ax.plot([-0.45, TX - 0.3 if False else TX], [Y[11] + h / 2] * 2, color=CAT[1], lw=1.3, ls=(0, (1, 1.4)))
    arrow((-0.45, Y[2] + h / 2), (TX, Y[2] + h / 2), "reuse")
    ax.text(-0.75, (Y[2] + Y[11]) / 2 + 0.3, "reuse of symbolic search and deduction\n(AlphaGo, AlphaGeometry, tools in agents)",
            rotation=90, fontsize=5.8, color=INK2, ha="center", va="center")
    note = dict(fontsize=5.9, color=INK2, ha="left", va="center")
    ax.text(TX + TW + 0.15, (Y[2] + Y[4] + h) / 2, "paradigm\nsuccession:\nlimitation-driven,\nno component\nreuse", **note)
    ax.text(TX + TW + 0.15, (Y[4] + Y[8] + h) / 2, "dependency\ntrunk\nL4 → L8", **note)
    ax.text(TX + TW + 0.15, Y[9] - 0.3, "branches\nabove L8", **note)

    # same order as Section 6 and Table 6
    spans = [(6, 11), (4, 11), (8, 11), (7, 11), (4, 10), (7, 11)]
    labels = ["Scaling", "Architectural\nefficiency", "Alignment", "Retrieval &\nexternal memory",
              "Generative\nmechanisms", "Safety, security,\nsustainability,\ngovernance"]
    cx0, cw = 8.05, 0.55
    for j, (lab, (lo, hi)) in enumerate(zip(labels, spans)):
        x = cx0 + j * (cw + 0.1)
        ax.add_patch(FancyBboxPatch((x, Y[lo]), cw, Y[hi] + h - Y[lo], boxstyle="round,pad=0.01,rounding_size=0.08",
                                    fc=CAT[j], ec="white", lw=1.2, alpha=0.88))
        ax.text(x + cw / 2, -0.15, lab, rotation=90, ha="center", va="top", fontsize=6.1, color=INK)
    ax.text(cx0 + 3 * (cw + 0.1) - 0.05, Y[11] + h + 0.45, "Cross-cutting\nmechanisms", ha="center",
            fontsize=8, fontweight="bold", color=INK)
    ax.text(cx, Y[11] + h + 0.45, "Abstraction layers", ha="center", fontsize=8, fontweight="bold", color=INK)

    from matplotlib.lines import Line2D
    hs = [Line2D([0], [0], color=INK, lw=1.3), Line2D([0], [0], color=MUTED, lw=1.2, ls=(0, (3, 2))),
          Line2D([0], [0], color=CAT[1], lw=1.3, ls=(0, (1, 1.4)))]
    ax.legend(hs, ["component dependency (supported by coded systems)", "historical succession, or optional input",
                   "reuse of a lower layer"], loc="lower left", bbox_to_anchor=(0.0, 0.0), fontsize=6.2)
    save(fig, "fig1_laf_framework")


# ---------------------------------------------------------------------------
# Figure 2 - Milestones by layer (dates of cited primary works)
# ---------------------------------------------------------------------------
def fig_milestones() -> None:
    df = pd.read_csv(DATA / "milestones.csv").sort_values(["year", "layer"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.8, 6.6))
    y = np.arange(len(df))[::-1]
    for yy, (_, r) in zip(y, df.iterrows()):
        ax.plot([1944, r.year], [yy, yy], color=GRID, lw=0.8, zorder=1)
        col = BLUE_RAMP[min(10, int(r.layer) - 1)]
        ax.scatter(r.year, yy, s=46, color=col, edgecolor=INK2, lw=0.6, zorder=3)
        ax.text(r.year + 1.0, yy, f"L{int(r.layer)}", va="center", fontsize=6.5, color=INK2)
    ax.set_yticks(y)
    ax.set_yticklabels(df.work, fontsize=6.8)
    ax.set_xlim(1944, 2030)
    ax.set_ylim(-0.8, len(df) - 0.2)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Year of first public release of the cited work (shade and label = LAF layer)")
    ax.set_title("Representative primary works, in chronological order")
    save(fig, "fig2_milestones")


# ---------------------------------------------------------------------------
# Figure 3 - Chinchilla parametric loss: iso-loss contours and compute-optimal
# frontiers for two published fits, with disclosed models overlaid.
# L(N, D) = E + A / N^alpha + B / D^beta,  C ~= 6 N D  (Hoffmann et al., 2022)
# ---------------------------------------------------------------------------
def optimal_frontier(E, A, B, a, b, C):
    """Closed-form minimiser of L(N, D) subject to 6ND = C (Hoffmann et al., Eq. 4)."""
    G = (a * A / (b * B)) ** (1.0 / (a + b))
    N = G * (C / 6.0) ** (b / (a + b))
    D = (C / 6.0) / N
    return N, D


def scaling_sensitivity() -> pd.DataFrame:
    """Sensitivity of the compute-optimal ratio D*/N* (Eq. 11) to the fitted constants.

    Writes data/scaling_sensitivity.csv with, at C = 1e23, 1e24, 1e25 FLOPs:
      * the ratio under each fit in data/chinchilla_fits.csv;
      * one-at-a-time +/-1 SE perturbations of the Besiroglu et al. refit
        (data/besiroglu_uncertainty.csv). These ignore the covariance of the
        constants, which is not published, and show how ill-conditioned the
        ratio is with respect to any single constant; the joint 80% interval
        reported by Besiroglu et al. (4-40 at >= 1e26 FLOP) is the appropriate
        summary of parameter uncertainty.
    """
    fits = pd.read_csv(DATA / "chinchilla_fits.csv")
    unc = pd.read_csv(DATA / "besiroglu_uncertainty.csv").set_index("quantity")
    rows = []
    for C in (1e23, 1e24, 1e25):
        for _, f in fits.iterrows():
            n, d = optimal_frontier(f.E, f.A, f.B, f.alpha, f.beta, C)
            rows.append(dict(compute_flops=C, case=f.fit, tokens_per_param=round(d / n, 1)))
        base = dict(A=482.01, B=2085.43, alpha=0.3478, beta=0.3658)
        for q in ("A", "B", "alpha", "beta"):
            for sgn in (-1, 1):
                p = dict(base)
                p[q] += sgn * unc.loc[q, "standard_error"]
                n, d = optimal_frontier(1.8172, p["A"], p["B"], p["alpha"], p["beta"], C)
                rows.append(dict(compute_flops=C, case=f"Refit, {q} {'-' if sgn < 0 else '+'}1 SE",
                                 tokens_per_param=round(d / n, 1)))
    out = pd.DataFrame(rows)
    out.to_csv(DATA / "scaling_sensitivity.csv", index=False)
    print("  wrote data/scaling_sensitivity.csv")
    return out


def fig_chinchilla() -> None:
    fits = pd.read_csv(DATA / "chinchilla_fits.csv")
    unc = pd.read_csv(DATA / "besiroglu_uncertainty.csv").set_index("quantity")
    models = pd.read_csv(DATA / "model_scale.csv")
    models = models[(models.architecture == "dense") & models.train_tokens_B.notna()]

    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.5), gridspec_kw={"wspace": 0.32})

    # (a) contours of the original (unrounded) fit
    f0 = fits.iloc[0]
    N = np.logspace(8, 12.3, 300)
    D = np.logspace(9, 13.5, 300)
    NN, DD = np.meshgrid(N, D)
    L = f0.E + f0.A / NN ** f0.alpha + f0.B / DD ** f0.beta
    ax = axes[0]
    levels = [1.9, 2.0, 2.1, 2.3, 2.6, 3.0]
    cs = ax.contour(NN, DD, L, levels=levels, colors=[BLUE_RAMP[k] for k in (10, 9, 8, 7, 5, 3)], linewidths=1.0)
    # label each contour with plain text at a point inside the axes (no inline gaps)
    for lev, col in zip(levels, [BLUE_RAMP[k] for k in (10, 9, 8, 7, 5, 3)]):
        for n_try in (8e11, 3e11, 1e11, 3e10, 1e10, 3e9, 1e9):
            rest = lev - f0.E - f0.A / n_try ** f0.alpha
            if rest > 0:
                d_try = (f0.B / rest) ** (1 / f0.beta)
                if 1.6e9 < d_try < 1.5e13:
                    ax.text(n_try, d_try, f"{lev:.1f}", fontsize=6.3, color=col, ha="center", va="center",
                            bbox=dict(fc="white", ec="none", pad=0.4), zorder=4)
                    break
    for Cflops, xt in ((1e21, 1.5e9), (1e23, 3e10), (1e25, 2e11)):
        n = np.logspace(8, 12.3, 50)
        ax.plot(n, Cflops / (6 * n), color=MUTED, lw=0.8, ls=":")
        ax.text(xt, Cflops / (6 * xt) * 1.2, f"C=10$^{{{int(np.log10(Cflops))}}}$", fontsize=6, color=MUTED,
                rotation=-33, clip_on=True)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1e8, 2e12); ax.set_ylim(1e9, 3e13)
    ax.set_xlabel("Parameters N"); ax.set_ylabel("Training tokens D")
    ax.set_title("(a) Iso-loss contours, Hoffmann et al. fit", fontsize=8.5)

    # (b) compute-optimal tokens/parameter under each fit vs. disclosed models
    ax = axes[1]
    ax.axvspan(1e23, 1e25, color=GRID, alpha=0.55, lw=0, zorder=0)
    ax.text(1e24, 0.36, "range quoted in text", ha="center", va="bottom", fontsize=5.6, color=INK2)
    C = np.logspace(20, 26.5, 200)
    style = {0: dict(color=CAT[0], lw=2, ls="-"), 1: dict(color=CAT[1], lw=2, ls="-"),
             2: dict(color=CAT[0], lw=1.1, ls=(0, (3, 2)))}
    short = {0: "Hoffmann et al. fit (unrounded)", 1: "Besiroglu et al. refit",
             2: "Hoffmann et al., rounded as printed"}
    for k, f in fits.iterrows():
        n, d = optimal_frontier(f.E, f.A, f.B, f.alpha, f.beta, C)
        ax.plot(C, d / n, label=short[k], **style[k])
    lo, hi = unc.loc["tokens_per_param_80CI_low_at_1e26", "estimate"], unc.loc["tokens_per_param_80CI_high_at_1e26", "estimate"]
    ax.errorbar([1e26], [np.sqrt(lo * hi)], yerr=[[np.sqrt(lo * hi) - lo], [hi - np.sqrt(lo * hi)]], fmt="none",
                ecolor=CAT[1], capsize=3, lw=1.4)
    ax.text(1.25e26, lo * 0.85, "refit 80% CI\nat 10$^{26}$ (4\u201340)", fontsize=5.6, color=INK2, va="top", ha="center")
    ax.axhline(20, color=MUTED, lw=0.9, ls="--")
    ax.text(1.3e20, 17.5, "20 tokens/param", fontsize=6.0, color=INK2, va="top")
    Cm = 6 * models.params_total_B * 1e9 * models.train_tokens_B * 1e9
    ratio = models.train_tokens_B / models.params_total_B
    ax.scatter(Cm, ratio, s=30, color=INK2, zorder=3, edgecolor="white", linewidth=1.0, label="Disclosed dense models")
    for (_, r), c, q in zip(models.iterrows(), Cm, ratio):
        # offsets (points) and alignment chosen so that no label overlaps a point, line or other label
        place = {"Chinchilla": ((4, -11), "left"), "LLaMA-65B": ((-18, -16), "right"),
                 "Llama 2 70B": ((6, 12), "left"), "Gopher": ((-6, -4), "right"),
                 "PaLM": ((5, 2), "left")}
        off, ha = place.get(r.model, ((3, 3), "left"))
        lead = dict(arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=0, shrinkB=2)) \
            if r.model in ("LLaMA-65B", "Llama 2 70B") else {}
        ax.annotate(r.model, (c, q), xytext=off, textcoords="offset points", fontsize=5.4, color=INK2,
                    ha=ha, **lead)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_ylim(0.3, 900)
    ax.set_xlabel("Training compute C ≈ 6ND (FLOPs)")
    ax.set_ylabel("Tokens per parameter D/N")
    ax.set_title("(b) Compute-optimal D/N and its sensitivity", fontsize=8.5)
    ax.legend(fontsize=5.4, loc="upper left")
    save(fig, "fig3_chinchilla_scaling")


# ---------------------------------------------------------------------------
# Figure 4 - Disclosed parameter counts over time (dense vs. sparse)
# ---------------------------------------------------------------------------
def fig_model_scale() -> None:
    df = pd.read_csv(DATA / "model_scale.csv")
    df["t"] = pd.to_datetime(df.arxiv_month)
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    dense = df[df.architecture == "dense"]
    sparse = df[df.architecture != "dense"]
    ax.scatter(dense.t, dense.params_total_B, s=40, color=CAT[0], edgecolor="white", lw=1.2, zorder=3,
               label="Dense (total = active)")
    ax.scatter(sparse.t, sparse.params_total_B, s=40, color=CAT[1], edgecolor="white", lw=1.2, zorder=3,
               marker="D", label="Sparse MoE, total parameters")
    sa = sparse.dropna(subset=["params_active_B"])
    ax.scatter(sa.t, sa.params_active_B, s=40, facecolor="white", edgecolor=CAT[1], lw=1.4, zorder=3,
               marker="D", label="Sparse MoE, active per token")
    for _, r in sa.iterrows():
        ax.plot([r.t, r.t], [r.params_active_B, r.params_total_B], color=CAT[1], lw=0.9, zorder=2)
    offs = {"MT-NLG": (-30, 5), "PaLM": (4, 3), "LLaMA-65B": (-20, -11), "Llama 2 70B": (4, 4),
            "Gopher": (4, -8)}
    for _, r in df.iterrows():
        ax.annotate(r.model, (r.t, r.params_total_B), xytext=offs.get(r.model, (4, 3)),
                    textcoords="offset points", fontsize=6, color=INK2)
    ax.set_yscale("log")
    ax.set_ylabel("Parameters (billions, log scale)")
    ax.set_xlabel("Date of first preprint")
    ax.set_title("Parameter counts disclosed in primary sources")
    ax.legend(fontsize=6.8, loc="lower right")
    save(fig, "fig4_model_scale")


# ---------------------------------------------------------------------------
# Figure 5 - Generic LLM-orchestrated multi-agent system (conceptual diagram,
# drawn by the authors; no third-party figure reproduced)
# ---------------------------------------------------------------------------
def fig_agent_orchestration() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.7))
    ax.set_xlim(0, 11); ax.set_ylim(0, 6.6); ax.axis("off")

    def box(x, y, w, h, title, sub, fc, tc="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=fc, ec="white", lw=1.5, zorder=2))
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center", fontsize=8.2,
                fontweight="bold", color=tc, zorder=3)
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center", fontsize=6.4, color=tc, zorder=3)

    def path(pts, col=INK2, ls="-", head=True, both=False):
        xs, ys = zip(*pts)
        ax.plot(xs[:-1] + (xs[-1],), ys, color=col, lw=1.1, ls=ls, zorder=1)
        if head:
            ax.annotate("", xy=pts[-1], xytext=pts[-2],
                        arrowprops=dict(arrowstyle="<|-|>" if both else "-|>", color=col, lw=1.1, ls=ls))

    def label(x, y, t, ha="center"):
        ax.text(x, y, t, fontsize=6.3, color=INK2, ha=ha, va="center", zorder=3,
                bbox=dict(fc="white", ec="none", pad=0.6))

    D, M, L = BLUE_RAMP[10], BLUE_RAMP[7], BLUE_RAMP[2]
    # top row
    box(0.2, 5.2, 2.2, 1.0, "User goal", "task + constraints", L, INK)
    box(3.5, 5.2, 3.0, 1.0, "Orchestrator", "plan, decompose, assign  [L8\u2013L9]", D)
    box(8.1, 5.2, 2.4, 1.0, "Human approval", "consequential actions", CAT[3], INK)
    path([(2.4, 5.7), (3.5, 5.7)])
    path([(6.5, 5.7), (8.1, 5.7)], both=True); label(7.3, 6.0, "request / decision")
    # assignment bus
    path([(5.0, 5.2), (5.0, 4.55)], head=False)
    path([(1.65, 4.55), (8.35, 4.55)], head=False)
    label(2.6, 4.75, "assign subtasks")
    xs = [1.65, 5.0, 8.35]
    for x in xs:
        path([(x, 4.55), (x, 3.95)])
    agents = [("Retrieval agent", "search, documents  [L9]"), ("Analysis agent", "reason, compute  [L8\u2013L9]"),
              ("Perception agent", "images, sensors  [L10]")]
    for x, (t, sname) in zip(xs, agents):
        box(x - 1.45, 3.0, 2.9, 0.95, t, sname, M)
    # actions bus to tools
    for x in xs:
        path([(x, 3.0), (x, 2.45)], head=False)
    path([(1.65, 2.45), (8.35, 2.45)], head=False)
    path([(2.4, 2.45), (2.4, 1.95)])
    label(6.65, 2.65, "tool calls and actions")
    # bottom row
    box(0.2, 1.0, 4.4, 0.95, "Tools & environment", "APIs, code, databases, lab  [L9, L11]", L, INK)
    box(5.3, 1.0, 2.2, 0.95, "Verifier", "check results", CAT[2], INK)
    box(8.1, 1.0, 2.4, 0.95, "State & memory", "provenance, logs  [L9]", L, INK)
    path([(4.6, 1.47), (5.3, 1.47)]); label(4.95, 0.75, "observations")
    path([(7.5, 1.47), (8.1, 1.47)])
    # feedback loop on the right margin
    path([(10.5, 1.47), (10.8, 1.47), (10.8, 4.85), (6.2, 4.85), (6.2, 5.2)], col=CAT[1], ls="--")
    label(10.8, 3.4, "updated\nstate", ha="center")
    ax.text(5.5, 0.32, "Cross-cutting: alignment (permissions), safety & security (sandboxing, audit), "
            "efficiency (cost per step)", ha="center", fontsize=6.4, color=INK2, style="italic")
    save(fig, "fig5_agent_orchestration")

# ---------------------------------------------------------------------------
# Figure 5 - Compounding error in multi-step workflows (analytic, Eq. r^T)
# ---------------------------------------------------------------------------
def fig_compounding() -> None:
    T = np.arange(1, 101)
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    for k, (r, tl) in enumerate(zip([0.999, 0.99, 0.95, 0.90], [100, 100, 30, 12])):
        ax.plot(T, r ** T, color=CAT[k], lw=2)
        ax.text(tl + 1.5, r ** tl + 0.02, f"r = {r}", fontsize=7, va="bottom", color=INK2)
    ax.set_xlim(1, 112); ax.set_ylim(0, 1.02)
    ax.set_xlabel("Number of sequential steps T")
    ax.set_ylabel("P(all steps succeed) = r$^T$")
    ax.set_title("Illustrative end-to-end reliability under independence")
    save(fig, "fig8_compounding_error")


# ---------------------------------------------------------------------------
# Figure 6 - IEA data-centre electricity (all data centres, not AI alone)
# ---------------------------------------------------------------------------
def fig_iea() -> None:
    df = pd.read_csv(DATA / "iea_datacentre.csv")
    fig, ax = plt.subplots(figsize=(5.0, 3.2))
    ax.bar(df.year.astype(str), df.value_TWh, width=0.5, color=CAT[0], edgecolor="white", lw=2)
    r = df.dropna(subset=["low_TWh"]).iloc[0]
    i = list(df.year).index(r.year)
    ax.errorbar(i, r.value_TWh, yerr=[[r.value_TWh - r.low_TWh], [r.high_TWh - r.value_TWh]],
                fmt="none", ecolor=INK2, capsize=5, lw=1.2)
    for k, row in df.iterrows():
        ax.text(k, row.value_TWh / 2, f"{row.value_TWh:,.0f}", ha="center", color="white", fontsize=8, fontweight="bold")
    ax.text(i + 0.3, r.high_TWh, "700–1,700 TWh\nacross IEA cases", fontsize=6.5, color=INK2, va="top")
    ax.set_ylabel("Electricity consumption (TWh)")
    ax.set_title("Global data-centre electricity, IEA (2025) Base Case")
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 1850)
    ax.set_axisbelow(True)
    save(fig, "fig6_iea_datacentre")


# ---------------------------------------------------------------------------
# Figure 7 - Mapping representative systems onto the LAF (authors' coding)
# ---------------------------------------------------------------------------
def _layer_set(v) -> set[int]:
    if pd.isna(v) or str(v).strip() in ("", "nan"):
        return set()
    return {int(float(t)) for t in str(v).split(";") if t.strip()}


def dependency_shares() -> pd.DataFrame:
    """s_ik = share of coded systems with primary layer i that rely on layer k (Eq. 2)."""
    df = pd.read_csv(DATA / "system_mapping.csv")
    rows = []
    for i in range(2, 12):
        sub = df[df.primary_layer == i]
        for k in range(2, 12):
            if k == i or len(sub) == 0:
                continue
            c = sum(k in _layer_set(u) for u in sub.uses_layers)
            rows.append(dict(primary_layer=i, n_systems=len(sub), relied_on_layer=k, count=c,
                             share=round(c / len(sub), 2)))
    out = pd.DataFrame(rows)
    out.to_csv(DATA / "dependency_shares.csv", index=False)
    print("  wrote data/dependency_shares.csv")
    return out


def fig_mapping() -> None:
    df = pd.read_csv(DATA / "system_mapping.csv")
    layers = list(range(2, 12))  # L1 is universal and not coded
    M = np.zeros((len(df), len(layers)))
    for r_i, r in df.iterrows():
        for u in _layer_set(r.uses_layers):
            M[r_i, layers.index(u)] = 1
        M[r_i, layers.index(int(r.primary_layer))] = 2
    fig = plt.figure(figsize=(7.4, 6.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.55)
    ax = fig.add_subplot(gs[0])
    cmap = matplotlib.colors.ListedColormap(["#f6f6f3", BLUE_RAMP[2], BLUE_RAMP[9]])
    ax.imshow(M, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    ax.set_xticks(range(len(layers))); ax.set_xticklabels([f"L{i}" for i in layers], fontsize=6.6)
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels([f"{s_} ({y})" for s_, y in zip(df.system, df.year)], fontsize=6.4)
    ax.set_xticks(np.arange(-.5, len(layers), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(df), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.6)
    ax.grid(which="major", visible=False)
    ax.tick_params(which="minor", length=0)
    ax.xaxis.tick_top()
    abbrev = {"scale": "S", "align": "A", "retrieve": "R", "efficiency": "E", "generate": "G", "responsibility": "Rs"}
    for r_i, r in df.iterrows():
        mech = [abbrev[m] for m in str(r.mechanisms).split(";") if m in abbrev]
        ax.text(len(layers) - 0.3, r_i, ",".join(mech), fontsize=6.0, va="center", color=INK2)
    ax.text(len(layers) - 0.3, -1.3, "mech.", fontsize=6.2, color=INK, fontweight="bold")
    ax.set_xlim(-0.5, len(layers) - 0.5)
    ax.set_title("(a) Coded systems", fontsize=8.5, pad=18)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE_RAMP[9], label="Primary layer"),
                       Patch(color=BLUE_RAMP[2], label="Layer relied on")],
              loc="upper center", bbox_to_anchor=(0.5, -0.005), ncol=2, fontsize=6.4)
    ax.text(0.5, -0.075, "S scaling, A alignment, R retrieval, E efficiency, G generative, Rs responsibility",
            transform=ax.transAxes, ha="center", fontsize=5.6, color=INK2)

    sh = dependency_shares()
    ax2 = fig.add_subplot(gs[1])
    prim = sorted(sh.primary_layer.unique())
    S = np.full((len(prim), len(layers)), np.nan)
    for _, r in sh.iterrows():
        S[prim.index(r.primary_layer), layers.index(r.relied_on_layer)] = r.share
    ramp = matplotlib.colors.LinearSegmentedColormap.from_list("r", ["#f6f6f3", BLUE_RAMP[4], BLUE_RAMP[10]])
    ax2.imshow(np.nan_to_num(S, nan=0), cmap=ramp, vmin=0, vmax=1, aspect="auto")
    for a_i, i in enumerate(prim):
        for b_i, k in enumerate(layers):
            if k == i:
                ax2.add_patch(plt.Rectangle((b_i - 0.5, a_i - 0.5), 1, 1, fc="white", ec=AXIS, lw=0.6, hatch="////"))
                continue
            r = sh[(sh.primary_layer == i) & (sh.relied_on_layer == k)].iloc[0]
            if r["count"] > 0:
                ax2.text(b_i, a_i, f"{int(r['count'])}/{int(r.n_systems)}", ha="center", va="center", fontsize=5.4,
                         color="white" if r.share > 0.6 else INK)
    n_by = sh.groupby("primary_layer").n_systems.first()
    ax2.set_yticks(range(len(prim)))
    ax2.set_yticklabels([f"L{i} (n={n_by[i]})" for i in prim], fontsize=6.4)
    ax2.set_xticks(range(len(layers))); ax2.set_xticklabels([f"L{i}" for i in layers], fontsize=6.0)
    ax2.set_xticks(np.arange(-.5, len(layers), 1), minor=True)
    ax2.set_yticks(np.arange(-.5, len(prim), 1), minor=True)
    ax2.grid(which="minor", color="white", linewidth=1.4)
    ax2.grid(which="major", visible=False)
    ax2.tick_params(which="minor", length=0)
    ax2.xaxis.tick_top()
    ax2.set_ylabel("Primary layer of system", fontsize=7)
    ax2.set_title("(b) Dependency share $s_{ik}$", fontsize=8.5, pad=18)
    ax2.text(0.5, -0.06, "cell = systems relying on layer k / systems\nwith primary layer i (column = layer k)",
             transform=ax2.transAxes, ha="center", va="top", fontsize=5.8, color=INK2)
    save(fig, "fig7_system_mapping")


if __name__ == "__main__":
    print("Generating figures ...")
    fig_framework()
    fig_milestones()
    fig_chinchilla()
    scaling_sensitivity()
    fig_model_scale()
    fig_agent_orchestration()
    fig_compounding()
    fig_iea()
    fig_mapping()
    # Print the numbers the text quotes, so they can be checked against the figure.
    fits = pd.read_csv(DATA / "chinchilla_fits.csv")
    for _, f in fits.iterrows():
        for C in (1e23, 1e25):
            n, d = optimal_frontier(f.E, f.A, f.B, f.alpha, f.beta, C)
            print(f"  {f.fit}: C={C:.0e}  N*={n:.3g}  D*={d:.3g}  D/N={d/n:.1f}")
    for r in (0.99, 0.95):
        print(f"  r={r}: r^20={r**20:.3f}, r^50={r**50:.3f}")
    print("Done.")
