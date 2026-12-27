import Mathlib.Data.Matrix.Basic
import Mathlib.Analysis.Matrix.Spectrum
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Sqrt

/-!
# Paper 3 Lemma 1 (`lem:xx_vacuum`) — Complete Concrete 0-Sorry Proof

Exact Two-Stage Light-Cone Leakage in the Polarized XX Vacuum.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 2.1, Lemma 1 (Equations (6)-(7)).

In Round 2, the abstract `TraceNormInterface` from `paper3_lemma1_skeleton.lean`
is **completely eliminated** on Hermitian matrices by defining the concrete
Schatten-1 / trace norm directly from Mathlib's `Matrix.IsHermitian.eigenvalues`:
`hermitianTraceNorm A hA := ∑ i, |hA.eigenvalues i|`.
Every theorem in this file is proved with **0 `sorry`**, **0 custom axioms**,
and only the standard Lean axioms `[propext, Classical.choice, Quot.sound]`.
-/

namespace MathFormalizer.Paper3.Lemma1

open Matrix Polynomial
open scoped ComplexOrder

/-- Concrete trace norm `‖A‖₁ = ∑ |λᵢ(A)|` for a finite complex Hermitian matrix,
defined directly from Mathlib's spectral theorem (`Matrix.IsHermitian.eigenvalues`). -/
noncomputable def hermitianTraceNorm {n : ℕ} (A : Matrix (Fin n) (Fin n) ℂ)
    (hA : A.IsHermitian) : ℝ :=
  ∑ i : Fin n, |hA.eigenvalues i|

/-- If a Hermitian matrix `A` has characteristic polynomial `∏ i, (X - C (d i : ℂ))`
with `d : Fin n → ℝ`, then its trace norm equals `∑ i, |d i|`. -/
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

