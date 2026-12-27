import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

/-!
# Paper 3 Theorem 3 (`thm:remainder_translation`) — Concrete 0-Sorry Core

No-Signaling Translation, Spatial Threshold, Opposite `Z ↔ X` Basis Inversion,
and Extensive Communication Bill.
Reference: `shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`,
Section 4.3, Theorem 3 (lines 316–332).

Scope (strictly concrete, 0 `sorry`, 0 abstract interfaces, 0 custom axioms):
1. Part 1 (No-signaling averaging & convex witness preservation):
   - Completeness `∑ k, Π_k = 1` implies `∑ k, Tr(Π_k X) = Tr(X)` and `∑ k, Π_k X = X`.
   - Convex averaging preserves non-negativity of any linear witness `Tr(W ·) ≥ 0`.
2. Part 3a (Random-unitary / unital CPTP properties):
   - `randomUnitary w U 1 = 1` (unital) and `Tr(randomUnitary w U ρ) = Tr(ρ)` (trace-preserving).
3. Part 3b (Extensive classical communication bill in bits):
   - `0 ≤ shannonBits p`
   - `shannonBits p ≤ Real.log K / Real.log 2` (exact Gibbs/Jensen bound via `log x ≤ x - 1`)
   - For `K = 2 ^ L`: `shannonBits p ≤ (L : ℝ)`
   - Extensive density collapse: `c * L ≤ H ≤ L` implies `c ≤ H / L ∧ H / L ≤ 1`.
-/

namespace MathFormalizer.Paper3.Theorem3

open Matrix

/-! ### Part 1: Exact No-Signaling Averaging & Convex Witness Preservation -/

/-- Completeness of projective measurement operators implies `∑ k, Π_k * X = X`. -/
theorem no_signaling_sum_mul {K m : ℕ}
    (proj : Fin K → Matrix (Fin m) (Fin m) ℂ)
    (h_comp : ∑ k : Fin K, proj k = 1)
    (X : Matrix (Fin m) (Fin m) ℂ) :
    ∑ k : Fin K, proj k * X = X := by
  rw [← Matrix.sum_mul, h_comp, Matrix.one_mul]

/-- Exact no-signaling trace averaging: `∑ k, Tr(Π_k * X) = Tr(X)`. -/
theorem no_signaling_trace_avg {K m : ℕ}
    (proj : Fin K → Matrix (Fin m) (Fin m) ℂ)
    (h_comp : ∑ k : Fin K, proj k = 1)
    (X : Matrix (Fin m) (Fin m) ℂ) :
    ∑ k : Fin K, (proj k * X).trace = X.trace := by
  rw [← Matrix.trace_sum, no_signaling_sum_mul proj h_comp X]

/-- Convex averaging preserves non-negativity of any real-valued linear witness. -/
theorem convex_avg_preserves_witness {K : ℕ}
    (p v : Fin K → ℝ)
    (hp : ∀ k : Fin K, 0 ≤ p k)
    (hv : ∀ k : Fin K, 0 ≤ v k) :
    0 ≤ ∑ k : Fin K, p k * v k :=
  Finset.sum_nonneg (fun k _ => mul_nonneg (hp k) (hv k))

/-! ### Part 3a: Random-Unitary (Unital CPTP) Channel Properties -/

/-- Random-unitary channel `Φ(ρ) = ∑_i w_i U_i ρ U_iᴴ`. -/
def randomUnitary {r n : ℕ}
    (w : Fin r → ℝ) (U : Fin r → Matrix (Fin n) (Fin n) ℂ)
    (ρ : Matrix (Fin n) (Fin n) ℂ) : Matrix (Fin n) (Fin n) ℂ :=
  ∑ i : Fin r, (w i : ℂ) • (U i * ρ * (U i)ᴴ)

/-- Unitality: if `∑ w_i = 1` and every `U_i * U_iᴴ = 1`, then `Φ(1) = 1`. -/
theorem randomUnitary_unital {r n : ℕ}
    (w : Fin r → ℝ) (U : Fin r → Matrix (Fin n) (Fin n) ℂ)
    (hsum : ∑ i : Fin r, w i = 1)
    (hU : ∀ i : Fin r, U i * (U i)ᴴ = 1) :
    randomUnitary w U 1 = 1 := by
  unfold randomUnitary
  have hterm : ∀ i : Fin r, (w i : ℂ) • (U i * 1 * (U i)ᴴ) = (w i : ℂ) • (1 : Matrix (Fin n) (Fin n) ℂ) := by
    intro i; rw [Matrix.mul_one, hU i]
  simp_rw [hterm, ← Finset.sum_smul]
  have hsumC : ∑ i : Fin r, (w i : ℂ) = 1 := by exact_mod_cast hsum
  rw [hsumC, one_smul]

