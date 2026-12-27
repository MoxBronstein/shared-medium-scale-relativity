import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Tactic

/-!
# Paper 3 Theorem 2 (`thm:zeno_firewall`) — Concrete 0-Sorry Core

Bond-Severing Identity, Anti-Zeno Catastrophe, and Pre-Existing Correlation Rebound.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 3, Theorem 2 (lines 234–253, Eqs. 9–11).

Scope (strictly concrete, 0 `sorry`, 0 abstract interfaces, 0 custom axioms):
1. Part 1 (Eq. 10): Exact bond-severing energy identity for any complete family
   of orthogonal Hermitian projectors `{P_k}`:
   `Tr(H * (pinch P ρ - ρ)) = -Tr(Hcut * ρ)`.
2. GKSL Lindblad dissipator properties (Eq. 9):
   - exact trace preservation `Tr(D[L](ρ)) = 0` for arbitrary `L, ρ`;
   - simplification `D[L](ρ) = L * ρ * L - ρ` for Hermitian involutions (`Lᴴ = L`, `L² = 1`);
   - exact two-site dephasing rate `-4 * γ` when both midpoint spins flip.
3. Part 2 (Anti-Zeno transition rate):
   - `gammaEff J ΔE 0 = 0`;
   - global AM–GM peak `gammaEff J ΔE γ ≤ gammaEff J ΔE ΔE = J² / (2 * ΔE)` for `ΔE > 0, γ ≥ 0`;
   - exact Zeno limit `Tendsto (gammaEff J ΔE) atTop (nhds 0)`.
-/

namespace MathFormalizer.Paper3.Theorem2

open Matrix Filter Topology

/-! ### Part 1: Pinching Channel & Exact Bond-Severing Identity (Eq. 10) -/

/-- Instantaneous projective dephasing (pinching) channel `𝒫_C(ρ) = ∑_k P_k ρ P_k`. -/
def pinch {m n : ℕ} (P : Fin m → Matrix (Fin n) (Fin n) ℂ)
    (ρ : Matrix (Fin n) (Fin n) ℂ) : Matrix (Fin n) (Fin n) ℂ :=
  ∑ k : Fin m, P k * ρ * P k

/-- Self-adjointness of `pinch` with respect to the Hilbert–Schmidt trace pairing:
`Tr(H * pinch P ρ) = Tr(pinch P H * ρ)`. -/
theorem trace_mul_pinch {m n : ℕ}
    (P : Fin m → Matrix (Fin n) (Fin n) ℂ)
    (H ρ : Matrix (Fin n) (Fin n) ℂ) :
    (H * pinch P ρ).trace = (pinch P H * ρ).trace := by
  unfold pinch
  rw [Matrix.mul_sum, Matrix.sum_mul, Matrix.trace_sum, Matrix.trace_sum]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  calc
    (H * (P k * ρ * P k)).trace = (P k * (H * (P k * ρ))).trace := by
      rw [← Matrix.mul_assoc, Matrix.trace_mul_comm]
    _ = ((P k * H * P k) * ρ).trace := by
      simp only [Matrix.mul_assoc]

/-- Action of `pinch` on a split Hamiltonian `H = Hdiag + Hcut`, where each `P_k`
commutes with `Hdiag` and satisfies `P_k * Hcut * P_k = 0`. -/
theorem pinch_hamiltonian_eq {m n : ℕ}
    (P : Fin m → Matrix (Fin n) (Fin n) ℂ)
    (h_idem : ∀ k : Fin m, P k * P k = P k)
    (h_sum : ∑ k : Fin m, P k = 1)
    (Hdiag Hcut : Matrix (Fin n) (Fin n) ℂ)
    (h_comm : ∀ k : Fin m, P k * Hdiag = Hdiag * P k)
    (h_off : ∀ k : Fin m, P k * Hcut * P k = 0) :
    pinch P (Hdiag + Hcut) = Hdiag := by
  unfold pinch
  have hterm : ∀ k : Fin m, P k * (Hdiag + Hcut) * P k = Hdiag * P k := by
    intro k
    calc
      P k * (Hdiag + Hcut) * P k
        = P k * Hdiag * P k + P k * Hcut * P k := by
            rw [Matrix.mul_add, Matrix.add_mul]
      _ = Hdiag * (P k * P k) + 0 := by
            rw [h_comm k, Matrix.mul_assoc, h_off k]
      _ = Hdiag * P k := by rw [h_idem k, add_zero]
  simp_rw [hterm]
  rw [← Matrix.mul_sum, h_sum, Matrix.mul_one]

