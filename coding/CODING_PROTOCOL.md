# LAF system-coding protocol (Section 7.2)

Use this protocol to recode the systems in `data/system_mapping.csv`, or to code new ones.
Code from each system's **primary publication** (the `source_key` column), not from later
papers or general knowledge. Work independently: do not look at the authors' coding until
you have finished.

## 1. For each system, answer the membership tests (Table 4 of the paper)

Does the system...

| Layer | Membership test |
|---|---|
| L1 | (not coded: every system contains it) |
| L2 | ...contain explicit rules, logic, search, planning operators, or a symbolic engine? |
| L3 | ...contain a learner fitted to supplied features (no learned representation)? |
| L4 | ...contain a multilayer network whose representation is learned end to end? |
| L5 | ...contain learned, content-based weighting over context (attention)? |
| L6 | ...use a backbone that models context in parallel at scale (Transformer, state-space model)? |
| L7 | ...contain a model pretrained on broad data and reused or adapted for many tasks? |
| L8 | ...generate open-ended outputs from a pretrained model through prompting or conditioning? |
| L9 | ...add preference alignment, reasoning post-training, retrieval, persistent memory, or tool calls to an L7/L8 model? |
| L10 | ...integrate two or more modalities, or sensor input, in one model? |
| L11 | ...run an iterative plan-act-observe loop toward a goal? |

Rules:
- Code a layer by the **presence of a component or training stage**, not by conceptual ancestry.
  (A Transformer "descends" from statistical learning but contains no L3 component.)
- `primary_layer`: the one layer whose test describes the publication's **main contribution**.
- `uses_layers`: every *other* layer whose test is answered yes, separated by `;` (e.g. `4;5;6`).
- Retrieval or tools attached to a model that is *not* L7/L8 (e.g. database search in AlphaFold 2)
  are coded as the mechanism `retrieve`, not as L9.

## 2. Code the central cross-cutting mechanisms (Table 6 of the paper)

Only those the publication presents as central to its contribution, separated by `;`:
`scale`, `align`, `retrieve`, `efficiency`, `generate`, `responsibility`.
Boundary tests: scaling varies the budget, efficiency holds it fixed; retrieval *reads*
external information, tool use acts or computes (tools are an L9/L11 component, not a mechanism);
alignment changes the policy, retrieval changes only its inputs.

## 3. Justify

In `coding_evidence`, name the component that satisfies each test (one line).

## 4. Compute agreement

    python scripts/coding_agreement.py data/system_mapping.csv coding/your_coding.csv

The script reports Cohen's kappa for the primary layer, for each layer L2-L11 and pooled,
and for each mechanism and pooled, with 95% bootstrap intervals over systems.
Start from `coding/coding_sheet_blank.csv`.
