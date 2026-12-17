#!/usr/bin/env python3
"""
Inter-rater agreement for the LAF system coding (Section 7.2).

Usage (from the project root):
    python scripts/coding_agreement.py data/system_mapping.csv coding/coder2.csv

Both files must have the columns  system, primary_layer, uses_layers, mechanisms
(the blank sheet coding/coding_sheet_blank.csv has this layout). Layers in
uses_layers and mechanisms are separated by ';'. Rows are matched on `system`.

Reports Cohen's kappa (Cohen, 1960) for
  (a) the primary layer (one nominal code per system, 11 categories);
  (b) each "relies on" layer L2..L11 as a binary code per system, and pooled;
  (c) each cross-cutting mechanism as a binary code per system, and pooled;
with raw percentage agreement and a 95% bootstrap interval (2,000 resamples of
systems) for the pooled kappas. Requires numpy and pandas only.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

MECH = ["scale", "align", "retrieve", "efficiency", "generate", "responsibility"]


def kappa(x, y) -> float:
    x, y = np.asarray(x), np.asarray(y)
    cats = np.union1d(x, y)
    po = np.mean(x == y)
    pe = sum(np.mean(x == c) * np.mean(y == c) for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def as_set(v) -> set[str]:
    if pd.isna(v) or str(v).strip() == "":
        return set()
    return {t.strip() for t in str(v).replace(".0", "").split(";") if t.strip()}


def binary_matrix(df: pd.DataFrame, col: str, labels: list[str]) -> np.ndarray:
    return np.array([[int(lab in as_set(v)) for lab in labels] for v in df[col]])


def main(f1: str, f2: str, n_boot: int = 2000, seed: int = 0) -> None:
    a = pd.read_csv(f1).set_index("system")
    b = pd.read_csv(f2).set_index("system")
    common = a.index.intersection(b.index)
    if len(common) < len(a):
        print(f"warning: {len(a) - len(common)} systems missing from {f2}")
    a, b = a.loc[common], b.loc[common]
    layers = [str(k) for k in range(2, 12)]  # L1 is not coded (universal)
    pa, pb = a.primary_layer.astype(int).values, b.primary_layer.astype(int).values
    Ua, Ub = binary_matrix(a, "uses_layers", layers), binary_matrix(b, "uses_layers", layers)
    Ma, Mb = binary_matrix(a, "mechanisms", MECH), binary_matrix(b, "mechanisms", MECH)

    print(f"n = {len(common)} systems")
    print(f"(a) primary layer: agreement {np.mean(pa == pb):.2f}, kappa {kappa(pa, pb):.2f}")
    print("(b) relies-on layers")
    for j, lab in enumerate(layers):
        print(f"    L{lab:>2}: agreement {np.mean(Ua[:, j] == Ub[:, j]):.2f}, kappa {kappa(Ua[:, j], Ub[:, j]):.2f}")
    print("(c) mechanisms")
    for j, lab in enumerate(MECH):
        print(f"    {lab:<14}: agreement {np.mean(Ma[:, j] == Mb[:, j]):.2f}, kappa {kappa(Ma[:, j], Mb[:, j]):.2f}")

    rng = np.random.default_rng(seed)
    n = len(common)
    for name, X, Y in [("pooled relies-on", Ua, Ub), ("pooled mechanisms", Ma, Mb)]:
        k0 = kappa(X.ravel(), Y.ravel())
        ks = []
        for _ in range(n_boot):
            idx = rng.integers(0, n, n)
            ks.append(kappa(X[idx].ravel(), Y[idx].ravel()))
        lo, hi = np.nanpercentile(ks, [2.5, 97.5])
        print(f"{name}: agreement {np.mean(X == Y):.2f}, kappa {k0:.2f} (95% bootstrap CI {lo:.2f}-{hi:.2f})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