/-- Paper 3 Theorem 2, Part 1 (Eq. 10): Exact bond-severing energy identity
`Tr(H * (𝒫_C(ρ) - ρ)) = -Tr(Hcut * ρ)` for ANY matrix `ρ`. -/
theorem bond_severing_identity {m n : ℕ}
    (P : Fin m → Matrix (Fin n) (Fin n) ℂ)
    (h_idem : ∀ k : Fin m, P k * P k = P k)
    (h_sum : ∑ k : Fin m, P k = 1)
    (H Hdiag Hcut ρ : Matrix (Fin n) (Fin n) ℂ)
    (h_split : H = Hdiag + Hcut)
    (h_comm : ∀ k : Fin m, P k * Hdiag = Hdiag * P k)
    (h_off : ∀ k : Fin m, P k * Hcut * P k = 0) :
    (H * (pinch P ρ - ρ)).trace = -(Hcut * ρ).trace := by
  rw [Matrix.mul_sub, Matrix.trace_sub, trace_mul_pinch]
  rw [h_split, pinch_hamiltonian_eq P h_idem h_sum Hdiag Hcut h_comm h_off]
  rw [Matrix.add_mul, Matrix.trace_add]
  ring

/-! ### GKSL Lindblad Dissipator (Eq. 9) & `4γ_m` Coherence Damping Rate -/

/-- GKSL Lindblad dissipator `𝒟[L](ρ) = L ρ Lᴴ - (1/2) (Lᴴ L ρ + ρ Lᴴ L)`. -/
noncomputable def lindbladD {n : ℕ} (L ρ : Matrix (Fin n) (Fin n) ℂ) :
    Matrix (Fin n) (Fin n) ℂ :=
  L * ρ * Lᴴ - ((1 : ℂ) / 2) • (Lᴴ * L * ρ + ρ * (Lᴴ * L))

/-- Exact trace preservation of the GKSL Lindblad dissipator: `Tr(𝒟[L](ρ)) = 0`. -/
theorem trace_lindbladD_eq_zero {n : ℕ} (L ρ : Matrix (Fin n) (Fin n) ℂ) :
    (lindbladD L ρ).trace = 0 := by
  unfold lindbladD
  rw [Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_add]
  have h1 : (L * ρ * Lᴴ).trace = (Lᴴ * L * ρ).trace := by
    rw [Matrix.trace_mul_comm (L * ρ) Lᴴ, Matrix.mul_assoc]
  have h2 : (ρ * (Lᴴ * L)).trace = (Lᴴ * L * ρ).trace :=
    Matrix.trace_mul_comm ρ (Lᴴ * L)
  rw [h1, h2]
  simp [smul_eq_mul]
  ring

/-- Simplification for a Hermitian involution `L` (`Lᴴ = L`, `L * L = 1`, e.g., `σ₃ᶻ`, `σ₄ᶻ`). -/
theorem lindbladD_of_hermitian_involution {n : ℕ} (L ρ : Matrix (Fin n) (Fin n) ℂ)
    (hH : Lᴴ = L) (hsq : L * L = 1) :
    lindbladD L ρ = L * ρ * L - ρ := by
  unfold lindbladD
  rw [hH, hsq, Matrix.one_mul, Matrix.mul_one]
  ext i j
  simp [smul_eq_mul]
  ring

/-- Two-site midpoint dephasing rate: for any configuration pair differing on both
sites `3` and `4` (`s₃' = -s₃`, `s₄' = -s₄`, with `s₃² = s₄² = 1`), the combined
damping coefficient equals `-4 * γ`. -/
theorem two_site_dephasing_rate (γ s₃ s₄ : ℝ)
    (hs₃ : s₃ ^ 2 = 1) (hs₄ : s₄ ^ 2 = 1) :
    γ * ((s₃ * (-s₃) - 1) + (s₄ * (-s₄) - 1)) = -(4 * γ) := by
  rw [show s₃ * (-s₃) = -(s₃ ^ 2) by ring, show s₄ * (-s₄) = -(s₄ ^ 2) by ring, hs₃, hs₄]
  ring

