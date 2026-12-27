import Mathlib.Data.Matrix.Basic
import Mathlib.Analysis.Matrix.Spectrum
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Paper 3 Theorem 1 (`thm:fdt_eth`) — Concrete 0-Sorry Algebraic & Analytic Core

Infinite-Temperature Boundary, Dual-Wake Splitting, and FDT–ETH `O(L⁻¹)` Thermal Drift.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 2.2, Theorem 1 (lines 187–204, Eq. 8).

Scope (strictly concrete, 0 `sorry`, 0 abstract interfaces, 0 custom axioms):
1. Part 1a: Infinite-temperature unitality (`W * (c • 1) * Wᴴ = c • 1` for unitary `W`).
2. Part 1b: Spin-flip symmetry shielding (any trace-1 `2×2` matrix commuting with
   both `σᶻ` and `σˣ` equals `(1/2) • 1`).
3. Part 2a: Exact concrete `hermitianTraceNorm` distance of the pure-dephasing
   `bond` Choi difference `(1/2) • !![0, δu; δu*, 0]` equals `(1/2) * ‖δu‖`.
4. Part 2b: Exact Gibbs ensemble derivatives over a finite non-empty spectrum:
   - `d/dβ E_eq(β) = -Var_β(H)`
   - `d/dβ ⟨O⟩_β = -Cov_β(O, H)` (for complex, possibly non-Hermitian `O`).
5. Part 2c: Exact FDT linear-response identity (Eq. 8):
   `A_lin = (ΔE / 2) * ‖Cov_β(O, H)‖ / Var_β(H) = K / L`.

Physical hypotheses outside pure finite-dimensional mathematics (ETH matching
`A_diag ≈ A_ETH`, thermal clustering `K(β) = O(1)`, and integrable vs. chaotic
long-time revivals) are explicitly kept out of Lean axioms.
-/

namespace MathFormalizer.Paper3.Theorem1

open Matrix Polynomial

/-! ### Part 0: Concrete Hermitian Trace Norm (reused from `paper3_lemma1.lean`) -/

/-- Concrete trace norm `‖A‖₁ = ∑ |λᵢ(A)|` for a finite complex Hermitian matrix. -/
noncomputable def hermitianTraceNorm {n : ℕ} (A : Matrix (Fin n) (Fin n) ℂ)
    (hA : A.IsHermitian) : ℝ :=
  ∑ i : Fin n, |hA.eigenvalues i|

lemma hermitianTraceNorm_of_charpoly_eq {n : ℕ}
    (A : Matrix (Fin n) (Fin n) ℂ) (hA : A.IsHermitian)
    (d : Fin n → ℝ)
    (hcp : A.charpoly = ∏ i : Fin n, (Polynomial.X - Polynomial.C (d i : ℂ))) :
    hermitianTraceNorm A hA = ∑ i : Fin n, |d i| := by
  have hprod :
      ∏ i : Fin n, (Polynomial.X - Polynomial.C (hA.eigenvalues i : ℂ)) =
      ∏ i : Fin n, (Polynomial.X - Polynomial.C (d i : ℂ)) :=
    hA.charpoly_eq.symm.trans hcp
  have hroots :
      Finset.univ.val.map (fun i : Fin n => (hA.eigenvalues i : ℂ)) =
      Finset.univ.val.map (fun i : Fin n => (d i : ℂ)) := by
    have h := congrArg Polynomial.roots hprod
    rw [Polynomial.roots_prod _ _ (Finset.prod_ne_zero_iff.mpr (fun i _ => Polynomial.X_sub_C_ne_zero _)),
        Polynomial.roots_prod _ _ (Finset.prod_ne_zero_iff.mpr (fun i _ => Polynomial.X_sub_C_ne_zero _))] at h
    simpa [Polynomial.roots_X_sub_C] using h
  have hnorms :
      (Finset.univ.val.map (fun i : Fin n => ‖(hA.eigenvalues i : ℂ)‖)).sum =
      (Finset.univ.val.map (fun i : Fin n => ‖(d i : ℂ)‖)).sum := by
    have h := congrArg (fun m : Multiset ℂ => (m.map norm).sum) hroots
    simpa only [Multiset.map_map, Function.comp_def] using h
  simp only [Complex.norm_real, Real.norm_eq_abs] at hnorms
  simpa only [hermitianTraceNorm, Finset.sum_eq_multiset_sum] using hnorms

