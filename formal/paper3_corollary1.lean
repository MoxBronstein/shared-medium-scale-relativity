import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Kronecker
import Mathlib.Analysis.Matrix.Spectrum
import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic

/-!
# Paper 3 Corollary 1 (`cor:spacelike_harvest`) — Concrete 0-Sorry Core

Spacelike Pre-Existing Entanglement-Harvesting Floor and Three-Act Unification.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 4.2, Corollary 1 (lines 304–310), Eq. 4 (lines 106–109), and PPT gate (line 271).

Scope (strictly concrete, 0 `sorry`, 0 abstract interfaces, 0 custom axioms):
1. Strict spacelike commutativity at `Δt = 0`: `(A ⊗ₖ 1) * (1 ⊗ₖ B) = (1 ⊗ₖ B) * (A ⊗ₖ 1)`.
2. Exact unitarity and `θ = π/4` closed form (Eq. 4) of the reduced bond coherence
   gate `U_eff(θ) = P_even + cos(2θ) P_odd - i sin(2θ) B`.
3. NPT/PPT gate criterion: a Hermitian matrix with a strictly negative eigenvalue
   is not positive semidefinite.
4. Spacelike harvesting amplification ratio bound (`0 < C₀`, `M * C₀ ≤ C₁ → M ≤ C₁ / C₀`).
-/

namespace MathFormalizer.Paper3.Corollary1

open Matrix
open scoped ComplexOrder

/-- Strict spacelike commutativity at `Δt = 0`: local operators acting on disjoint
Hilbert-space factors commute identically, enforcing zero causal signaling between
`O₁` and `O₂` at zero delay. -/
theorem spacelike_disjoint_comm {n₁ n₂ : ℕ}
    (A : Matrix (Fin n₁) (Fin n₁) ℂ)
    (B : Matrix (Fin n₂) (Fin n₂) ℂ) :
    Matrix.kroneckerMap (· * ·) A (1 : Matrix (Fin n₂) (Fin n₂) ℂ) *
      Matrix.kroneckerMap (· * ·) (1 : Matrix (Fin n₁) (Fin n₁) ℂ) B =
    Matrix.kroneckerMap (· * ·) (1 : Matrix (Fin n₁) (Fin n₁) ℂ) B *
      Matrix.kroneckerMap (· * ·) A (1 : Matrix (Fin n₂) (Fin n₂) ℂ) := by
  rw [← Matrix.mul_kronecker_mul, ← Matrix.mul_kronecker_mul]
  simp only [Matrix.mul_one, Matrix.one_mul]

/-- Two-site bond kinetic operator `B` on `Fin 4`. -/
def bondB : Matrix (Fin 4) (Fin 4) ℂ :=
  !![0, 0, 0, 0;
     0, 0, 1, 0;
     0, 1, 0, 0;
     0, 0, 0, 0]

/-- Odd-parity DFS projector `P_odd` on `Fin 4`. -/
def Podd : Matrix (Fin 4) (Fin 4) ℂ :=
  !![0, 0, 0, 0;
     0, 1, 0, 0;
     0, 0, 1, 0;
     0, 0, 0, 0]

/-- Even-parity dead-kernel projector `P_even` on `Fin 4`. -/
def Peven : Matrix (Fin 4) (Fin 4) ℂ :=
  !![1, 0, 0, 0;
     0, 0, 0, 0;
     0, 0, 0, 0;
     0, 0, 0, 1]

/-- Reduced single-probe `bond` coherence operator
`U_eff(θ) = P_even + cos(2θ) P_odd - i sin(2θ) B` (Eq. 4). -/
noncomputable def Ueff (θ : ℝ) : Matrix (Fin 4) (Fin 4) ℂ :=
  Peven + (Real.cos (2 * θ) : ℂ) • Podd - (Complex.I * (Real.sin (2 * θ) : ℂ)) • bondB

