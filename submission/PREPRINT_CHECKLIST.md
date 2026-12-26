# Preprint Submission Checklist (v0.1.0)

Target platforms: **arXiv** / **SocArXiv** / **Zenodo**

- [x] Canonical author metadata consistent across `paper/paper.tex`, `PAPER.md`, `README.md`, and `CITATION.cff`
  - Author: `Hyeon-Geun Oh` (`오현근`)
  - Affiliation: `Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea`
  - ORCID: `https://orcid.org/0009-0007-6327-2520`
- [x] `CITATION.cff` uses single SPDX string `license: CC-BY-4.0`, `version: "0.1.0"`, `date-released: "2026-12-19"`
- [x] Dual license documented in `LICENSE` and `README.md` (`MIT` for code/Lean 4, `CC-BY-4.0` for paper/figures)
- [x] Explicit AI-assistance disclosure included in `paper/paper.tex`, `PAPER.md`, `README.md`, and this checklist
- [x] Verified bibliography (`paper/references.bib`): 14 peer-reviewed entries with exact authors, years, venues, and DOIs/ISBNs; 0 fabricated citations
- [x] Deterministic Python ABM & counterfactual experiments executed (`simulations/verify_model.py`)
- [x] Pytest verification suite passing (`pytest -v`: 5/5 passed)
- [x] LaTeX manuscript compiled cleanly (`pdflatex` + `bibtex` + `pdflatex` ×2, 0 errors, 0 undefined citations)
- [x] `lean Formalization/GreyZoneInvariants.lean`: compiled with Lean 4.37.1 on 26 December 2026 (exit code 0, no `sorry`, no added axiom)
- [ ] Final author review of manuscript prose, figures, and parameter sensitivity assumptions
- [ ] Tag `v0.1.0` GitHub release and mint Zenodo DOI *(intentionally deferred per author instruction)*
- [ ] Upload arXiv/SocArXiv bundle (`paper.tex`, `paper.bbl`, `references.bib`, and flattened `fig*.png`)

## AI-Assistance Disclosure

Generative AI tools assisted with literature metadata verification, mathematical formalization drafting, Python ABM implementation, figure generation, and LaTeX manuscript preparation. The author is solely responsible for final review, validation, and scholarly accuracy.
