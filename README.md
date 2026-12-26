# Grey-Zone Statecraft as a Multi-Scale Hierarchical World Simulation

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25415501.svg)](https://doi.org/10.5281/zenodo.25415501)
[![License: MIT](https://img.shields.io/badge/Code%20License-MIT-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/Paper%20License-CC--BY--4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0007--6327--2520-green.svg)](https://orcid.org/0009-0007-6327-2520)

Academic working paper, deterministic agent-based modeling (ABM) simulation suite, and pure core Lean 4 formalization exploring coupled elections, corporate capture, and information-warfare shocks.

- **Author:** Hyeon-Geun Oh (`오현근`)
- **Affiliation:** Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea
- **ORCID:** https://orcid.org/0009-0007-6327-2520
- **Version:** `0.1.0` (`2026-12-19`)

---

## 한국어 안내 (Korean Overview)

본 저장소는 저자의 프로토타입 시뮬레이션 아키텍처(`grey-zone-earth-2027`)에서 영감을 받아, **선거 정당성·기업 포획·정보전 충격**의 결합 역학을 분석하는 공개 학술 워킹페이퍼 저장소입니다. 순수 코어 Lean 4 불변식 형식화, 결정론적 Python ABM 시뮬레이션 및 반사실적 정책 실험 코드, 검증된 BibTeX 참고문헌(14편), 그리고 LaTeX 원고를 포함합니다.

## Repository Structure

```text
.
├── CITATION.cff                         # Zenodo-compatible metadata (SPDX: CC-BY-4.0)
├── LICENSE                              # Dual license (MIT code / CC-BY-4.0 paper)
├── PAPER.md                             # Bilingual Markdown overview (EN + KO abstract)
├── README.md                            # Repository guide & build instructions
├── Formalization/
│   └── GreyZoneInvariants.lean          # Pure core Lean 4 (no Mathlib, no sorry/axiom)
├── paper/
│   ├── paper.tex                        # LaTeX working paper manuscript
│   └── references.bib                   # 14 verified peer-reviewed references
├── simulations/
│   ├── verify_model.py                  # Multi-region ABM & counterfactual sweeps
│   ├── test_verify_model.py             # Pytest invariant & determinism checks
│   ├── results_summary.json             # Generated quantitative sweep outputs
│   └── figures/                         # Publication-style PNG figures
└── submission/
    └── PREPRINT_CHECKLIST.md            # arXiv / Zenodo / SocArXiv checklist
```

## Reproducing Simulations & Tests

```bash
cd simulations
python3 verify_model.py
pytest -v
```

Key verified output at baseline damping ($\delta = 0.085$, $T = 60$, $R = 12$):
- Baseline survival ($L_T \ge 0.35$): **7.02%**
- Combined Defense survival ($L_T \ge 0.35$): **69.83%**
- Severe coupled shock scenario ($s = 0.135, c = 0.120$): isolated interventions collapse to $L_T = 0.00$, while Combined Defense stabilizes at **$L_T = 0.7955$**.

## Building the LaTeX Manuscript / arXiv Packaging

```bash
cd paper
pdflatex paper.tex
bibtex paper
pdflatex paper.tex
pdflatex paper.tex
```

For **arXiv submission**, bundle `paper/paper.tex`, `paper/references.bib`, the generated `paper/paper.bbl`, and `simulations/figures/*.png` (updating `\includegraphics` paths to flat filenames if uploading into a single directory).

## Lean 4 Verification Status

`Formalization/GreyZoneInvariants.lean` uses only pure Lean 4 core (`leanprover/lean4:v4.37.1`, zero `Mathlib` dependency, zero `sorry`, zero custom `axiom`) and compiles cleanly with exit code `0`. A branch-splitting tactic issue in `clampBps_mono` was updated for Lean 4.37.1 compatibility without altering any theorem statement.

```bash
lean Formalization/GreyZoneInvariants.lean
```

## How to Cite

> Oh, H.-G. (2026). *Grey-Zone Statecraft as a Multi-Scale Hierarchical World Simulation: Coupled Elections, Corporate Capture, and Information Warfare* (Version v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.25415501

```bibtex
@software{oh2026greyzonesimulation,
  author       = {Oh, Hyeon-Geun},
  title        = {Grey-Zone Statecraft as a Multi-Scale Hierarchical World Simulation: Coupled Elections, Corporate Capture, and Information Warfare},
  year         = {2026},
  version      = {v0.1.0},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25415501},
  url          = {https://doi.org/10.5281/zenodo.25415501}
}
```

## Dual License

- **MIT License:** Code, simulation suite, tests, and Lean 4 formalization (`simulations/`, `Formalization/`).
- **CC-BY-4.0:** Paper manuscript text, documentation, and figures (`paper/`, `PAPER.md`, `README.md`, `submission/`, `simulations/figures/`).

`CITATION.cff` uses the single SPDX identifier `CC-BY-4.0` for clean Zenodo validation.

## AI-Assistance Disclosure

This working paper, simulation suite, LaTeX manuscript, and Lean 4 formalization draft were prepared with generative AI assistance for literature metadata verification, mathematical structuring, Python implementation, figure generation, and drafting. The author retains full responsibility for the conceptual design, interpretation of findings, verification of citations, and final scholarly content.

---

**중국어판 / 中文译本:** [PDF](paper/paper.zh.pdf) · [LaTeX](paper/paper.zh.tex) — 내용이 다르면 영어판을 따릅니다. 内容如有出入，以英文版为准。