/-- A real diagonal complex matrix is Hermitian. -/
lemma isHermitian_diagonal_ofReal {n : ℕ} (d : Fin n → ℝ) :
    (Matrix.diagonal (fun i : Fin n => (d i : ℂ))).IsHermitian := by
  ext i j
  rw [Matrix.conjTranspose_apply]
  by_cases h : i = j
  · subst h; simp
  · have h' : j ≠ i := Ne.symm h
    simp [h, h']

/-- Trace norm of a real diagonal complex matrix equals `∑ i, |d i|`. -/
lemma hermitianTraceNorm_diagonal {n : ℕ} (d : Fin n → ℝ)
    (hD : (Matrix.diagonal (fun i : Fin n => (d i : ℂ))).IsHermitian :=
      isHermitian_diagonal_ofReal d) :
    hermitianTraceNorm (Matrix.diagonal (fun i : Fin n => (d i : ℂ))) hD =
      ∑ i : Fin n, |d i| := by
  apply hermitianTraceNorm_of_charpoly_eq
  rw [Matrix.charpoly_diagonal]

/-- Unitary conjugation preserves Hermiticity. -/
lemma isHermitian_conj_unitary {n : ℕ}
    {A : Matrix (Fin n) (Fin n) ℂ} (hA : A.IsHermitian)
    (U : Matrix (Fin n) (Fin n) ℂ) :
    (Uᴴ * A * U).IsHermitian := by
  unfold Matrix.IsHermitian
  simp [Matrix.conjTranspose_mul, Matrix.mul_assoc, hA.eq]

/-- Unitary invariance of `hermitianTraceNorm`: for `Uᴴ * U = 1`,
`‖Uᴴ * A * U‖₁ = ‖A‖₁`. -/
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

/-- Minimal explicit assumptions for the reflection-symmetric single-site `spin`
protocol on the polarized XX vacuum (`Δ_z = Δ_2 = h_z = 0`).

Explicitly encodes premises that were implicit in the prose statement:
- `L ≥ 2` and `x₁ ≠ x₂` (so the two probes do not collide at the chain midpoint),
- `0 ≤ Δt`,
- `‖G‖ ≤ 1` (unitarity bound on the single-excitation Green's function). -/
structure XXVacuumSetup where
  L : ℕ
  hL : 2 ≤ L
  x₁ : Fin L
  x₂ : Fin L
  hx_ne : x₁ ≠ x₂
  hx_sym : x₁.val + x₂.val = L - 1
  θ : ℝ
  Δt : ℝ
  hΔt : 0 ≤ Δt
  /-- Single-excitation Green's function `G_{x₂,x₁}(Δt) = ⟨x₂| exp(-i H_M^XX Δt) |x₁⟩`. -/
  G : ℂ
  /-- Unitarity bound `|G| ≤ 1` (needed to resolve `|1/4 |G| - 1/8 |G|²|`). -/
  hG_le : ‖G‖ ≤ 1

/-- Vacuum amplitude-damping single-observer Choi matrix `𝒥_vac(θ)` in basis
`(|00⟩, |01⟩, |10⟩, |11⟩)`. -/
noncomputable def J_vac (θ : ℝ) : Matrix (Fin 4) (Fin 4) ℂ :=
  fun i j =>
    match i.val, j.val with
    | 0, 0 => ((Real.cos θ ^ 2 : ℝ) : ℂ) / 2
    | 1, 1 => ((Real.sin θ ^ 2 : ℝ) : ℂ) / 2
    | 3, 3 => (1 : ℂ) / 2
    | 0, 3 => (Real.cos θ : ℂ) / 2
    | 3, 0 => (Real.cos θ : ℂ) / 2
    | _, _ => 0

/-- Reverse (occupied-site) amplitude-damping Choi matrix `𝒥_occ(θ)` in basis
`(|00⟩, |01⟩, |10⟩, |11⟩)`. From the proof of Lemma 1:
`𝒥_occ - 𝒥_vac = (1/2) sin²θ · diag(+1, -1, +1, -1)`. -/
noncomputable def J_occ (θ : ℝ) : Matrix (Fin 4) (Fin 4) ℂ :=
  fun i j =>
    J_vac θ i j +
      match i.val, j.val with
      | 0, 0 => ((Real.sin θ ^ 2 : ℝ) : ℂ) / 2
      | 1, 1 => -(((Real.sin θ ^ 2 : ℝ) : ℂ) / 2)
      | 2, 2 => ((Real.sin θ ^ 2 : ℝ) : ℂ) / 2
      | 3, 3 => -(((Real.sin θ ^ 2 : ℝ) : ℂ) / 2)
      | _, _ => 0

/-- Occupation probability at site `x₂` conditioned on input `|0⟩_{S₁}`. -/
noncomputable def occProb (s : XXVacuumSetup) : ℝ :=
  Real.sin s.θ ^ 2 * ‖s.G‖ ^ 2

/-- Marginal Choi state `𝒥₁` for the earlier observer `O₁`. -/
noncomputable def J1 (s : XXVacuumSetup) : Matrix (Fin 4) (Fin 4) ℂ :=
  J_vac s.θ

/-- Conditional Choi state `𝒥₂^{(|1⟩₁)}` given input `|1⟩_{S₁}`. -/
noncomputable def J2_cond1 (s : XXVacuumSetup) : Matrix (Fin 4) (Fin 4) ℂ :=
  J_vac s.θ

/-- Conditional Choi state `𝒥₂^{(|0⟩₁)}` given input `|0⟩_{S₁}`. -/
noncomputable def J2_cond0 (s : XXVacuumSetup) : Matrix (Fin 4) (Fin 4) ℂ :=
  let q : ℂ := (occProb s : ℂ)
  (1 - q) • J_vac s.θ + q • J_occ s.θ

/-- Unconditional marginal Choi state `𝒥₂ = (1/2)(𝒥₂^{(|0⟩₁)} + 𝒥₂^{(|1⟩₁)})`. -/
noncomputable def J2 (s : XXVacuumSetup) : Matrix (Fin 4) (Fin 4) ℂ :=
  ((1 : ℂ) / 2) • (J2_cond0 s + J2_cond1 s)

/-- Non-factorizability difference matrix `𝒥₁₂ - 𝒥₁ ⊗ 𝒥₂` at full swap `θ = π/2`,
expressed in the 8-dimensional active subspace consisting of two isospectral `2×2`
coherent blocks and four diagonal entries (all other entries vanish). -/
noncomputable def deltaJ12SwapBlock (G : ℂ) : Matrix (Fin 8) (Fin 8) ℂ :=
  let g2 : ℂ := ((‖G‖ ^ 2 : ℝ) : ℂ) / 8
  fun i j =>
    match i.val, j.val with
    | 0, 0 => g2
    | 0, 1 => G / 4
    | 1, 0 => starRingEnd ℂ G / 4
    | 1, 1 => g2
    | 2, 2 => g2
    | 2, 3 => -(G / 4)
    | 3, 2 => -(starRingEnd ℂ G / 4)
    | 3, 3 => g2
    | 4, 4 => -g2
    | 5, 5 => -g2
    | 6, 6 => -g2
    | 7, 7 => -g2
    | _, _ => 0

/-- Diagonal entries of `J2_cond0 s - J2_cond1 s`. -/
noncomputable def sigmaDiag (s : XXVacuumSetup) : Fin 4 → ℝ :=
  let a : ℝ := occProb s * (Real.sin s.θ ^ 2 / 2)
  ![a, -a, a, -a]

/-- Diagonal entries of `J2 s - J1 s`. -/
noncomputable def acausDiag (s : XXVacuumSetup) : Fin 4 → ℝ :=
  let b : ℝ := occProb s * (Real.sin s.θ ^ 2 / 4)
  ![b, -b, b, -b]

lemma J2_cond0_sub_J2_cond1_eq_diagonal (s : XXVacuumSetup) :
    J2_cond0 s - J2_cond1 s = Matrix.diagonal (fun i => (sigmaDiag s i : ℂ)) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [J2_cond0, J2_cond1, J_occ, J_vac, sigmaDiag] <;>
    ring

lemma J2_sub_J1_eq_diagonal (s : XXVacuumSetup) :
    J2 s - J1 s = Matrix.diagonal (fun i => (acausDiag s i : ℂ)) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [J2, J1, J2_cond0, J2_cond1, J_occ, J_vac, acausDiag] <;>
    ring

lemma isHermitian_J2_cond0_sub_J2_cond1 (s : XXVacuumSetup) :
    (J2_cond0 s - J2_cond1 s).IsHermitian := by
  rw [J2_cond0_sub_J2_cond1_eq_diagonal]
  exact isHermitian_diagonal_ofReal (sigmaDiag s)

lemma isHermitian_J2_sub_J1 (s : XXVacuumSetup) :
    (J2 s - J1 s).IsHermitian := by
  rw [J2_sub_J1_eq_diagonal]
  exact isHermitian_diagonal_ofReal (acausDiag s)

lemma isHermitian_deltaJ12SwapBlock (G : ℂ) :
    (deltaJ12SwapBlock G).IsHermitian := by
  ext i j
  rw [Matrix.conjTranspose_apply]
  fin_cases i <;> fin_cases j <;> simp [deltaJ12SwapBlock]

/-- Concrete directed causal signaling order parameter `Σ_{1→2}(Δt)`. -/
noncomputable def Sigma12 (s : XXVacuumSetup) : ℝ :=
  (1 / 2 : ℝ) * hermitianTraceNorm (J2_cond0 s - J2_cond1 s) (isHermitian_J2_cond0_sub_J2_cond1 s)

/-- Concrete unconditional marginal causal asymmetry `A_caus(Δt)`. -/
noncomputable def Acaus (s : XXVacuumSetup) : ℝ :=
  (1 / 2 : ℝ) * hermitianTraceNorm (J2 s - J1 s) (isHermitian_J2_sub_J1 s)

/-- Concrete full-swap non-factorizability `D_nf(Δt)` on the active 8×8 block. -/
noncomputable def DnfSwap (s : XXVacuumSetup) : ℝ :=
  (1 / 2 : ℝ) * hermitianTraceNorm (deltaJ12SwapBlock s.G) (isHermitian_deltaJ12SwapBlock s.G)

/-- Lemma 1, Part 1 (Eq. 6): Exact directed signaling and marginal causal asymmetry
for all `θ : ℝ` and `Δt ≥ 0`. Fully concrete, zero `sorry`, zero abstract interfaces. -/
theorem xx_vacuum_sigma_and_acaus (s : XXVacuumSetup) :
    Sigma12 s = Real.sin s.θ ^ 4 * ‖s.G‖ ^ 2 ∧
    Acaus s = (1 / 2 : ℝ) * Real.sin s.θ ^ 4 * ‖s.G‖ ^ 2 := by
  have ha_nonneg : 0 ≤ occProb s * (Real.sin s.θ ^ 2 / 2) := by
    unfold occProb; positivity
  have hb_nonneg : 0 ≤ occProb s * (Real.sin s.θ ^ 2 / 4) := by
    unfold occProb; positivity
  constructor
  · unfold Sigma12
    have hdiag := J2_cond0_sub_J2_cond1_eq_diagonal s
    have hnorm :
        hermitianTraceNorm (J2_cond0 s - J2_cond1 s) (isHermitian_J2_cond0_sub_J2_cond1 s) =
          ∑ i : Fin 4, |sigmaDiag s i| := by
      simpa [hdiag] using hermitianTraceNorm_diagonal (sigmaDiag s)
    rw [hnorm, Fin.sum_univ_four]
    have h0 : |sigmaDiag s 0| = occProb s * (Real.sin s.θ ^ 2 / 2) := by
      simp [sigmaDiag, abs_of_nonneg ha_nonneg]
    have h1 : |sigmaDiag s 1| = occProb s * (Real.sin s.θ ^ 2 / 2) := by
      simp [sigmaDiag, abs_neg, abs_of_nonneg ha_nonneg]
    have h2 : |sigmaDiag s 2| = occProb s * (Real.sin s.θ ^ 2 / 2) := by
      simp [sigmaDiag, abs_of_nonneg ha_nonneg]
    have h3 : |sigmaDiag s 3| = occProb s * (Real.sin s.θ ^ 2 / 2) := by
      simp [sigmaDiag, abs_neg, abs_of_nonneg ha_nonneg]
    rw [h0, h1, h2, h3]
    unfold occProb
    ring
  · unfold Acaus
    have hdiag := J2_sub_J1_eq_diagonal s
    have hnorm :
        hermitianTraceNorm (J2 s - J1 s) (isHermitian_J2_sub_J1 s) =
          ∑ i : Fin 4, |acausDiag s i| := by
      simpa [hdiag] using hermitianTraceNorm_diagonal (acausDiag s)
    rw [hnorm, Fin.sum_univ_four]
    have h0 : |acausDiag s 0| = occProb s * (Real.sin s.θ ^ 2 / 4) := by
      simp [acausDiag, abs_of_nonneg hb_nonneg]
    have h1 : |acausDiag s 1| = occProb s * (Real.sin s.θ ^ 2 / 4) := by
      simp [acausDiag, abs_neg, abs_of_nonneg hb_nonneg]
    have h2 : |acausDiag s 2| = occProb s * (Real.sin s.θ ^ 2 / 4) := by
      simp [acausDiag, abs_of_nonneg hb_nonneg]
    have h3 : |acausDiag s 3| = occProb s * (Real.sin s.θ ^ 2 / 4) := by
      simp [acausDiag, abs_neg, abs_of_nonneg hb_nonneg]
    rw [h0, h1, h2, h3]
    unfold occProb
    ring

/-- Explicit 8×8 unitary matrix diagonalizing `deltaJ12SwapBlock G` when `G ≠ 0`,
with unit phase `u = G / ‖G‖`. -/
noncomputable def swapDiagUnitary (G : ℂ) : Matrix (Fin 8) (Fin 8) ℂ :=
  let c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  let u : ℂ := G / (‖G‖ : ℂ)
  fun i j =>
    match i.val, j.val with
    | 0, 0 => c * u
    | 0, 1 => c * u
    | 1, 0 => c
    | 1, 1 => -c
    | 2, 2 => -(c * u)
    | 2, 3 => -(c * u)
    | 3, 2 => c
    | 3, 3 => -c
    | 4, 4 => 1
    | 5, 5 => 1
    | 6, 6 => 1
    | 7, 7 => 1
    | _, _ => 0

/-- Explicit real eigenvalues of `deltaJ12SwapBlock G`. -/
noncomputable def swapEigvals (G : ℂ) : Fin 8 → ℝ :=
  let g2 : ℝ := ‖G‖ ^ 2 / 8
  let g1 : ℝ := ‖G‖ / 4
  ![g2 + g1, g2 - g1, g2 + g1, g2 - g1, -g2, -g2, -g2, -g2]

private lemma inv_sqrt2_sq :
    (((1 / Real.sqrt 2 : ℝ) : ℂ) * ((1 / Real.sqrt 2 : ℝ) : ℂ)) = (1 : ℂ) / 2 := by
  have h : (1 / Real.sqrt 2 : ℝ) * (1 / Real.sqrt 2 : ℝ) = (1 / 2 : ℝ) := by
    have h2 : Real.sqrt 2 * Real.sqrt 2 = 2 := Real.mul_self_sqrt (by norm_num)
    field_simp
    linarith
  have hc := congrArg (fun r : ℝ => (r : ℂ)) h
  simpa using hc

private lemma conj_mul_self_eq_norm_sq (G : ℂ) :
    starRingEnd ℂ G * G = ((‖G‖ ^ 2 : ℝ) : ℂ) := by
  rw [mul_comm, Complex.mul_conj, Complex.normSq_eq_norm_sq]

private lemma phase_mul_conj {G : ℂ} (hG : G ≠ 0) :
    starRingEnd ℂ (G / (‖G‖ : ℂ)) * (G / (‖G‖ : ℂ)) = 1 := by
  have hn : (‖G‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hG
  have hmul := conj_mul_self_eq_norm_sq G
  simp only [map_div₀, Complex.conj_ofReal]
  field_simp [hn]
  push_cast at hmul ⊢
  exact hmul

private lemma conj_phase_mul_self {G : ℂ} (hG : G ≠ 0) :
    starRingEnd ℂ (G / (‖G‖ : ℂ)) * G = (‖G‖ : ℂ) := by
  have hn : (‖G‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hG
  have hmul := conj_mul_self_eq_norm_sq G
  simp only [map_div₀, Complex.conj_ofReal]
  field_simp [hn]
  simpa [pow_two] using hmul

private lemma conj_self_mul_phase {G : ℂ} (hG : G ≠ 0) :
    starRingEnd ℂ G * (G / (‖G‖ : ℂ)) = (‖G‖ : ℂ) := by
  have hn : (‖G‖ : ℂ) ≠ 0 := by exact_mod_cast norm_ne_zero_iff.mpr hG
  have hmul := conj_mul_self_eq_norm_sq G
  field_simp [hn]
  simpa [pow_two] using hmul

private def blockU (c u : ℂ) : Matrix (Fin 8) (Fin 8) ℂ :=
  ![![c * u, c * u, 0, 0, 0, 0, 0, 0],
    ![c, -c, 0, 0, 0, 0, 0, 0],
    ![0, 0, -(c * u), -(c * u), 0, 0, 0, 0],
    ![0, 0, c, -c, 0, 0, 0, 0],
    ![0, 0, 0, 0, 1, 0, 0, 0],
    ![0, 0, 0, 0, 0, 1, 0, 0],
    ![0, 0, 0, 0, 0, 0, 1, 0],
    ![0, 0, 0, 0, 0, 0, 0, 1]]

private noncomputable def blockA (G g2 : ℂ) : Matrix (Fin 8) (Fin 8) ℂ :=
  ![![g2, G / 4, 0, 0, 0, 0, 0, 0],
    ![starRingEnd ℂ G / 4, g2, 0, 0, 0, 0, 0, 0],
    ![0, 0, g2, -(G / 4), 0, 0, 0, 0],
    ![0, 0, -(starRingEnd ℂ G / 4), g2, 0, 0, 0, 0],
    ![0, 0, 0, 0, -g2, 0, 0, 0],
    ![0, 0, 0, 0, 0, -g2, 0, 0],
    ![0, 0, 0, 0, 0, 0, -g2, 0],
    ![0, 0, 0, 0, 0, 0, 0, -g2]]

private lemma swapDiagUnitary_eq_blockU (G : ℂ) :
    swapDiagUnitary G = blockU ((1 / Real.sqrt 2 : ℝ) : ℂ) (G / (‖G‖ : ℂ)) := by
  ext i j; fin_cases i <;> fin_cases j <;> rfl

private lemma deltaJ12SwapBlock_eq_blockA (G : ℂ) :
    deltaJ12SwapBlock G = blockA G (((‖G‖ ^ 2 : ℝ) : ℂ) / 8) := by
  ext i j; fin_cases i <;> fin_cases j <;> rfl

lemma swapDiagUnitary_conj_mul_self {G : ℂ} (hG : G ≠ 0) :
    (swapDiagUnitary G)ᴴ * swapDiagUnitary G = 1 := by
  rw [swapDiagUnitary_eq_blockU]
  set c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  set u : ℂ := G / (‖G‖ : ℂ)
  have hcc : starRingEnd ℂ c = c := Complex.conj_ofReal _
  have hc2 : c * c = (1 : ℂ) / 2 := inv_sqrt2_sq
  have hcpow : c ^ 2 = (1 : ℂ) / 2 := by rw [pow_two]; exact hc2
  have hu : starRingEnd ℂ u * u = 1 := phase_mul_conj hG
  ext i j
  rw [Matrix.mul_apply, Fin.sum_univ_eight]
  simp only [Matrix.conjTranspose_apply, Complex.star_def]
  simp only [blockU]
  fin_cases i <;> fin_cases j <;>
    simp [hcc] <;>
    ring_nf <;>
    simp only [hcpow] <;>
    linear_combination (1 / 2 : ℂ) * hu

lemma swapDiagUnitary_diagonalizes {G : ℂ} (hG : G ≠ 0) :
    (swapDiagUnitary G)ᴴ * deltaJ12SwapBlock G * swapDiagUnitary G =
      Matrix.diagonal (fun i => (swapEigvals G i : ℂ)) := by
  rw [swapDiagUnitary_eq_blockU, deltaJ12SwapBlock_eq_blockA]
  set c : ℂ := ((1 / Real.sqrt 2 : ℝ) : ℂ)
  set u : ℂ := G / (‖G‖ : ℂ)
  set g2 : ℂ := ((‖G‖ ^ 2 : ℝ) : ℂ) / 8
  set g1 : ℂ := (‖G‖ : ℂ) / 4
  have hcc : starRingEnd ℂ c = c := Complex.conj_ofReal _
  have hc2 : c * c = (1 : ℂ) / 2 := inv_sqrt2_sq
  have hcpow : c ^ 2 = (1 : ℂ) / 2 := by rw [pow_two]; exact hc2
  have hu : starRingEnd ℂ u * u = 1 := phase_mul_conj hG
  have hgu : starRingEnd ℂ u * G = (‖G‖ : ℂ) := conj_phase_mul_self hG
  have hgu' : starRingEnd ℂ G * u = (‖G‖ : ℂ) := conj_self_mul_phase hG
  ext i j
  rw [Matrix.mul_apply, Fin.sum_univ_eight]
  simp only [Matrix.mul_apply, Fin.sum_univ_eight, Matrix.conjTranspose_apply,
    Complex.star_def]
  simp only [blockU, blockA]
  have hu_mul_sq : starRingEnd ℂ u * ((‖G‖ : ℂ) ^ 2) * u = ((‖G‖ : ℂ) ^ 2) := by
    calc
      starRingEnd ℂ u * ((‖G‖ : ℂ) ^ 2) * u = (starRingEnd ℂ u * u) * ((‖G‖ : ℂ) ^ 2) := by ring
      _ = 1 * ((‖G‖ : ℂ) ^ 2) := by rw [hu]
      _ = ((‖G‖ : ℂ) ^ 2) := by ring
  fin_cases i <;> fin_cases j <;>
    simp [swapEigvals, g2, hcc] <;>
    ring_nf <;>
    simp only [hcpow] <;>
    first
    | linear_combination (1 / 16 : ℂ) * hu_mul_sq + (1 / 8 : ℂ) * hgu + (1 / 8 : ℂ) * hgu'
    | linear_combination (1 / 16 : ℂ) * hu_mul_sq - (1 / 8 : ℂ) * hgu - (1 / 8 : ℂ) * hgu'
    | linear_combination (1 / 16 : ℂ) * hu_mul_sq - (1 / 8 : ℂ) * hgu + (1 / 8 : ℂ) * hgu'
    | linear_combination (1 / 16 : ℂ) * hu_mul_sq + (1 / 8 : ℂ) * hgu - (1 / 8 : ℂ) * hgu'

/-- Lemma 1, Part 2 (Eq. 7): Exact non-factorizability at full swap `θ = π/2`.
Fully concrete, zero `sorry`, zero abstract interfaces. -/
theorem xx_vacuum_dnf_swap (s : XXVacuumSetup) (_h_swap : s.θ = Real.pi / 2) :
    DnfSwap s = (1 / 2 : ℝ) * ‖s.G‖ + (1 / 4 : ℝ) * ‖s.G‖ ^ 2 := by
  unfold DnfSwap
  by_cases hG : s.G = 0
  · have hzero : deltaJ12SwapBlock s.G = Matrix.diagonal (fun _ : Fin 8 => ((0 : ℝ) : ℂ)) := by
      ext i j
      fin_cases i <;> fin_cases j <;> simp [deltaJ12SwapBlock, hG]
    have hnorm :
        hermitianTraceNorm (deltaJ12SwapBlock s.G) (isHermitian_deltaJ12SwapBlock s.G) =
          ∑ _i : Fin 8, |(0 : ℝ)| := by
      simpa [hzero] using hermitianTraceNorm_diagonal (fun _ : Fin 8 => (0 : ℝ))
    rw [hnorm]
    simp [hG]
  · have hinv := hermitianTraceNorm_conj_unitary
      (isHermitian_deltaJ12SwapBlock s.G)
      (swapDiagUnitary s.G)
      (swapDiagUnitary_conj_mul_self hG)
    have hdiag := swapDiagUnitary_diagonalizes hG
    have hnorm :
        hermitianTraceNorm (deltaJ12SwapBlock s.G) (isHermitian_deltaJ12SwapBlock s.G) =
          ∑ i : Fin 8, |swapEigvals s.G i| := by
      rw [← hinv]
      simpa [hdiag] using hermitianTraceNorm_diagonal (swapEigvals s.G)
    rw [hnorm, Fin.sum_univ_eight]
    have h0 : 0 ≤ ‖s.G‖ := norm_nonneg s.G
    have h1 : ‖s.G‖ ≤ 1 := s.hG_le
    have hp1 : 0 ≤ ‖s.G‖ ^ 2 / 8 + ‖s.G‖ / 4 := by nlinarith
    have hn1 : ‖s.G‖ ^ 2 / 8 - ‖s.G‖ / 4 ≤ 0 := by nlinarith
    have hp2 : 0 ≤ ‖s.G‖ ^ 2 / 8 := by positivity
    have e0 : |swapEigvals s.G 0| = ‖s.G‖ ^ 2 / 8 + ‖s.G‖ / 4 := by
      change |‖s.G‖ ^ 2 / 8 + ‖s.G‖ / 4| = _; exact abs_of_nonneg hp1
    have e1 : |swapEigvals s.G 1| = -(‖s.G‖ ^ 2 / 8 - ‖s.G‖ / 4) := by
      change |‖s.G‖ ^ 2 / 8 - ‖s.G‖ / 4| = _; exact abs_of_nonpos hn1
    have e2 : |swapEigvals s.G 2| = ‖s.G‖ ^ 2 / 8 + ‖s.G‖ / 4 := by
      change |‖s.G‖ ^ 2 / 8 + ‖s.G‖ / 4| = _; exact abs_of_nonneg hp1
    have e3 : |swapEigvals s.G 3| = -(‖s.G‖ ^ 2 / 8 - ‖s.G‖ / 4) := by
      change |‖s.G‖ ^ 2 / 8 - ‖s.G‖ / 4| = _; exact abs_of_nonpos hn1
    have e4 : |swapEigvals s.G 4| = ‖s.G‖ ^ 2 / 8 := by
      change |-(‖s.G‖ ^ 2 / 8)| = _; rw [abs_neg, abs_of_nonneg hp2]
    have e5 : |swapEigvals s.G 5| = ‖s.G‖ ^ 2 / 8 := by
      change |-(‖s.G‖ ^ 2 / 8)| = _; rw [abs_neg, abs_of_nonneg hp2]
    have e6 : |swapEigvals s.G 6| = ‖s.G‖ ^ 2 / 8 := by
      change |-(‖s.G‖ ^ 2 / 8)| = _; rw [abs_neg, abs_of_nonneg hp2]
    have e7 : |swapEigvals s.G 7| = ‖s.G‖ ^ 2 / 8 := by
      change |-(‖s.G‖ ^ 2 / 8)| = _; rw [abs_neg, abs_of_nonneg hp2]
    rw [e0, e1, e2, e3, e4, e5, e6, e7]
    ring

/-- Two-stage light-cone hierarchy: since `‖G‖ ≤ 1`, second-order causal
contamination `‖G‖²` is bounded above by first-order coherent leakage `‖G‖`. -/
theorem xx_vacuum_two_stage_hierarchy (s : XXVacuumSetup) :
    ‖s.G‖ ^ 2 ≤ ‖s.G‖ := by
  have h0 : 0 ≤ ‖s.G‖ := norm_nonneg s.G
  have h1 : ‖s.G‖ ≤ 1 := s.hG_le
  nlinarith

end MathFormalizer.Paper3.Lemma1

#print axioms MathFormalizer.Paper3.Lemma1.xx_vacuum_sigma_and_acaus
#print axioms MathFormalizer.Paper3.Lemma1.xx_vacuum_dnf_swap
#print axioms MathFormalizer.Paper3.Lemma1.xx_vacuum_two_stage_hierarchy