lemma isHermitian_diagonal_ofReal {n : ℕ} (d : Fin n → ℝ) :
    (Matrix.diagonal (fun i : Fin n => (d i : ℂ))).IsHermitian := by
  ext i j
  rw [Matrix.conjTranspose_apply]
  by_cases h : i = j
  · subst h; simp
  · have h' : j ≠ i := Ne.symm h
    simp [h, h']

lemma hermitianTraceNorm_diagonal {n : ℕ} (d : Fin n → ℝ)
    (hD : (Matrix.diagonal (fun i : Fin n => (d i : ℂ))).IsHermitian :=
      isHermitian_diagonal_ofReal d) :
    hermitianTraceNorm (Matrix.diagonal (fun i : Fin n => (d i : ℂ))) hD =
      ∑ i : Fin n, |d i| := by
  apply hermitianTraceNorm_of_charpoly_eq
  rw [Matrix.charpoly_diagonal]

lemma isHermitian_conj_unitary {n : ℕ}
    {A : Matrix (Fin n) (Fin n) ℂ} (hA : A.IsHermitian)
    (U : Matrix (Fin n) (Fin n) ℂ) :
    (Uᴴ * A * U).IsHermitian := by
  unfold Matrix.IsHermitian
  simp [Matrix.conjTranspose_mul, Matrix.mul_assoc, hA.eq]

lemma hermitianTraceNorm_conj_unitary {n : ℕ}
    {A : Matrix (Fin n) (Fin n) ℂ} (hA : A.IsHermitian)
    (U : Matrix (Fin n) (Fin n) ℂ) (hU : Uᴴ * U = 1) :
    hermitianTraceNorm (Uᴴ * A * U) (isHermitian_conj_unitary hA U) =
      hermitianTraceNorm A hA := by
  have hU' : U * Uᴴ = 1 := mul_eq_one_comm.mp hU
  apply hermitianTraceNorm_of_charpoly_eq
  calc
    (Uᴴ * A * U).charpoly = (U * (Uᴴ * A)).charpoly := Matrix.charpoly_mul_comm (Uᴴ * A) U
    _ = ((U * Uᴴ) * A).charpoly := by rw [Matrix.mul_assoc]
    _ = A.charpoly := by rw [hU', Matrix.one_mul]
    _ = ∏ i : Fin n, (Polynomial.X - Polynomial.C (hA.eigenvalues i : ℂ)) := hA.charpoly_eq

/-! ### Part 1: Infinite-Temperature Unitality & Spin-Flip Symmetry Shielding -/

/-- Part 1a: Any unitary operator `W` (`W * Wᴴ = 1`) leaves every scalar multiple
of the identity matrix invariant, enforcing `A_caus(β = 0) = 0` and `Σ_{1→2}^{bond}(β = 0) = 0`. -/
theorem unitary_preserves_scalar_id {n : ℕ} (W : Matrix (Fin n) (Fin n) ℂ)
    (hW : W * Wᴴ = 1) (c : ℂ) :
    W * (c • (1 : Matrix (Fin n) (Fin n) ℂ)) * Wᴴ =
      c • (1 : Matrix (Fin n) (Fin n) ℂ) := by
  rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one, hW]

/-- Single-qubit Pauli `σᶻ`. -/
def pauliZ : Matrix (Fin 2) (Fin 2) ℂ := !![1, 0; 0, -1]

/-- Single-qubit Pauli `σˣ`. -/
def pauliX : Matrix (Fin 2) (Fin 2) ℂ := !![0, 1; 1, 0]

/-- Part 1b: Any unit-trace single-qubit matrix invariant under both `σᶻ` conjugation
(diagonal) and `σˣ` conjugation (spin-flip invariant) equals `(1/2) • 1`. -/
theorem spin_flip_shielding_single_site (ρ : Matrix (Fin 2) (Fin 2) ℂ)
    (htr : ρ.trace = 1)
    (hz : pauliZ * ρ * pauliZ = ρ)
    (hx : pauliX * ρ * pauliX = ρ) :
    ρ = ((1 : ℂ) / 2) • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
  have h01 : -(ρ 0 1) = ρ 0 1 := by
    have := congrFun (congrFun hz 0) 1
    simpa [pauliZ, Matrix.mul_apply, Matrix.vecMul, dotProduct, Fin.sum_univ_two] using this
  have h10 : -(ρ 1 0) = ρ 1 0 := by
    have := congrFun (congrFun hz 1) 0
    simpa [pauliZ, Matrix.mul_apply, Matrix.vecMul, dotProduct, Fin.sum_univ_two] using this
  have hdiag : ρ 1 1 = ρ 0 0 := by
    have := congrFun (congrFun hx 0) 0
    simpa [pauliX, Matrix.mul_apply, Matrix.vecMul, dotProduct, Fin.sum_univ_two] using this
  have htr' : ρ 0 0 + ρ 1 1 = 1 := by
    simpa [Matrix.trace, Fin.sum_univ_two] using htr
  have hρ00 : ρ 0 0 = (1 : ℂ) / 2 := by linear_combination (1 / 2 : ℂ) * htr' - (1 / 2 : ℂ) * hdiag
  have hρ11 : ρ 1 1 = (1 : ℂ) / 2 := by rw [hdiag, hρ00]
  have hρ01 : ρ 0 1 = 0 := by linear_combination -(1 / 2 : ℂ) * h01
  have hρ10 : ρ 1 0 = 0 := by linear_combination -(1 / 2 : ℂ) * h10
  ext i j
  fin_cases i <;> fin_cases j <;> simp [hρ00, hρ01, hρ10, hρ11]

/-! ### Part 2a: Exact Trace Distance of Pure-Dephasing `bond` Choi Difference -/

/-- Pure-dephasing `bond` Choi difference `(1/2) • !![0, δu; δu*, 0]` on `{|00⟩, |11⟩}`. -/
noncomputable def bondChoiDiff (δu : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![0, δu / 2; starRingEnd ℂ δu / 2, 0]

lemma isHermitian_bondChoiDiff (δu : ℂ) : (bondChoiDiff δu).IsHermitian := by
  ext i j
  rw [Matrix.conjTranspose_apply, Complex.star_def]
  fin_cases i <;> fin_cases j <;> simp [bondChoiDiff, map_ofNat]

private noncomputable def choiDiagUnitary (δu : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  let c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  let u : ℂ := δu / (‖δu‖ : ℂ)
  !![c * u, c * u; c, -c]

private lemma inv_sqrt2_sq :
    (((1 / Real.sqrt 2 : ℝ) : ℂ) * ((1 / Real.sqrt 2 : ℝ) : ℂ)) = (1 : ℂ) / 2 := by
  have h : (1 / Real.sqrt 2 : ℝ) * (1 / Real.sqrt 2 : ℝ) = (1 / 2 : ℝ) := by
    have h2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
    field_simp; linarith
  have hc := congrArg (fun r : ℝ => (r : ℂ)) h
  simpa using hc

private lemma conj_mul_self_eq_norm_sq (z : ℂ) :
    starRingEnd ℂ z * z = ((‖z‖ ^ 2 : ℝ) : ℂ) := by
  rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]

private lemma phase_mul_conj {z : ℂ} (hz : z ≠ 0) :
    starRingEnd ℂ (z / (‖z‖ : ℂ)) * (z / (‖z‖ : ℂ)) = 1 := by
  have hn : (‖z‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hz
  have hmul := conj_mul_self_eq_norm_sq z
  simp only [map_div₀, Complex.conj_ofReal]
  field_simp [hn]
  push_cast at hmul ⊢
  exact hmul

private lemma conj_phase_mul_self {z : ℂ} (hz : z ≠ 0) :
    starRingEnd ℂ (z / (‖z‖ : ℂ)) * z = (‖z‖ : ℂ) := by
  have hn : (‖z‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hz
  have hmul := conj_mul_self_eq_norm_sq z
  simp only [map_div₀, Complex.conj_ofReal]
  field_simp [hn]
  simpa [pow_two] using hmul

private lemma conj_self_mul_phase {z : ℂ} (hz : z ≠ 0) :
    starRingEnd ℂ z * (z / (‖z‖ : ℂ)) = (‖z‖ : ℂ) := by
  have hn : (‖z‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hz
  have hmul := conj_mul_self_eq_norm_sq z
  field_simp [hn]
  simpa [pow_two] using hmul

/-- Part 2a: Exact trace distance `A_caus = (1/2) * ‖bondChoiDiff δu‖₁ = (1/2) * ‖δu‖`. -/
theorem bondChoiDiff_trace_dist (δu : ℂ) :
    (1 / 2 : ℝ) * hermitianTraceNorm (bondChoiDiff δu) (isHermitian_bondChoiDiff δu) =
      (1 / 2 : ℝ) * ‖δu‖ := by
  by_cases h0 : δu = 0
  · have hzero : bondChoiDiff δu = Matrix.diagonal (fun _ : Fin 2 => ((0 : ℝ) : ℂ)) := by
      ext i j; fin_cases i <;> fin_cases j <;> simp [bondChoiDiff, h0]
    have hnorm :
        hermitianTraceNorm (bondChoiDiff δu) (isHermitian_bondChoiDiff δu) =
          ∑ _i : Fin 2, |(0 : ℝ)| := by
      simpa [hzero] using hermitianTraceNorm_diagonal (fun _ : Fin 2 => (0 : ℝ))
    rw [hnorm]; simp [h0]
  · set c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
    set u : ℂ := δu / (‖δu‖ : ℂ)
    have hcc : starRingEnd ℂ c = c := Complex.conj_ofReal _
    have hcpow : c ^ 2 = (1 : ℂ) / 2 := by rw [pow_two]; exact inv_sqrt2_sq
    have hu : starRingEnd ℂ u * u = 1 := phase_mul_conj h0
    have hgu : starRingEnd ℂ u * δu = (‖δu‖ : ℂ) := conj_phase_mul_self h0
    have hgu' : starRingEnd ℂ δu * u = (‖δu‖ : ℂ) := conj_self_mul_phase h0
    have hU : (choiDiagUnitary δu)ᴴ * choiDiagUnitary δu = 1 := by
      have hU_core : ∀ (a b : ℂ), starRingEnd ℂ a = a → a ^ 2 = (1 : ℂ) / 2 →
          starRingEnd ℂ b * b = 1 →
          (!![a * b, a * b; a, -a])ᴴ * !![a * b, a * b; a, -a] = 1 := by
        intro a b hca ha2 hbb
        ext i j
        rw [Matrix.mul_apply, Fin.sum_univ_two]
        simp only [Matrix.conjTranspose_apply, Complex.star_def]
        fin_cases i <;> fin_cases j <;>
          simp [hca] <;>
          ring_nf <;>
          simp only [ha2] <;>
          linear_combination (1 / 2 : ℂ) * hbb
      exact hU_core c u hcc hcpow hu
    let d : Fin 2 → ℝ := ![‖δu‖ / 2, -(‖δu‖ / 2)]
    have hdiag :
        (choiDiagUnitary δu)ᴴ * bondChoiDiff δu * choiDiagUnitary δu =
          Matrix.diagonal (fun i => (d i : ℂ)) := by
      have hD_core : ∀ (a b z : ℂ) (r : ℝ),
          starRingEnd ℂ a = a → a ^ 2 = (1 : ℂ) / 2 →
          starRingEnd ℂ b * z = (r : ℂ) → starRingEnd ℂ z * b = (r : ℂ) →
          (!![a * b, a * b; a, -a])ᴴ * !![0, z / 2; starRingEnd ℂ z / 2, 0] *
            !![a * b, a * b; a, -a] =
          Matrix.diagonal ![((r / 2 : ℝ) : ℂ), ((-(r / 2) : ℝ) : ℂ)] := by
        intro a b z r hca ha2 hbz hzb
        ext i j
        rw [Matrix.mul_apply, Fin.sum_univ_two]
        simp only [Matrix.mul_apply, Fin.sum_univ_two, Matrix.conjTranspose_apply,
          Complex.star_def]
        fin_cases i <;> fin_cases j <;>
          simp [hca] <;>
          ring_nf <;>
          simp only [ha2] <;>
          first
          | linear_combination (1 / 4 : ℂ) * hbz + (1 / 4 : ℂ) * hzb
          | linear_combination -(1 / 4 : ℂ) * hbz - (1 / 4 : ℂ) * hzb
          | linear_combination (1 / 4 : ℂ) * hbz - (1 / 4 : ℂ) * hzb
          | linear_combination -(1 / 4 : ℂ) * hbz + (1 / 4 : ℂ) * hzb
      have hd_eq :
          (fun i : Fin 2 => (d i : ℂ)) =
            ![((‖δu‖ / 2 : ℝ) : ℂ), ((-(‖δu‖ / 2) : ℝ) : ℂ)] := by
        funext i; fin_cases i <;> simp [d]
      rw [hd_eq]
      exact hD_core c u δu ‖δu‖ hcc hcpow hgu hgu'
    have hinv := hermitianTraceNorm_conj_unitary
      (isHermitian_bondChoiDiff δu) (choiDiagUnitary δu) hU
    have hnorm :
        hermitianTraceNorm (bondChoiDiff δu) (isHermitian_bondChoiDiff δu) =
          ∑ i : Fin 2, |d i| := by
      rw [← hinv]
      simpa [hdiag] using hermitianTraceNorm_diagonal d
    rw [hnorm, Fin.sum_univ_two]
    have hpos : 0 ≤ ‖δu‖ / 2 := by positivity
    simp [d, abs_neg, abs_of_nonneg hpos]

/-! ### Part 2b & 2c: Finite-Spectrum Gibbs Derivatives and FDT `O(L⁻¹)` Law (Eq. 8) -/

/-- Canonical partition function `Z(β) = ∑_k e^{-β E_k}` over a finite spectrum. -/
noncomputable def gibbsZ {d : ℕ} (E : Fin d → ℝ) (β : ℝ) : ℝ :=
  ∑ k : Fin d, Real.exp (-(β * E k))

lemma gibbsZ_pos {d : ℕ} (hd : 0 < d) (E : Fin d → ℝ) (β : ℝ) :
    0 < gibbsZ E β := by
  unfold gibbsZ
  have hne : (Finset.univ : Finset (Fin d)).Nonempty :=
    ⟨⟨0, hd⟩, Finset.mem_univ _⟩
  exact Finset.sum_pos (fun k _ => Real.exp_pos _) hne

/-- Equilibrium energy `E_eq(β) = Z(β)⁻¹ ∑_k E_k e^{-β E_k}`. -/
noncomputable def gibbsEnergy {d : ℕ} (E : Fin d → ℝ) (β : ℝ) : ℝ :=
  (∑ k : Fin d, E k * Real.exp (-(β * E k))) / gibbsZ E β

/-- Energy variance `Var_β(H) = ⟨H²⟩_β - ⟨H⟩_β²`. -/
noncomputable def gibbsVar {d : ℕ} (E : Fin d → ℝ) (β : ℝ) : ℝ :=
  (∑ k : Fin d, E k ^ 2 * Real.exp (-(β * E k))) / gibbsZ E β -
    gibbsEnergy E β ^ 2

/-- Complex thermal expectation `⟨O⟩_β = Z(β)⁻¹ ∑_k O_k e^{-β E_k}` (for non-Hermitian `O`). -/
noncomputable def gibbsExpectC {d : ℕ} (E : Fin d → ℝ) (O : Fin d → ℂ) (β : ℝ) : ℂ :=
  (∑ k : Fin d, O k * ((Real.exp (-(β * E k)) : ℝ) : ℂ)) / (gibbsZ E β : ℂ)

/-- Non-Hermitian energy covariance `Cov_β(O, H) = ⟨O H⟩_β - ⟨O⟩_β ⟨H⟩_β`. -/
noncomputable def gibbsCovC {d : ℕ} (E : Fin d → ℝ) (O : Fin d → ℂ) (β : ℝ) : ℂ :=
  (∑ k : Fin d, O k * (E k : ℂ) * ((Real.exp (-(β * E k)) : ℝ) : ℂ)) / (gibbsZ E β : ℂ) -
    gibbsExpectC E O β * (gibbsEnergy E β : ℂ)

private lemma hasDerivAt_exp_neg_mul (e β : ℝ) :
    HasDerivAt (fun x : ℝ => Real.exp (-(x * e))) (-(e * Real.exp (-(β * e)))) β := by
  have h1 : HasDerivAt (fun x : ℝ => -(x * e)) (-e) β := by
    simpa using ((hasDerivAt_id β).mul_const e).fun_neg
  simpa [mul_comm] using h1.exp

private lemma hasDerivAt_gibbsZ {d : ℕ} (E : Fin d → ℝ) (β : ℝ) :
    HasDerivAt (gibbsZ E) (-(∑ k : Fin d, E k * Real.exp (-(β * E k)))) β := by
  unfold gibbsZ
  have h := HasDerivAt.fun_sum (u := Finset.univ)
    (fun k _ => hasDerivAt_exp_neg_mul (E k) β)
  simpa [Finset.sum_neg_distrib] using h

/-- Part 2b (real): `d/dβ E_eq(β) = -Var_β(H)` on any finite non-empty spectrum. -/
theorem gibbsEnergy_hasDerivAt {d : ℕ} (hd : 0 < d) (E : Fin d → ℝ) (β : ℝ) :
    HasDerivAt (gibbsEnergy E) (-gibbsVar E β) β := by
  have hZpos : gibbsZ E β ≠ 0 := ne_of_gt (gibbsZ_pos hd E β)
  have hnum :
      HasDerivAt (fun x : ℝ => ∑ k : Fin d, E k * Real.exp (-(x * E k)))
        (-(∑ k : Fin d, E k ^ 2 * Real.exp (-(β * E k)))) β := by
    have h := HasDerivAt.fun_sum (u := Finset.univ)
      (fun k _ => (hasDerivAt_exp_neg_mul (E k) β).const_mul (E k))
    convert h using 1
    rw [← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl (fun k _ => by ring)
  have hinv := (hasDerivAt_inv hZpos).comp β (hasDerivAt_gibbsZ E β)
  have hprod := hnum.mul hinv
  have heq : (fun x : ℝ => (∑ k : Fin d, E k * Real.exp (-(x * E k))) * (gibbsZ E x)⁻¹) =
      gibbsEnergy E := by
    funext x; simp [gibbsEnergy, div_eq_mul_inv]
  rw [← heq]
  refine hprod.congr_deriv ?_
  unfold gibbsVar gibbsEnergy
  simp only [Function.comp_apply]
  field_simp [hZpos]
  have hflip : ∀ x : Fin d, E x * β = β * E x := fun x => mul_comm _ _
  simp only [hflip]
  ring

/-- Part 2b (complex, non-Hermitian): `d/dβ ⟨O⟩_β = -Cov_β(O, H)` on any finite non-empty spectrum. -/
theorem gibbsExpectC_hasDerivAt {d : ℕ} (hd : 0 < d) (E : Fin d → ℝ) (O : Fin d → ℂ) (β : ℝ) :
    HasDerivAt (gibbsExpectC E O) (-gibbsCovC E O β) β := by
  have hZpos : gibbsZ E β ≠ 0 := ne_of_gt (gibbsZ_pos hd E β)
  have hZposC : (gibbsZ E β : ℂ) ≠ 0 := by exact_mod_cast hZpos
  have hexpC : ∀ k : Fin d,
      HasDerivAt (fun x : ℝ => ((Real.exp (-(x * E k)) : ℝ) : ℂ))
        ((-(E k * Real.exp (-(β * E k))) : ℝ) : ℂ) β :=
    fun k => (hasDerivAt_exp_neg_mul (E k) β).ofReal_comp
  have hnum :
      HasDerivAt (fun x : ℝ => ∑ k : Fin d, O k * ((Real.exp (-(x * E k)) : ℝ) : ℂ))
        (-(∑ k : Fin d, O k * (E k : ℂ) * ((Real.exp (-(β * E k)) : ℝ) : ℂ))) β := by
    have h := HasDerivAt.fun_sum (u := Finset.univ)
      (fun k _ => (hexpC k).const_mul (O k))
    convert h using 1
    rw [← Finset.sum_neg_distrib]
    exact Finset.sum_congr rfl (fun k _ => by push_cast; ring)
  have hinvR := (hasDerivAt_inv hZpos).comp β (hasDerivAt_gibbsZ E β)
  have hinvC := hinvR.ofReal_comp
  have hprod := hnum.mul hinvC
  have heq : (fun x : ℝ =>
      (∑ k : Fin d, O k * ((Real.exp (-(x * E k)) : ℝ) : ℂ)) * (((gibbsZ E x)⁻¹ : ℝ) : ℂ)) =
      gibbsExpectC E O := by
    funext x
    simp [gibbsExpectC, div_eq_mul_inv]
  rw [← heq]
  refine hprod.congr_deriv ?_
  unfold gibbsCovC gibbsExpectC gibbsEnergy
  simp only [Function.comp_apply]
  push_cast
  field_simp [hZposC]
  have hflip : ∀ x : Fin d, (E x : ℂ) * (β : ℂ) = (β : ℂ) * (E x : ℂ) := fun x => mul_comm _ _
  simp only [hflip]
  ring

/-- Part 2c (Eq. 8): Exact linear-response FDT formula and `K(β) / L` rewriting,
given explicit non-degeneracy `Var_β(H) ≠ 0`, `ΔE ≥ 0`, and `L > 0`. -/
theorem fdt_linear_response_scaling {d : ℕ} (E : Fin d → ℝ) (O : Fin d → ℂ)
    (β ΔE : ℝ) (L : ℕ)
    (hΔE : 0 ≤ ΔE)
    (hvar : 0 < gibbsVar E β)
    (hL : 0 < L) :
    let δβ : ℝ := -ΔE / gibbsVar E β
    let δO : ℂ := -(δβ : ℂ) * gibbsCovC E O β
    let Alin : ℝ := (1 / 2 : ℝ) * ‖δO‖
    let K : ℝ := ((L : ℝ) * ΔE / 2) * ‖gibbsCovC E O β‖ / gibbsVar E β
    Alin = (ΔE / 2) * (‖gibbsCovC E O β‖ / gibbsVar E β) ∧ Alin = K / (L : ℝ) := by
  intro δβ δO Alin K
  have hLne : (L : ℝ) ≠ 0 := by exact_mod_cast Nat.ne_of_gt hL
  have hvarne : gibbsVar E β ≠ 0 := ne_of_gt hvar
  have hnonneg : 0 ≤ ΔE / gibbsVar E β := div_nonneg hΔE (le_of_lt hvar)
  have hAlin : Alin = (ΔE / 2) * (‖gibbsCovC E O β‖ / gibbsVar E β) := by
    simp only [Alin, δO, δβ, norm_mul, norm_neg, Complex.norm_real, Real.norm_eq_abs]
    rw [show -ΔE / gibbsVar E β = -(ΔE / gibbsVar E β) by ring, abs_neg, abs_of_nonneg hnonneg]
    ring
  refine ⟨hAlin, ?_⟩
  rw [hAlin]
  simp only [K]
  field_simp [hLne, hvarne]

end MathFormalizer.Paper3.Theorem1

#print axioms MathFormalizer.Paper3.Theorem1.unitary_preserves_scalar_id
#print axioms MathFormalizer.Paper3.Theorem1.spin_flip_shielding_single_site
#print axioms MathFormalizer.Paper3.Theorem1.bondChoiDiff_trace_dist
#print axioms MathFormalizer.Paper3.Theorem1.gibbsEnergy_hasDerivAt
#print axioms MathFormalizer.Paper3.Theorem1.gibbsExpectC_hasDerivAt
#print axioms MathFormalizer.Paper3.Theorem1.fdt_linear_response_scaling
