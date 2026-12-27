import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Analysis.SpecialFunctions.Complex.Circle
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Paper 3 Lemma 2 (`lem:u1_disentangle`) — Complete Concrete 0-Sorry Proof

`U(1)` Coaxial Equatorial Disentanglement No-Go Lemma.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 4.1, Lemma 2 (lines 277–298, Eq. 12).

Scope:
- Fully concrete formalization on the active two-site bond Hilbert space `Fin 4`
  (basis `(|00⟩, |01⟩, |10⟩, |11⟩)`) and the two-qubit conditional probe amplitude
  matrix `Fin 2 × Fin 2`.
- Zero abstract interfaces, zero `sorry`, zero custom axioms, only standard Lean
  axioms `[propext, Classical.choice, Quot.sound]`.
-/

namespace MathFormalizer.Paper3.Lemma2

open Matrix Complex

/-- Two-site bond kinetic operator `B₅₆ = |01⟩⟨10| + |10⟩⟨01|` (logical `X^L₅₆`)
in computational basis `(|00⟩, |01⟩, |10⟩, |11⟩)`. -/
def B56 : Matrix (Fin 4) (Fin 4) ℂ :=
  ![![0, 0, 0, 0],
    ![0, 0, 1, 0],
    ![0, 1, 0, 0],
    ![0, 0, 0, 0]]

/-- Odd-parity active DFS projector `P_odd = |01⟩⟨01| + |10⟩⟨10|` (`n₅₆ = 1`). -/
def Podd : Matrix (Fin 4) (Fin 4) ℂ :=
  ![![0, 0, 0, 0],
    ![0, 1, 0, 0],
    ![0, 0, 1, 0],
    ![0, 0, 0, 0]]

/-- Even-parity dead-kernel projector `P_even = |00⟩⟨00| + |11⟩⟨11|` (`n₅₆ ∈ {0, 2}`). -/
def Peven : Matrix (Fin 4) (Fin 4) ℂ :=
  ![![1, 0, 0, 0],
    ![0, 0, 0, 0],
    ![0, 0, 0, 0],
    ![0, 0, 0, 1]]

/-- Logical `|+_{X,L}⟩ = (|01⟩ + |10⟩) / √2`. -/
noncomputable def ketPlusXL : Fin 4 → ℂ :=
  let c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  ![0, c, c, 0]

/-- Logical `|-_{X,L}⟩ = (|01⟩ - |10⟩) / √2`. -/
noncomputable def ketMinusXL : Fin 4 → ℂ :=
  let c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  ![0, c, -c, 0]

