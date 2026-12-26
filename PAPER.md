# Grey-Zone Statecraft as a Multi-Scale Hierarchical World Simulation: Coupled Elections, Corporate Capture, and Information Warfare

- **Author:** Hyeon-Geun Oh (`오현근`)
- **Affiliation:** Department of Land Management, College of Humanities and Social Sciences, Cheongju University, Cheongju, Republic of Korea
- **ORCID:** https://orcid.org/0009-0007-6327-2520
- **Version:** `0.1.0` (Working Paper, `2026-12-19`)
- **Licenses:** MIT (code, simulations, Lean 4 formalization) | CC-BY-4.0 (paper text, documentation, figures)

## Abstract (English)

Contemporary grey-zone statecraft operates below the threshold of overt armed conflict by simultaneously exploiting electoral vulnerabilities, corporate regulatory capture, and digitally amplified disinformation cascades. We present a multi-scale hierarchical world simulation framework that couples regional administrative units, electoral legitimacy, corporate capture intensity, and information-warfare shock dynamics, extending the author's prototype simulation architecture (`grey-zone-earth-2027`).

We combine (1) a pure core **Lean 4** formalization (`Formalization/GreyZoneInvariants.lean`) of discrete tick-based state-transition invariants—normalized bounds, strict budget/power-share conservation, monotonic fragility under coupled shocks, absorbing tipping-point stability, and deterministic tie-breaking—with (2) a deterministic 12-region Python agent-based simulation suite (`simulations/verify_model.py`). At baseline institutional damping ($\delta = 0.085$, $T = 60$ ticks), only **7.02%** of the tested shock space survives above the collapse threshold ($L_T \ge 0.35$). Under a severe coupled grey-zone scenario ($s = 0.135$, $c = 0.120$, $\delta = 0.085$), every isolated policy intervention collapses ($L_T = 0.00$), whereas combining provenance auditing, capture caps, and rapid fact-check damping stabilizes legitimacy at **$L_T = 0.7955$** and expands parameter-space survival to **69.83%**.

## 국문 초록 (Korean Abstract)

현대 회색지대 국가전략(grey-zone statecraft)은 전면적인 무력 충돌 임계치 아래에서 선거 취약성, 기업 규제 포획(corporate capture), 디지털 기반 허위정보 확산을 동시에 결합하여 작동한다. 본 워킹페이퍼는 저자의 프로토타입 시뮬레이션 아키텍처(`grey-zone-earth-2027`)를 확장하여 지역 행정 단위, 선거 정당성, 기업 포획 강도, 정보전 충격 역학을 결합한 다중 스케일 계층형 세계 시뮬레이션 프레임워크를 제안한다.

첫째, 외부 `Mathlib` 의존성 및 `sorry`/`axiom` 없이 순수 코어 **Lean 4**로 틱(tick) 기반 상태 전이 불변식(상태 범위 유계성, 공공 재정-기업 풀 총량 보존, 결합 충격에 대한 단조성, 취약 국면 흡수 조건, 딜레마 해결기의 결정론적 동점 처리)을 형식화하였다(`Formalization/GreyZoneInvariants.lean`). 둘째, 결정론적 12개 지역 Python 행위자 기반 시뮬레이션(ABM)을 통해 정보전 충격 × 기업 포획 매개변수 스윕과 반사실적 정책 개입 실험을 수행하였다. 기준 제도 감쇠($\delta = 0.085$, $T = 60$)에서 붕괴 임계치($L_T \ge 0.35$)를 유지하는 영역은 **7.02%**에 불과하다. 특히 고강도 결합 충격 시나리오($s = 0.135, c = 0.120$)에서 단일 정책(출처 감사, 포획 상한, 신속 팩트체크)은 모두 붕괴($L_T = 0.00$)를 막지 못했으나, 세 정책을 결합한 방어 패키지는 정당성을 **$L_T = 0.7955$**로 안정화하고 전체 생존 영역을 **69.83%**로 확대하였다.

## Key Simulation Findings

| Policy Regime | $L_T$ ($s=0.135, c=0.120$) | $P_T$ | $C_T$ | Survival ($\delta=0.085$) | Survival ($\delta=0.14$) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline (No Intervention) | 0.0000 | 1.0000 | 1.0000 | 7.02% | 23.76% |
| Transparency / Provenance Audit | 0.0000 | 1.0000 | 1.0000 | 10.74% | 36.98% |
| Campaign / Capture Cap | 0.0000 | 1.0000 | 0.4500 | 13.22% | 45.45% |
| Rapid Fact-Check Damping | 0.0000 | 1.0000 | 1.0000 | 23.76% | 49.38% |
| **Combined Defense Package** | **0.7955** | **0.2172** | **0.2553** | **69.83%** | **97.11%** |

## Figures

- `simulations/figures/fig1_tipping_phase_diagram.png` — Regime-collapse phase diagram (Baseline vs. Combined Defense)
- `simulations/figures/fig2_counterfactual_trajectories.png` — Counterfactual trajectories under severe coupled shock
- `simulations/figures/fig3_intervention_robustness.png` — Surviving regime share across institutional damping levels

## Conclusion

At baseline damping, only 7.02% of the tested shock space stayed above the collapse threshold. Under the severe scenario no single intervention prevented collapse, while the three together kept legitimacy at 0.7955 and widened the surviving share to 69.83%. The model thus produces a case in which measures that fail alone succeed jointly. Because the parameters are not calibrated, this is a hypothesis about interaction and not evidence about any country. Testing it needs regional panel data on elections, corporate influence and disinformation exposure.

## AI-Assistance Disclosure

This working paper, simulation suite, LaTeX manuscript, and Lean 4 formalization draft were prepared with generative AI assistance for literature metadata verification, mathematical structuring, Python implementation, figure generation, and drafting. The author retains full responsibility for the conceptual design, interpretation of findings, verification of citations, and final scholarly content.

In the revision of 26 December 2026, Claude (Anthropic) was used to check the bibliographic records against Crossref, to compile the Lean file (Lean 4.37.1, exit code 0), and to draft the added source notes and conclusion.