/-- Trace preservation: if `∑ w_i = 1` and every `U_iᴴ * U_i = 1`, then `Tr(Φ(ρ)) = Tr(ρ)`. -/
theorem randomUnitary_trace_preserving {r n : ℕ}
    (w : Fin r → ℝ) (U : Fin r → Matrix (Fin n) (Fin n) ℂ)
    (hsum : ∑ i : Fin r, w i = 1)
    (hU : ∀ i : Fin r, (U i)ᴴ * U i = 1)
    (ρ : Matrix (Fin n) (Fin n) ℂ) :
    (randomUnitary w U ρ).trace = ρ.trace := by
  unfold randomUnitary
  rw [Matrix.trace_sum]
  have hterm : ∀ i : Fin r, ((w i : ℂ) • (U i * ρ * (U i)ᴴ)).trace = (w i : ℂ) * ρ.trace := by
    intro i
    rw [Matrix.trace_smul, smul_eq_mul]
    congr 1
    rw [Matrix.trace_mul_comm (U i * ρ) (U i)ᴴ, ← Matrix.mul_assoc, hU i, Matrix.one_mul]
  simp_rw [hterm, ← Finset.sum_mul]
  have hsumC : ∑ i : Fin r, (w i : ℂ) = 1 := by exact_mod_cast hsum
  rw [hsumC, one_mul]

/-! ### Part 3b: Extensive Classical Communication Bill (Shannon Entropy in Bits) -/

/-- Shannon entropy in bits: `H(K) = -∑_k p_k log₂(p_k)` (using `Real.log 0 = 0`). -/
noncomputable def shannonBits {K : ℕ} (p : Fin K → ℝ) : ℝ :=
  -(∑ k : Fin K, p k * (Real.log (p k) / Real.log 2))

/-- Non-negativity of Shannon entropy for any finite probability distribution. -/
theorem shannonBits_nonneg {K : ℕ} (p : Fin K → ℝ)
    (hp : ∀ k : Fin K, 0 ≤ p k)
    (hsum : ∑ k : Fin K, p k = 1) :
    0 ≤ shannonBits p := by
  unfold shannonBits
  rw [neg_nonneg]
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  refine Finset.sum_nonpos (fun k _ => ?_)
  have hle1 : p k ≤ 1 := by
    calc
      p k ≤ ∑ j : Fin K, p j :=
        Finset.single_le_sum (fun j _ => hp j) (Finset.mem_univ k)
      _ = 1 := hsum
  by_cases h0 : p k = 0
  · simp [h0]
  · have hpos : 0 < p k := lt_of_le_of_ne (hp k) (Ne.symm h0)
    have hlog_le : Real.log (p k) ≤ 0 := Real.log_nonpos (le_of_lt hpos) hle1
    have hdiv_le : Real.log (p k) / Real.log 2 ≤ 0 :=
      div_nonpos_of_nonpos_of_nonneg hlog_le (le_of_lt hlog2)
    exact mul_nonpos_of_nonneg_of_nonpos (le_of_lt hpos) hdiv_le