/-- Equatorial product state `|φ, φ'⟩ = (1/2) (|0⟩ + e^{iφ}|1⟩) ⊗ (|0⟩ + e^{iφ'}|1⟩)`. -/
noncomputable def equatorialProd (φ φ' : ℝ) : Fin 4 → ℂ :=
  let p : ℂ := Complex.exp (Complex.I * (φ : ℂ))
  let q : ℂ := Complex.exp (Complex.I * (φ' : ℂ))
  ![(1 : ℂ) / 2, q / 2, p / 2, (p * q) / 2]

/-- Part 1a: `B₅₆² = P_odd`. -/
theorem B56_sq_eq_Podd : B56 * B56 = Podd := by
  ext i j
  rw [Matrix.mul_apply, Fin.sum_univ_four]
  fin_cases i <;> fin_cases j <;> simp [B56, Podd]

/-- Part 1b: `B₅₆` annihilates the even-parity dead kernel `P_even`. -/
theorem B56_mul_Peven_eq_zero : B56 * Peven = 0 := by
  ext i j
  rw [Matrix.mul_apply, Fin.sum_univ_four]
  fin_cases i <;> fin_cases j <;> simp [B56, Peven]

/-- Part 1c: Completeness of parity projectors `P_odd + P_even = 1`. -/
theorem Podd_add_Peven_eq_one : Podd + Peven = 1 := by
  ext i j
  rw [Matrix.add_apply]
  fin_cases i <;> fin_cases j <;> simp [Podd, Peven]

/-- `|+_{X,L}⟩` is a `+1` eigenstate of `B₅₆`. -/
theorem B56_mulVec_ketPlusXL : B56.mulVec ketPlusXL = ketPlusXL := by
  ext i
  rw [Matrix.mulVec, dotProduct, Fin.sum_univ_four]
  fin_cases i <;> simp [B56, ketPlusXL]

/-- `|-_{X,L}⟩` is a `-1` eigenstate of `B₅₆`. -/
theorem B56_mulVec_ketMinusXL : B56.mulVec ketMinusXL = -ketMinusXL := by
  ext i
  rw [Matrix.mulVec, dotProduct, Fin.sum_univ_four]
  fin_cases i <;> simp [B56, ketMinusXL]

private lemma inv_two_eq_mul_inv_sqrt2 :
    (1 : ℂ) / 2 = ((1 / Real.sqrt 2 : ℝ) : ℂ) * ((1 / Real.sqrt 2 : ℝ) : ℂ) := by
  have h : (1 / 2 : ℝ) = (1 / Real.sqrt 2 : ℝ) * (1 / Real.sqrt 2 : ℝ) := by
    have h2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
    field_simp
    linarith
  have hc := congrArg (fun r : ℝ => (r : ℂ)) h
  simpa using hc

/-- Part 2a: Coaxial equatorial product state `|φ, φ⟩` projects onto
`(1/√2) e^{iφ} |+_{X,L}⟩` in the odd-parity DFS sector. -/
theorem Podd_mulVec_coaxial_same (φ : ℝ) :
    Podd.mulVec (equatorialProd φ φ) =
      (((1 / Real.sqrt 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (φ : ℂ))) • ketPlusXL := by
  have hc2 : (((1 / Real.sqrt 2 : ℝ) : ℂ) * ((1 / Real.sqrt 2 : ℝ) : ℂ)) = (1 : ℂ) / 2 :=
    inv_two_eq_mul_inv_sqrt2.symm
  ext i
  rw [Matrix.mulVec, dotProduct, Fin.sum_univ_four]
  fin_cases i <;>
    simp [Podd, equatorialProd, ketPlusXL] <;>
    (have hsq : (((Real.sqrt 2 : ℝ) : ℂ)⁻¹) ^ 2 = (1 : ℂ) / 2 := by
       rw [pow_two]; simpa [one_div] using hc2
     ring_nf
     rw [hsq])

/-- Part 2b: Anti-parallel coaxial equatorial product state `|φ, φ + π⟩` projects onto
`-(1/√2) e^{iφ} |-_{X,L}⟩` in the odd-parity DFS sector.
Note: explicitly retains the global phase factor `-(1/√2) e^{iφ}`. -/
theorem Podd_mulVec_coaxial_opp (φ : ℝ) :
    Podd.mulVec (equatorialProd φ (φ + Real.pi)) =
      (-(((1 / Real.sqrt 2 : ℝ) : ℂ) * Complex.exp (Complex.I * (φ : ℂ)))) • ketMinusXL := by
  have hc2 : (((1 / Real.sqrt 2 : ℝ) : ℂ) * ((1 / Real.sqrt 2 : ℝ) : ℂ)) = (1 : ℂ) / 2 :=
    inv_two_eq_mul_inv_sqrt2.symm
  have hexp :
      Complex.exp (Complex.I * ((φ : ℂ) + (Real.pi : ℂ))) =
        -Complex.exp (Complex.I * (φ : ℂ)) := by
    rw [mul_add, Complex.exp_add, mul_comm Complex.I (Real.pi : ℂ), Complex.exp_pi_mul_I]
    ring
  ext i
  rw [Matrix.mulVec, dotProduct, Fin.sum_univ_four]
  fin_cases i
  · simp [Podd, equatorialProd, ketMinusXL, hexp]
  · simp [Podd, equatorialProd, ketMinusXL, hexp]
    have hsq : (((Real.sqrt 2 : ℝ) : ℂ)⁻¹) ^ 2 = (1 : ℂ) / 2 := by
      rw [pow_two]; simpa [one_div] using hc2
    ring_nf; rw [hsq]; ring
  · simp [Podd, equatorialProd, ketMinusXL, hexp]
    have hsq : (((Real.sqrt 2 : ℝ) : ℂ)⁻¹) ^ 2 = (1 : ℂ) / 2 := by
      rw [pow_two]; simpa [one_div] using hc2
    ring_nf; rw [hsq]
  · simp [Podd, equatorialProd, ketMinusXL, hexp]

/-- Orthogonal equatorial product state `|+_x, ±_y⟩ = |0, ±π/2⟩` projects onto
`(1/√2) (|01⟩ ∓ i|10⟩)`, i.e. `|∓_{Y,L}⟩` in the DFS sector. -/
theorem Podd_mulVec_XY_plus :
    Podd.mulVec (equatorialProd 0 (Real.pi / 2)) =
      ![0, Complex.I / 2, (1 : ℂ) / 2, 0] := by
  have hi : Complex.exp (Complex.I * ((Real.pi : ℂ) / 2)) = Complex.I := by
    rw [show ((Real.pi : ℂ) / 2) = ((Real.pi / 2 : ℝ) : ℂ) by push_cast; rfl]
    rw [mul_comm, Complex.exp_mul_I]
    simp [Complex.cos_pi_div_two, Complex.sin_pi_div_two]
  ext i
  rw [Matrix.mulVec, dotProduct, Fin.sum_univ_four]
  fin_cases i <;> simp [Podd, equatorialProd, hi]

/-- Unnormalized two-qubit conditional amplitude matrix `C^{(b)}` from the proof of
Lemma 2 (line 291):
`C^{(b)} = (1/√2) * [[u₀, v₀], [u₁, v₁]] * diag(α*, β*) * [[e^{-iθ}, e^{iθ}], [e^{iθ}, e^{-iθ}]]`. -/
noncomputable def condAmpMatrix (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  let c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  let ep : ℂ := Complex.exp (Complex.I * (θ : ℂ))
  let em : ℂ := Complex.exp (-(Complex.I * (θ : ℂ)))
  c • (!![u₀, v₀; u₁, v₁] *
       !![starRingEnd ℂ α, 0; 0, starRingEnd ℂ β] *
       !![em, ep; ep, em])

/-- Pre-`U₂` pure-state concurrence `C_{S₁,56}^{(pre)} = 2 |u₀ v₁ - u₁ v₀|`. -/
noncomputable def preConcurrence (u₀ v₀ u₁ v₁ : ℂ) : ℝ :=
  2 * ‖u₀ * v₁ - u₁ * v₀‖

/-- Weighted conditional concurrence `p_b C(|ψ_{S₁S₂}^{(b)}⟩) = 2 |det C^{(b)}|`. -/
noncomputable def weightedConcurrence (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) : ℝ :=
  2 * ‖(condAmpMatrix θ u₀ v₀ u₁ v₁ α β).det‖

/-- Exact determinant identity from the proof of Lemma 2 (line 293):
`det C^{(b)} = -i sin(2θ) · α* β* (u₀ v₁ - u₁ v₀)`. -/
theorem det_condAmpMatrix (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) :
    (condAmpMatrix θ u₀ v₀ u₁ v₁ α β).det =
      -Complex.I * (Real.sin (2 * θ) : ℂ) * starRingEnd ℂ α * starRingEnd ℂ β *
        (u₀ * v₁ - u₁ * v₀) := by
  have hc2 : (((1 / Real.sqrt 2 : ℝ) : ℂ) ^ 2) = (1 : ℂ) / 2 := by
    rw [pow_two]; exact inv_two_eq_mul_inv_sqrt2.symm
  have hgate :
      Complex.exp (-(Complex.I * (θ : ℂ))) * Complex.exp (-(Complex.I * (θ : ℂ))) -
      Complex.exp (Complex.I * (θ : ℂ)) * Complex.exp (Complex.I * (θ : ℂ)) =
        -(2 * Complex.I * (Real.sin (2 * θ) : ℂ)) := by
    have h1 :
        Complex.exp (-(Complex.I * (θ : ℂ))) * Complex.exp (-(Complex.I * (θ : ℂ))) =
          Complex.exp (-((2 * θ : ℝ) : ℂ) * Complex.I) := by
      rw [← Complex.exp_add]
      congr 1; push_cast; ring
    have h2 :
        Complex.exp (Complex.I * (θ : ℂ)) * Complex.exp (Complex.I * (θ : ℂ)) =
          Complex.exp (((2 * θ : ℝ) : ℂ) * Complex.I) := by
      rw [← Complex.exp_add]
      congr 1; push_cast; ring
    rw [h1, h2]
    rw [show -((2 * θ : ℝ) : ℂ) * Complex.I = ((-(2 * θ) : ℝ) : ℂ) * Complex.I by push_cast; ring]
    rw [Complex.exp_mul_I, Complex.exp_mul_I]
    simp only [Complex.ofReal_neg, Complex.cos_neg, Complex.sin_neg, ← Complex.ofReal_sin]
    ring
  unfold condAmpMatrix
  dsimp only
  rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul]
  rw [Matrix.det_fin_two, Matrix.det_fin_two, Matrix.det_fin_two]
  simp only [Fintype.card_fin, Matrix.of_apply, Matrix.cons_val_zero, Matrix.cons_val_one,
    mul_zero, sub_zero]
  rw [hc2, hgate]
  ring

/-- Weighted conditional concurrence equals `|sin(2θ)| · |α| · |β| · C_{S₁,56}^{(pre)}`. -/
theorem weightedConcurrence_eq (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) :
    weightedConcurrence θ u₀ v₀ u₁ v₁ α β =
      |Real.sin (2 * θ)| * ‖α‖ * ‖β‖ * preConcurrence u₀ v₀ u₁ v₁ := by
  unfold weightedConcurrence preConcurrence
  rw [det_condAmpMatrix]
  simp only [norm_mul, norm_neg, Complex.norm_I, Complex.norm_real, Real.norm_eq_abs,
    Complex.norm_conj, one_mul]
  ring

/-- Lemma 2, Part 3 (Eq. 12): Summing over any orthonormal pair
`{|b₊⟩ = α|+_{X,L}⟩ + β|-_{X,L}⟩, |b₋⟩ = -β*|+_{X,L}⟩ + α*|-_{X,L}⟩}` on `n₅₆ = 1`. -/
theorem sum_orthonormal_weightedConcurrence (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) :
    weightedConcurrence θ u₀ v₀ u₁ v₁ α β +
      weightedConcurrence θ u₀ v₀ u₁ v₁ (-starRingEnd ℂ β) (starRingEnd ℂ α) =
      |Real.sin (2 * θ)| * (2 * ‖α‖ * ‖β‖) * preConcurrence u₀ v₀ u₁ v₁ := by
  rw [weightedConcurrence_eq, weightedConcurrence_eq]
  simp only [norm_neg, Complex.norm_conj]
  ring

/-- Lemma 2, Part 2 corollary: Any coaxial measurement basis (`α = 0` or `β = 0`)
enforces identically zero translated entanglement for all `θ` and all pre-`U₂` states. -/
theorem coaxial_zero_concurrence (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ)
    (hcoax : α = 0 ∨ β = 0) :
    weightedConcurrence θ u₀ v₀ u₁ v₁ α β +
      weightedConcurrence θ u₀ v₀ u₁ v₁ (-starRingEnd ℂ β) (starRingEnd ℂ α) = 0 := by
  rw [sum_orthonormal_weightedConcurrence]
  rcases hcoax with rfl | rfl <;> simp

/-- Lemma 2, Part 3 corollary: Any MUB basis on the `Z_L–Y_L` great circle
(`‖α‖ = ‖β‖ = 1/√2`) achieves exact equality `|sin(2θ)| · C^{(pre)}`,
and saturates to `C^{(pre)}` at `θ = π/4`. -/
theorem mub_saturated_at_pi_div_four (u₀ v₀ u₁ v₁ α β : ℂ)
    (hα : ‖α‖ = 1 / Real.sqrt 2) (hβ : ‖β‖ = 1 / Real.sqrt 2) :
    weightedConcurrence (Real.pi / 4) u₀ v₀ u₁ v₁ α β +
      weightedConcurrence (Real.pi / 4) u₀ v₀ u₁ v₁ (-starRingEnd ℂ β) (starRingEnd ℂ α) =
      preConcurrence u₀ v₀ u₁ v₁ := by
  rw [sum_orthonormal_weightedConcurrence, hα, hβ]
  have h2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
  have hmub : 2 * (1 / Real.sqrt 2) * (1 / Real.sqrt 2) = 1 := by
    field_simp
    linarith
  have hsin : |Real.sin (2 * (Real.pi / 4))| = 1 := by
    rw [show 2 * (Real.pi / 4) = Real.pi / 2 by ring, Real.sin_pi_div_two]
    norm_num
  rw [hsin, hmub]
  ring

end MathFormalizer.Paper3.Lemma2

#print axioms MathFormalizer.Paper3.Lemma2.B56_sq_eq_Podd
#print axioms MathFormalizer.Paper3.Lemma2.Podd_mulVec_coaxial_same
#print axioms MathFormalizer.Paper3.Lemma2.Podd_mulVec_coaxial_opp
#print axioms MathFormalizer.Paper3.Lemma2.det_condAmpMatrix
#print axioms MathFormalizer.Paper3.Lemma2.sum_orthonormal_weightedConcurrence
#print axioms MathFormalizer.Paper3.Lemma2.coaxial_zero_concurrence
#print axioms MathFormalizer.Paper3.Lemma2.mub_saturated_at_pi_div_four
