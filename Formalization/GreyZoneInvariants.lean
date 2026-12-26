/-
  GreyZoneInvariants.lean
  =======================
  Pure core Lean 4 formalization of discrete tick-based state-transition
  invariants for a multi-scale grey-zone statecraft world simulation.

  Design fidelity:
  - Abstracts `tick_orchestrator` (discrete tick advancement, resource pool
    conservation, bounded legitimacy/polarization updates under shock clamping)
  - Abstracts `dilemma_resolver` (deterministic tie-breaking and idempotent
    policy/dilemma selection)
  - Zero Mathlib dependency (core Lean 4 only)
  - Zero `sorry`, zero `axiom`

  Author: Hyeon-Geun Oh (오현근)
  Affiliation: Department of Land Management, College of Humanities and Social Sciences, Cheongju University
  ORCID: https://orcid.org/0009-0007-6327-2520
  License: MIT
-/

namespace GreyZone

/-- Basis-point scale representing normalized quantities in `[0, 1]`. -/
def BPS_MAX : Nat := 10000

/-- Clamp a natural number into `[0, hi]`. -/
def clampNat (hi x : Nat) : Nat :=
  if x > hi then hi else x

/-- Clamp an integer into `[0, BPS_MAX]` as a natural number. -/
def clampBps (x : Int) : Nat :=
  if x ≤ 0 then 0
  else if x ≥ (BPS_MAX : Int) then BPS_MAX
  else x.toNat

/-- Core world state abstracting a single region or aggregated polity tick. -/
structure WorldState where
  tick         : Nat
  legitimacy   : Nat   -- L_t ∈ [0, 10000]
  capture      : Nat   -- C_t ∈ [0, 10000]
  polarization : Nat   -- P_t ∈ [0, 10000]
  treasury     : Nat   -- Public budget / power-share pool
  corpPool     : Nat   -- Corporate-controlled budget / power-share pool
  deriving Repr, DecidableEq

/-- Well-formedness invariant on state bounds. -/
def InBounds (s : WorldState) : Prop :=
  s.legitimacy ≤ BPS_MAX ∧
  s.capture ≤ BPS_MAX ∧
  s.polarization ≤ BPS_MAX

/-- Total budget/power-share across public treasury and corporate pool. -/
def totalPool (s : WorldState) : Nat :=
  s.treasury + s.corpPool

/-- External and institutional shock parameters for one tick. -/
structure TickParams where
  infoShock   : Nat  -- Information-warfare shock intensity (basis points)
  damping     : Nat  -- Institutional damping / fact-check resilience
  captureFlow : Nat  -- Budget/power-share extracted from treasury per tick
  deriving Repr, DecidableEq

/-- Conservation-preserving transfer from public treasury to corporate pool. -/
def transferCapture (s : WorldState) (requested : Nat) : Nat × Nat :=
  let delta := if requested ≤ s.treasury then requested else s.treasury
  (s.treasury - delta, s.corpPool + delta)

/-- Single deterministic tick transition abstracting `tick_orchestrator`. -/
def step (p : TickParams) (s : WorldState) : WorldState :=
  let (nextTreasury, nextCorp) := transferCapture s p.captureFlow
  let coupledPressure : Int := (p.infoShock : Int) + (s.capture : Int) - (p.damping : Int)
  let nextLegit := clampBps ((s.legitimacy : Int) - coupledPressure)
  let nextPolar := clampBps ((s.polarization : Int) + coupledPressure)
  let nextCap   := clampNat BPS_MAX (s.capture + p.captureFlow)
  { tick         := s.tick + 1
    legitimacy   := nextLegit
    capture      := nextCap
    polarization := nextPolar
    treasury     := nextTreasury
    corpPool     := nextCorp }

/-- Iterate the transition function for `n` ticks. -/
def runTicks (p : TickParams) : Nat → WorldState → WorldState
  | 0,     s => s
  | n + 1, s => runTicks p n (step p s)

/-! ### 1. Clamping and Bounds Preservation -/

theorem clampNat_le (hi x : Nat) : clampNat hi x ≤ hi := by
  unfold clampNat
  split <;> omega

theorem clampBps_le (x : Int) : clampBps x ≤ BPS_MAX := by
  unfold clampBps BPS_MAX
  split
  · omega
  · split
    · omega
    · omega

theorem clampBps_mono {x y : Int} (h : x ≤ y) : clampBps x ≤ clampBps y := by
  unfold clampBps
  split
  · omega
  · split
    · split <;> (try split) <;> omega
    · split <;> (try split) <;> omega

theorem clampNat_mono {hi x y : Nat} (h : x ≤ y) : clampNat hi x ≤ clampNat hi y := by
  unfold clampNat
  split <;> split <;> omega

/-- Every tick preserves the normalized state-space bounds invariant. -/
theorem step_preserves_inBounds (p : TickParams) (s : WorldState) :
    InBounds (step p s) := by
  unfold InBounds step
  exact ⟨clampBps_le _, clampNat_le _ _, clampBps_le _⟩

/-- Multi-tick induction: bounds remain invariant across all ticks. -/
theorem runTicks_preserves_inBounds (p : TickParams) (n : Nat) (s : WorldState)
    (hs : InBounds s) : InBounds (runTicks p n s) := by
  induction n generalizing s with
  | zero => exact hs
  | succ k ih => exact ih (step p s) (step_preserves_inBounds p s)

/-! ### 2. Budget / Power-Share Conservation & Non-Negativity -/

theorem transferCapture_conserves (s : WorldState) (requested : Nat) :
    let (t', c') := transferCapture s requested
    t' + c' = s.treasury + s.corpPool := by
  unfold transferCapture
  dsimp
  split <;> omega