/-! ### Part 2: Effective Anti-Zeno Transition Rate — Peak and Zeno Limit -/

/-- Second-order effective inter-block transition rate
`Γ_eff(J, ΔE, γ) = J² γ / (γ² + ΔE²)`. -/
noncomputable def gammaEff (J ΔE γ : ℝ) : ℝ :=
  J ^ 2 * γ / (γ ^ 2 + ΔE ^ 2)

/-- `Γ_eff` vanishes identically at `γ = 0`. -/
theorem gammaEff_zero (J ΔE : ℝ) : gammaEff J ΔE 0 = 0 := by
  simp [gammaEff]

/-- Exact value at the anti-Zeno resonance peak `γ = ΔE`. -/
theorem gammaEff_at_peak (J ΔE : ℝ) (hΔE : 0 < ΔE) :
    gammaEff J ΔE ΔE = J ^ 2 / (2 * ΔE) := by
  unfold gammaEff
  have hne : ΔE ≠ 0 := ne_of_gt hΔE
  field_simp [hne]
  ring

/-- Anti-Zeno peak inequality (AM–GM): for `ΔE > 0` and all `γ ≥ 0`,
`Γ_eff(J, ΔE, γ) ≤ Γ_eff(J, ΔE, ΔE) = J² / (2 ΔE)`. -/
theorem gammaEff_le_peak (J ΔE γ : ℝ) (hΔE : 0 < ΔE) (_hγ : 0 ≤ γ) :
    gammaEff J ΔE γ ≤ gammaEff J ΔE ΔE := by
  rw [gammaEff_at_peak J ΔE hΔE]
  unfold gammaEff
  have hden : 0 < γ ^ 2 + ΔE ^ 2 := by positivity
  have hden2 : 0 < 2 * ΔE := by positivity
  rw [div_le_div_iff₀ hden hden2]
  have hamgm : 2 * γ * ΔE ≤ γ ^ 2 + ΔE ^ 2 := by nlinarith [sq_nonneg (γ - ΔE)]
  nlinarith [sq_nonneg J]

/-- Strong-Zeno limit: `Γ_eff(J, ΔE, γ) → 0` as `γ → +∞`. -/
theorem gammaEff_tendsto_zero (J ΔE : ℝ) :
    Tendsto (fun γ : ℝ => gammaEff J ΔE γ) atTop (nhds 0) := by
  have hbound : ∀ᶠ γ : ℝ in atTop, 0 ≤ gammaEff J ΔE γ ∧ gammaEff J ΔE γ ≤ J ^ 2 / γ := by
    filter_upwards [eventually_gt_atTop (0 : ℝ)] with γ hγ
    unfold gammaEff
    constructor
    · positivity
    · have hden : 0 < γ ^ 2 + ΔE ^ 2 := by positivity
      rw [div_le_div_iff₀ hden hγ]
      nlinarith [sq_nonneg J, sq_nonneg ΔE]
  have hupper : Tendsto (fun γ : ℝ => J ^ 2 / γ) atTop (nhds 0) := by
    simpa [div_eq_mul_inv] using (tendsto_inv_atTop_zero.const_mul (J ^ 2))
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hupper
    (hbound.mono (fun _ h => h.1))
    (hbound.mono (fun _ h => h.2))

end MathFormalizer.Paper3.Theorem2

#print axioms MathFormalizer.Paper3.Theorem2.trace_mul_pinch
#print axioms MathFormalizer.Paper3.Theorem2.bond_severing_identity
#print axioms MathFormalizer.Paper3.Theorem2.trace_lindbladD_eq_zero
#print axioms MathFormalizer.Paper3.Theorem2.lindbladD_of_hermitian_involution
#print axioms MathFormalizer.Paper3.Theorem2.two_site_dephasing_rate
#print axioms MathFormalizer.Paper3.Theorem2.gammaEff_le_peak
#print axioms MathFormalizer.Paper3.Theorem2.gammaEff_tendsto_zero