/-- Eq. 4 closed form at `θ = π/4`: `U_eff(π/4) = P_even - i B`. -/
theorem Ueff_pi_div_four :
    Ueff (Real.pi / 4) = Peven - Complex.I • bondB := by
  unfold Ueff
  rw [show 2 * (Real.pi / 4) = Real.pi / 2 by ring,
      Real.cos_pi_div_two, Real.sin_pi_div_two]
  simp

/-- Exact unitarity of `U_eff(θ)` for every `θ : ℝ`: `U_eff(θ) * U_eff(θ)ᴴ = 1`. -/
theorem Ueff_mul_conj_eq_one (θ : ℝ) :
    Ueff θ * (Ueff θ)ᴴ = 1 := by
  have hpyth : (Real.cos (2 * θ) : ℂ) ^ 2 + (Real.sin (2 * θ) : ℂ) ^ 2 = 1 := by
    exact_mod_cast Real.cos_sq_add_sin_sq (2 * θ)
  have hcore : ∀ (c s : ℝ),
      let M : Matrix (Fin 4) (Fin 4) ℂ :=
        Peven + (c : ℂ) • Podd - (Complex.I * (s : ℂ)) • bondB
      (c : ℂ) ^ 2 + (s : ℂ) ^ 2 = 1 → M * Mᴴ = 1 := by
    intro c s M hcs
    ext i j
    rw [Matrix.mul_apply, Fin.sum_univ_four]
    simp only [Matrix.conjTranspose_apply, Complex.star_def]
    fin_cases i <;> fin_cases j
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]; ring_nf; simp only [Complex.I_sq]; ring_nf; exact hcs
    · simp [M, Peven, Podd, bondB]; ring
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]; ring
    · simp [M, Peven, Podd, bondB]; ring_nf; simp only [Complex.I_sq]; ring_nf; rw [add_comm]; exact hcs
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
    · simp [M, Peven, Podd, bondB]
  exact hcore (Real.cos (2 * θ)) (Real.sin (2 * θ)) hpyth

/-- Exact linear PPT gate criterion: if a Hermitian matrix (representing `ρ^{T₂}`)
has any strictly negative eigenvalue, it cannot be positive semidefinite. -/
theorem not_posSemidef_of_neg_eigenvalue {n : ℕ}
    {M : Matrix (Fin n) (Fin n) ℂ} (hM : M.IsHermitian)
    (i : Fin n) (hneg : hM.eigenvalues i < 0) :
    ¬ M.PosSemidef := by
  intro hpsd
  have hnonneg : 0 ≤ hM.eigenvalues i := hpsd.eigenvalues_nonneg i
  linarith

/-- Spacelike harvesting amplification ratio lower bound. -/
theorem harvesting_amplification_ge (C₀ C₁ M : ℝ)
    (hC₀ : 0 < C₀) (hamp : M * C₀ ≤ C₁) :
    M ≤ C₁ / C₀ :=
  (le_div_iff₀ hC₀).mpr hamp

/-- Strictly larger light-cone value implies amplification ratio `> 1`. -/
theorem harvesting_amplification_gt_one (C₀ C₁ : ℝ)
    (hC₀ : 0 < C₀) (hlt : C₀ < C₁) :
    1 < C₁ / C₀ :=
  (one_lt_div hC₀).mpr hlt

end MathFormalizer.Paper3.Corollary1

#print axioms MathFormalizer.Paper3.Corollary1.spacelike_disjoint_comm
#print axioms MathFormalizer.Paper3.Corollary1.Ueff_pi_div_four
#print axioms MathFormalizer.Paper3.Corollary1.Ueff_mul_conj_eq_one
#print axioms MathFormalizer.Paper3.Corollary1.not_posSemidef_of_neg_eigenvalue
#print axioms MathFormalizer.Paper3.Corollary1.harvesting_amplification_ge
#print axioms MathFormalizer.Paper3.Corollary1.harvesting_amplification_gt_one
