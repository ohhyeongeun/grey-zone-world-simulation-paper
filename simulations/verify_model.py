"""Multi-scale hierarchical ABM simulation suite for grey-zone statecraft.

Couples regional administrations, electoral legitimacy, corporate capture
intensity, and information-warfare shock intensity with strict budget/pool
conservation and deterministic tie-breaking, mirroring the formal invariants
in `Formalization/GreyZoneInvariants.lean`.

Author: Hyeon-Geun Oh (오현근)
Affiliation: Department of Land Management, College of Humanities and Social Sciences, Cheongju University
ORCID: https://orcid.org/0009-0007-6327-2520
License: MIT
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


COLLAPSE_THRESHOLD = 0.35
DEFAULT_TICKS = 60
DEFAULT_REGIONS = 12


@dataclass(frozen=True)
class PolicyConfig:
    name: str
    info_shock_mult: float = 1.0
    capture_rate_mult: float = 1.0
    capture_ceiling: float = 1.0
    damping_bonus: float = 0.0


POLICIES: Dict[str, PolicyConfig] = {
    "baseline": PolicyConfig(name="Baseline (No Intervention)"),
    "transparency_audit": PolicyConfig(
        name="Transparency / Provenance Audit",
        info_shock_mult=0.65,
    ),
    "capture_cap": PolicyConfig(
        name="Campaign / Capture Cap",
        capture_rate_mult=0.55,
        capture_ceiling=0.45,
    ),
    "rapid_factcheck": PolicyConfig(
        name="Rapid Fact-Check Damping",
        damping_bonus=0.055,
    ),
    "combined_defense": PolicyConfig(
        name="Combined Defense Package",
        info_shock_mult=0.65,
        capture_rate_mult=0.55,
        capture_ceiling=0.45,
        damping_bonus=0.055,
    ),
}


@dataclass(frozen=True)
class SimParams:
    info_shock: float
    capture_rate: float
    damping: float
    spillover: float = 0.12
    regions: int = DEFAULT_REGIONS
    ticks: int = DEFAULT_TICKS
    seed: int = 20261219


def _clamp01(x: np.ndarray) -> np.ndarray:
    return np.clip(x, 0.0, 1.0)


def resolve_dilemma_deterministic(options: List[Tuple[int, float]]) -> Tuple[int, float]:
    """Deterministic dilemma resolver: highest score wins; ties break to lowest id."""
    if not options:
        raise ValueError("options must be non-empty")
    return max(options, key=lambda item: (item[1], -item[0]))


def run_simulation(params: SimParams, policy: PolicyConfig = POLICIES["baseline"]) -> Dict[str, np.ndarray]:
    """Run a deterministic multi-region tick-based grey-zone ABM simulation."""
    rng = np.random.default_rng(params.seed)
    r = params.regions
    t_steps = params.ticks

    legitimacy = np.clip(0.76 + rng.normal(0.0, 0.03, size=r), 0.55, 0.90)
    capture = np.clip(0.14 + rng.normal(0.0, 0.02, size=r), 0.05, 0.30)
    polarization = np.clip(0.24 + rng.normal(0.0, 0.03, size=r), 0.10, 0.40)

    treasury = np.full(r, 100.0, dtype=float)
    corp_pool = np.full(r, 20.0, dtype=float)
    initial_total_pool = treasury + corp_pool

    adj = np.zeros((r, r), dtype=float)
    for i in range(r):
        adj[i, (i - 1) % r] = 0.5
        adj[i, (i + 1) % r] = 0.5

    hist_legit = np.zeros((t_steps + 1, r), dtype=float)
    hist_cap = np.zeros((t_steps + 1, r), dtype=float)
    hist_polar = np.zeros((t_steps + 1, r), dtype=float)
    hist_pool = np.zeros((t_steps + 1, r), dtype=float)

    hist_legit[0] = legitimacy
    hist_cap[0] = capture
    hist_polar[0] = polarization
    hist_pool[0] = treasury + corp_pool

    eff_info = params.info_shock * policy.info_shock_mult
    eff_cap_rate = params.capture_rate * policy.capture_rate_mult
    eff_damping = params.damping + policy.damping_bonus

    for t in range(1, t_steps + 1):
        neighbor_polar = adj @ polarization
        neighbor_cap = adj @ capture

        requested_flow = eff_cap_rate * 12.0 * (0.5 + 0.5 * polarization)
        delta = np.minimum(treasury, requested_flow)
        treasury = treasury - delta
        corp_pool = corp_pool + delta

        coupled_pressure = (
            eff_info
            + 0.24 * capture
            + 0.14 * polarization * capture
            + params.spillover * (neighbor_polar - polarization)
            + 0.08 * params.spillover * (neighbor_cap - capture)
            - eff_damping
        )

        feedback = np.where(legitimacy < 0.50, 0.025 * (0.50 - legitimacy), 0.0)

        legitimacy = _clamp01(legitimacy - 0.35 * coupled_pressure - feedback)
        polarization = _clamp01(polarization + 0.32 * coupled_pressure + 0.5 * feedback)
        capture = np.clip(capture + eff_cap_rate * (0.18 + 0.12 * polarization) - 0.08 * eff_damping, 0.0, policy.capture_ceiling)

        hist_legit[t] = legitimacy
        hist_cap[t] = capture
        hist_polar[t] = polarization
        hist_pool[t] = treasury + corp_pool

    max_pool_err = float(np.max(np.abs(hist_pool - initial_total_pool)))
    return {
        "legitimacy": hist_legit,
        "capture": hist_cap,
        "polarization": hist_polar,
        "total_pool": hist_pool,
        "initial_total_pool": initial_total_pool,
        "max_pool_error": np.array([max_pool_err]),
    }


def parameter_sweep(
    info_grid: np.ndarray,
    capture_grid: np.ndarray,
    damping: float,
    policy: PolicyConfig,
    ticks: int = DEFAULT_TICKS,
    seed: int = 20261219,
) -> np.ndarray:
    """Return 2D matrix of mean final legitimacy over (capture_rate, info_shock)."""
    mat = np.zeros((len(capture_grid), len(info_grid)), dtype=float)
    for i, cap_rate in enumerate(capture_grid):
        for j, info_shock in enumerate(info_grid):
            out = run_simulation(
                SimParams(info_shock=float(info_shock), capture_rate=float(cap_rate), damping=damping, ticks=ticks, seed=seed),
                policy=policy,
            )
            mat[i, j] = float(np.mean(out["legitimacy"][-1]))
    return mat


def find_tipping_curve(
    info_grid: np.ndarray,
    capture_grid: np.ndarray,
    legit_matrix: np.ndarray,
    threshold: float = COLLAPSE_THRESHOLD,
) -> List[Dict[str, float]]:
    """For each capture rate, estimate the first info-shock crossing below threshold."""
    curve = []
    for i, cap_rate in enumerate(capture_grid):
        row = legit_matrix[i]
        below = np.where(row < threshold)[0]
        crit = float(info_grid[below[0]]) if len(below) > 0 else float("nan")
        curve.append({"capture_rate": float(cap_rate), "critical_info_shock": crit})
    return curve


def generate_figures_and_summary(out_dir: Path) -> Dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "figure.dpi": 150,
    })

    info_grid = np.linspace(0.01, 0.22, 22)
    capture_grid = np.linspace(0.01, 0.22, 22)
    base_damping = 0.085

    mat_base = parameter_sweep(info_grid, capture_grid, damping=base_damping, policy=POLICIES["baseline"])
    mat_comb = parameter_sweep(info_grid, capture_grid, damping=base_damping, policy=POLICIES["combined_defense"])

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), sharey=True)
    extent = [info_grid[0], info_grid[-1], capture_grid[0], capture_grid[-1]]
    for ax, mat, title in [
        (axes[0], mat_base, "Baseline (No Intervention)"),
        (axes[1], mat_comb, "Combined Defense Package"),
    ]:
        im = ax.imshow(mat, origin="lower", extent=extent, aspect="auto", vmin=0.0, vmax=1.0, cmap="RdYlBu")
        cs = ax.contour(info_grid, capture_grid, mat, levels=[COLLAPSE_THRESHOLD], colors="black", linewidths=1.8, linestyles="--")
        ax.clabel(cs, fmt=f"L={COLLAPSE_THRESHOLD:.2f}", fontsize=8)
        ax.set_title(title)
        ax.set_xlabel("Information-Warfare Shock Intensity ($s$)")
    axes[0].set_ylabel("Corporate Capture Rate ($c$)")
    fig.subplots_adjust(right=0.88, wspace=0.12)
    cbar_ax = fig.add_axes([0.90, 0.15, 0.02, 0.72])
    fig.colorbar(im, cax=cbar_ax, label="Mean Final Legitimacy ($L_T$)")
    fig.suptitle("Regime-Collapse Phase Diagram ($\\delta = 0.085$, $T = 60$ ticks)", y=1.02)
    fig.savefig(fig_dir / "fig1_tipping_phase_diagram.png", bbox_inches="tight")
    plt.close(fig)

    scenario = SimParams(info_shock=0.135, capture_rate=0.12, damping=base_damping)
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.8))
    colors = {
        "baseline": "#c0392b",
        "transparency_audit": "#e67e22",
        "capture_cap": "#8e44ad",
        "rapid_factcheck": "#2980b9",
        "combined_defense": "#16a085",
    }
    trajectory_stats = {}
    ticks_axis = np.arange(scenario.ticks + 1)
    for key, pol in POLICIES.items():
        res = run_simulation(scenario, pol)
        mean_l = np.mean(res["legitimacy"], axis=1)
        mean_p = np.mean(res["polarization"], axis=1)
        mean_c = np.mean(res["capture"], axis=1)
        axes[0].plot(ticks_axis, mean_l, label=pol.name, color=colors[key], linewidth=2.0)
        axes[1].plot(ticks_axis, mean_p, label=pol.name, color=colors[key], linewidth=2.0)
        axes[2].plot(ticks_axis, mean_c, label=pol.name, color=colors[key], linewidth=2.0)
        trajectory_stats[key] = {
            "final_legitimacy": round(float(mean_l[-1]), 4),
            "final_polarization": round(float(mean_p[-1]), 4),
            "final_capture": round(float(mean_c[-1]), 4),
            "collapsed": bool(mean_l[-1] < COLLAPSE_THRESHOLD),
        }

    axes[0].axhline(COLLAPSE_THRESHOLD, color="black", linestyle="--", linewidth=1.2, label="Collapse Threshold")
    axes[0].set_title("Electoral Legitimacy ($L_t$)")
    axes[1].set_title("Polarization ($P_t$)")
    axes[2].set_title("Corporate Capture ($C_t$)")
    for ax in axes:
        ax.set_xlabel("Simulation Tick ($t$)")
        ax.set_ylim(0.0, 1.0)
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("Normalized State Value")
    axes[0].legend(fontsize=7.5, loc="lower left")
    fig.suptitle("Counterfactual Policy Trajectories ($s=0.135$, $c=0.120$, $\\delta=0.085$)", y=1.02)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_counterfactual_trajectories.png", bbox_inches="tight")
    plt.close(fig)

    damping_levels = [0.04, 0.06, 0.085, 0.11, 0.14]
    survival_table = {}
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    for key, pol in POLICIES.items():
        surv = []
        for d in damping_levels:
            mat = parameter_sweep(info_grid, capture_grid, damping=d, policy=pol)
            frac = float(np.mean(mat >= COLLAPSE_THRESHOLD))
            surv.append(round(frac, 4))
        survival_table[key] = surv
        ax.plot(damping_levels, [100.0 * s for s in surv], marker="o", linewidth=2.0, color=colors[key], label=pol.name)

    ax.set_xlabel("Base Institutional Damping ($\\delta$)")
    ax.set_ylabel("Surviving Regime Share ($L_T \\geq 0.35$, %)")
    ax.set_title("Policy Robustness Across Institutional Damping Levels")
    ax.set_ylim(0, 105)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8.2, loc="lower right")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig3_intervention_robustness.png", bbox_inches="tight")
    plt.close(fig)

    summary = {
        "collapse_threshold": COLLAPSE_THRESHOLD,
        "base_damping": base_damping,
        "ticks": DEFAULT_TICKS,
        "regions": DEFAULT_REGIONS,
        "baseline_survival_fraction": round(float(np.mean(mat_base >= COLLAPSE_THRESHOLD)), 4),
        "combined_survival_fraction": round(float(np.mean(mat_comb >= COLLAPSE_THRESHOLD)), 4),
        "scenario_params": asdict(scenario),
        "scenario_outcomes": trajectory_stats,
        "damping_levels": damping_levels,
        "survival_by_damping": survival_table,
        "baseline_tipping_sample": [
            row for row in find_tipping_curve(info_grid, capture_grid, mat_base)
            if abs(row["capture_rate"] - 0.05) < 0.011
            or abs(row["capture_rate"] - 0.12) < 0.011
            or abs(row["capture_rate"] - 0.20) < 0.011
        ],
    }

    (out_dir / "results_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    summary = generate_figures_and_summary(Path(__file__).resolve().parent)
    print(json.dumps(summary, indent=2))
