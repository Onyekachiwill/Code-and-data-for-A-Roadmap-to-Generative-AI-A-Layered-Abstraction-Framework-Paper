# Code and data for "A Roadmap to Generative AI: A Layered Abstraction Framework from Mathematical Foundations to Agentic Systems"

Williams, O. B., Oluwadare, O. E., Zhao, J., Agu, F. I., and Harris, C.

**Version 2 (December 2026): revised after peer review.** This archive regenerates every figure and
table computed in the article, contains the coding of the 26 systems with its protocol, and records
the coverage check of the literature search. Version 1 accompanied the submitted manuscript.

## Contents

- `data/` – CSV source data. Each row gives the value(s), the BibTeX key of the primary source, and the
  table or section it came from.
  - `system_mapping.csv` – coding of 26 systems with one-line justification per row (Figure 6a)
  - `system_mapping_v1_submitted.csv` – the coding as submitted, before the explicit protocol
  - `dependency_shares.csv` – dependency share s_ik computed from the coding (Figure 6b, Eq. 2)
  - `chinchilla_fits.csv` – published fitted constants of the Chinchilla loss L(N,D) (Figure 2)
  - `besiroglu_uncertainty.csv` – bootstrap standard errors and 80% interval reported by Besiroglu et al. (Figure 2b, Table 3)
  - `scaling_sensitivity.csv` – compute-optimal tokens per parameter under each fit and perturbation (Table 3)
  - `model_scale.csv` – disclosed parameter and training-token counts (Figures 2b and 4)
  - `milestones.csv` – dates of representative primary works per layer (Figure 3)
  - `iea_datacentre.csv` – IEA (2025) data-centre electricity estimates (Figure 7)
- `coding/` – coding protocol (`CODING_PROTOCOL.md`) and blank coding sheet for independent recoding
- `scripts/`
  - `make_figures.py` – regenerates all figures (PDF + PNG) and the computed CSV files
  - `coding_agreement.py` – Cohen's kappa between two codings, per layer and pooled, with bootstrap intervals
  - `corpus_summary.py` – composition of the cited corpus (Table 2)
  - `run_literature_search.py` – structured search of OpenAlex and arXiv and coverage check of the cited works
  - `verify_references.py` – resolves every DOI/arXiv ID in `references.bib` via Crossref/arXiv
- `search_output/` – log and results of the literature search coverage check
- `figures/` – the figures as published
- `references.bib` – the article's bibliography

## Figure files and figure numbers in the article

| File | Figure in article |
|---|---|
| `fig1_laf_framework` | Figure 1 |
| `fig3_chinchilla_scaling` | Figure 2 |
| `fig2_milestones` | Figure 3 |
| `fig4_model_scale` | Figure 4 |
| `fig5_agent_orchestration` | Figure 5 |
| `fig7_system_mapping` | Figure 6 |
| `fig6_iea_datacentre` | Figure 7 |
| `fig8_compounding_error` | Figure 8 |

## Reproduce

```
pip install numpy pandas matplotlib
python scripts/make_figures.py                                   # figures + computed CSV files
python scripts/coding_agreement.py data/system_mapping.csv my_coding.csv   # agreement with your own coding
python scripts/run_literature_search.py --email you@example.org --api-key YOUR_KEY --aux main.aux   # search and coverage check (free OpenAlex key)
python scripts/verify_references.py references.bib > reference_check.tsv
```

Tested with Python 3.11 to 3.13, numpy 2.x, pandas 2.x, matplotlib 3.x.
`run_literature_search.py` needs only the Python standard library and internet access; `main.aux`
comes from compiling the article and lists the cited keys.

Figures 1 and 5 are conceptual diagrams, and Figure 8 is an analytic illustration; none of the three
uses empirical data. The solid arrows of Figure 1 follow the dependency shares in Figure 6b.

## Changes from version 1

- Recoded the 26 systems with an explicit protocol (45 of 260 relies-on cells changed; no primary layer changed).
- Added the coding protocol, blank coding sheet and agreement script.
- Added dependency shares, scaling sensitivity analysis and Besiroglu et al. uncertainty data.
- Redrew Figure 1 (trunk with branches), Figure 2 (sensitivity) and Figure 6 (dependency panel).
- Added the literature search script and its output; added the corpus summary script.
- Updated the bibliography (13 references added, 8 preprints replaced by published versions).
- Removed internal notes from two bibliography entries and gave the Zenodo record its revised title (second review round).

## Licences

- Code (`scripts/`): MIT
- Data, coding materials and figures: CC BY 4.0. Values are taken from the cited primary sources; please cite those sources as well.