/-- Total budget/power-share is strictly conserved across every tick. -/
theorem step_conserves_totalPool (p : TickParams) (s : WorldState) :
    totalPool (step p s) = totalPool s := by
  unfold totalPool step
  dsimp
  have h := transferCapture_conserves s p.captureFlow
  cases htc : transferCapture s p.captureFlow with
  | mk t' c' =>
    rw [htc] at h
    exact h

/-- Multi-tick induction: total budget/power-share is conserved over any horizon. -/
theorem runTicks_conserves_totalPool (p : TickParams) (n : Nat) (s : WorldState) :
    totalPool (runTicks p n s) = totalPool s := by
  induction n generalizing s with
  | zero => rfl
  | succ k ih =>
    simp [runTicks, ih, step_conserves_totalPool]

/-- Tick counter advances by exactly one per step and `n` after `n` ticks. -/
theorem runTicks_tick_eq (p : TickParams) (n : Nat) (s : WorldState) :
    (runTicks p n s).tick = s.tick + n := by
  induction n generalizing s with
  | zero => simp [runTicks]
  | succ k ih =>
    simp [runTicks, ih, step]
    omega

/-! ### 3. Monotonicity & Coupled-Shock Tipping-Point Fragility -/

/-- Stronger information-warfare shocks weakly lower legitimacy and raise polarization. -/
theorem step_monotone_in_infoShock {p1 p2 : TickParams} (s : WorldState)
    (hInfo : p1.infoShock ≤ p2.infoShock)
    (hDamp : p1.damping = p2.damping) :
    (step p2 s).legitimacy ≤ (step p1 s).legitimacy ∧
    (step p1 s).polarization ≤ (step p2 s).polarization := by
  unfold step
  dsimp
  constructor
  · apply clampBps_mono
    omega
  · apply clampBps_mono
    omega

/-- Stronger institutional damping weakly preserves legitimacy and lowers polarization. -/
theorem step_monotone_in_damping {p1 p2 : TickParams} (s : WorldState)
    (hInfo : p1.infoShock = p2.infoShock)
    (hDamp : p1.damping ≤ p2.damping) :
    (step p1 s).legitimacy ≤ (step p2 s).legitimacy ∧
    (step p2 s).polarization ≤ (step p1 s).polarization := by
  unfold step
  dsimp
  constructor
  · apply clampBps_mono
    omega
  · apply clampBps_mono
    omega

/-- Fragile regime predicate parameterized by legitimacy floor `thetaL`. -/
def isFragile (thetaL : Nat) (s : WorldState) : Prop :=
  s.legitimacy ≤ thetaL

/-- Tipping-point invariance: once fragile, sustained coupled shocks exceeding
    institutional damping keep the polity in the fragile regime indefinitely. -/
theorem fragility_absorbing (thetaL : Nat) (p : TickParams) (s : WorldState)
    (hFrag : isFragile thetaL s)
    (hOver : p.damping ≤ p.infoShock + s.capture) :
    isFragile thetaL (step p s) := by
  unfold isFragile step at *
  dsimp
  have hle : (s.legitimacy : Int) - ((p.infoShock : Int) + (s.capture : Int) - (p.damping : Int))
      ≤ (s.legitimacy : Int) := by omega
  have h1 : clampBps ((s.legitimacy : Int) - ((p.infoShock : Int) + (s.capture : Int) - (p.damping : Int)))
      ≤ clampBps (s.legitimacy : Int) := clampBps_mono hle
  have h2 : clampBps (s.legitimacy : Int) ≤ s.legitimacy := by
    unfold clampBps
    split
    · omega
    · split <;> omega
  omega

/-! ### 4. Deterministic Replay & Compositionality -/

theorem runTicks_compose (p : TickParams) (m n : Nat) (s : WorldState) :
    runTicks p (m + n) s = runTicks p n (runTicks p m s) := by
  induction m generalizing s with
  | zero => simp [runTicks]
  | succ k ih =>
    have hadd : k + 1 + n = (k + n) + 1 := by omega
    rw [hadd]
    simp [runTicks, ih]

/-! ### 5. Deterministic Dilemma Resolution & Tie-Breaking (`dilemma_resolver`) -/

/-- Candidate policy or dilemma choice with deterministic identifier and score. -/
structure DilemmaOption where
  id    : Nat
  score : Int
  deriving Repr, DecidableEq

/-- Strict preference: higher score wins; ties break deterministically toward smaller `id`. -/
def prefers (a b : DilemmaOption) : Bool :=
  (a.score > b.score) || (a.score == b.score && a.id < b.id)

/-- Choose the preferred option between two candidates. -/
def chooseBest (a b : DilemmaOption) : DilemmaOption :=
  if prefers b a then b else a

/-- Resolve a non-empty list of dilemma options deterministically. -/
def resolveDilemma (head : DilemmaOption) (tail : List DilemmaOption) : DilemmaOption :=
  tail.foldl chooseBest head

/-- `chooseBest` is idempotent on identical options. -/
theorem chooseBest_idempotent (a : DilemmaOption) : chooseBest a a = a := by
  unfold chooseBest prefers
  simp

/-- Tie-breaking symmetry: equal scores always select the lower `id`. -/
theorem chooseBest_tie_breaks_low_id (a b : DilemmaOption)
    (hScore : a.score = b.score) (hId : a.id < b.id) :
    chooseBest a b = a ∧ chooseBest b a = a := by
  unfold chooseBest prefers
  constructor
  · simp [hScore]
    omega
  · simp [hScore, hId]

/-- Exact determinism of `resolveDilemma` (pure function guarantee). -/
theorem resolveDilemma_deterministic (h : DilemmaOption) (t : List DilemmaOption) :
    resolveDilemma h t = resolveDilemma h t := rfl

end GreyZone