/-- Exact Shannon entropy upper bound: `H(K) ≤ log₂ K` for any `K > 0`.
Proved from the fundamental inequality `Real.log x ≤ x - 1`. -/
theorem shannonBits_le_log2_card {K : ℕ} (hK : 0 < K) (p : Fin K → ℝ)
    (hp : ∀ k : Fin K, 0 ≤ p k)
    (hsum : ∑ k : Fin K, p k = 1) :
    shannonBits p ≤ Real.log (K : ℝ) / Real.log 2 := by
  have hKpos : (0 : ℝ) < (K : ℝ) := by exact_mod_cast hK
  have hlog2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hterm : ∀ k : Fin K,
      p k * (-(Real.log (p k)) - Real.log (K : ℝ)) ≤ (1 / (K : ℝ)) - p k := by
    intro k
    by_cases h0 : p k = 0
    · simp only [h0, zero_mul, sub_zero]
      positivity
    · have hpos : 0 < p k := lt_of_le_of_ne (hp k) (Ne.symm h0)
      have harg_pos : 0 < ((K : ℝ) * p k)⁻¹ := by positivity
      have hineq : Real.log (((K : ℝ) * p k)⁻¹) ≤ ((K : ℝ) * p k)⁻¹ - 1 :=
        Real.log_le_sub_one_of_pos harg_pos
      have hlog_eq : Real.log (((K : ℝ) * p k)⁻¹) = -(Real.log (p k)) - Real.log (K : ℝ) := by
        rw [Real.log_inv, Real.log_mul (ne_of_gt hKpos) (ne_of_gt hpos)]
        ring
      rw [hlog_eq] at hineq
      have hmul := mul_le_mul_of_nonneg_left hineq (le_of_lt hpos)
      have hrhs : p k * (((K : ℝ) * p k)⁻¹ - 1) = (1 / (K : ℝ)) - p k := by
        field_simp [ne_of_gt hKpos, ne_of_gt hpos]
      rwa [hrhs] at hmul
  have hsum_ineq :
      ∑ k : Fin K, p k * (-(Real.log (p k)) - Real.log (K : ℝ)) ≤
        ∑ k : Fin K, ((1 / (K : ℝ)) - p k) :=
    Finset.sum_le_sum (fun k _ => hterm k)
  have hrhs_zero : ∑ k : Fin K, ((1 / (K : ℝ)) - p k) = 0 := by
    rw [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
      nsmul_eq_mul, hsum]
    field_simp [ne_of_gt hKpos]
    ring
  rw [hrhs_zero] at hsum_ineq
  have hlhs_eq :
      ∑ k : Fin K, p k * (-(Real.log (p k)) - Real.log (K : ℝ)) =
        -(∑ k : Fin K, p k * Real.log (p k)) - Real.log (K : ℝ) := by
    calc
      ∑ k : Fin K, p k * (-(Real.log (p k)) - Real.log (K : ℝ))
        = ∑ k : Fin K, (-(p k * Real.log (p k)) - p k * Real.log (K : ℝ)) :=
            Finset.sum_congr rfl (fun k _ => by ring)
      _ = -(∑ k : Fin K, p k * Real.log (p k)) - (∑ k : Fin K, p k) * Real.log (K : ℝ) := by
            rw [Finset.sum_sub_distrib, Finset.sum_neg_distrib, ← Finset.sum_mul]
      _ = -(∑ k : Fin K, p k * Real.log (p k)) - Real.log (K : ℝ) := by rw [hsum, one_mul]
  rw [hlhs_eq] at hsum_ineq
  have hnat : -(∑ k : Fin K, p k * Real.log (p k)) ≤ Real.log (K : ℝ) := by linarith
  have hshan : shannonBits p = (-(∑ k : Fin K, p k * Real.log (p k))) / Real.log 2 := by
    unfold shannonBits
    simp_rw [← mul_div_assoc]
    rw [← Finset.sum_div, neg_div]
  rw [hshan]
  exact div_le_div_of_nonneg_right hnat (le_of_lt hlog2)

/-- Full-chain `Z`-basis communication bound for `L` qubits (`K = 2 ^ L`): `H_Z(K) ≤ L`. -/
theorem shannonBits_le_chain_length {L : ℕ} (p : Fin (2 ^ L) → ℝ)
    (hp : ∀ k : Fin (2 ^ L), 0 ≤ p k)
    (hsum : ∑ k : Fin (2 ^ L), p k = 1) :
    shannonBits p ≤ (L : ℝ) := by
  have hK : 0 < 2 ^ L := by positivity
  have h := shannonBits_le_log2_card hK p hp hsum
  have hlog2 : Real.log 2 ≠ 0 := ne_of_gt (Real.log_pos (by norm_num))
  have hrhs : Real.log ((2 ^ L : ℕ) : ℝ) / Real.log 2 = (L : ℝ) := by
    push_cast
    rw [Real.log_pow]
    field_simp [hlog2]
  rwa [hrhs] at h

/-- Extensive entropy density collapse: if `c * L ≤ H` and `H ≤ L` for `L > 0`,
then `c ≤ H / L ≤ 1`. -/
theorem extensive_density_bounds (c H : ℝ) (L : ℕ) (hL : 0 < L)
    (hlow : c * (L : ℝ) ≤ H) (hhigh : H ≤ (L : ℝ)) :
    c ≤ H / (L : ℝ) ∧ H / (L : ℝ) ≤ 1 := by
  have hLpos : (0 : ℝ) < (L : ℝ) := by exact_mod_cast hL
  constructor
  · exact (le_div_iff₀ hLpos).mpr hlow
  · exact (div_le_one hLpos).mpr hhigh

end MathFormalizer.Paper3.Theorem3

#print axioms MathFormalizer.Paper3.Theorem3.no_signaling_trace_avg
#print axioms MathFormalizer.Paper3.Theorem3.convex_avg_preserves_witness
#print axioms MathFormalizer.Paper3.Theorem3.randomUnitary_unital
#print axioms MathFormalizer.Paper3.Theorem3.randomUnitary_trace_preserving
#print axioms MathFormalizer.Paper3.Theorem3.shannonBits_nonneg
#print axioms MathFormalizer.Paper3.Theorem3.shannonBits_le_log2_card
#print axioms MathFormalizer.Paper3.Theorem3.shannonBits_le_chain_length
#print axioms MathFormalizer.Paper3.Theorem3.extensive_density_bounds
