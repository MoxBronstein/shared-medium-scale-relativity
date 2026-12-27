import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.Normed.Operator.Basic

open scoped InnerProductSpace

namespace MathFormalizer.Warmup

/-- Idempotent self-adjoint continuous linear operator on an inner product space
satisfies the orthogonality identity `⟪P x, x - P x⟫_𝕜 = 0`. -/
lemma orthogonal_projection_inner_sub_eq_zero
    {𝕜 : Type*} [RCLike 𝕜]
    {H : Type*} [NormedAddCommGroup H] [InnerProductSpace 𝕜 H]
    (P : H →L[𝕜] H)
    (h_idem : ∀ x : H, P (P x) = P x)
    (h_sa : ∀ u v : H, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜)
    (x : H) :
    ⟪P x, x - P x⟫_𝕜 = 0 := by
  calc
    ⟪P x, x - P x⟫_𝕜 = ⟪x, P (x - P x)⟫_𝕜 := h_sa x (x - P x)
    _ = ⟪x, P x - P (P x)⟫_𝕜 := by rw [map_sub]
    _ = ⟪x, P x - P x⟫_𝕜 := by rw [h_idem x]
    _ = ⟪x, 0⟫_𝕜 := by rw [sub_self]
    _ = 0 := inner_zero_right x

/-- Pythagorean decomposition for an idempotent self-adjoint operator:
`‖x‖ ^ 2 = ‖P x‖ ^ 2 + ‖x - P x‖ ^ 2`. -/
lemma orthogonal_projection_pythagoras
    {𝕜 : Type*} [RCLike 𝕜]
    {H : Type*} [NormedAddCommGroup H] [InnerProductSpace 𝕜 H]
    (P : H →L[𝕜] H)
    (h_idem : ∀ x : H, P (P x) = P x)
    (h_sa : ∀ u v : H, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜)
    (x : H) :
    ‖x‖ ^ 2 = ‖P x‖ ^ 2 + ‖x - P x‖ ^ 2 := by
  have horth : ⟪P x, x - P x⟫_𝕜 = 0 :=
    orthogonal_projection_inner_sub_eq_zero P h_idem h_sa x
  have hsum : ‖P x + (x - P x)‖ ^ 2 = ‖P x‖ ^ 2 + ‖x - P x‖ ^ 2 := by
    rw [norm_add_sq (𝕜 := 𝕜) (P x) (x - P x), horth]
    simp
  simpa [add_sub_cancel] using hsum

/-- Norm non-expansiveness (contraction inequality) of an orthogonal projection:
`‖P x‖ ≤ ‖x‖` for all `x : H`. -/
theorem orthogonal_projection_norm_le
    {𝕜 : Type*} [RCLike 𝕜]
    {H : Type*} [NormedAddCommGroup H] [InnerProductSpace 𝕜 H]
    (P : H →L[𝕜] H)
    (h_idem : ∀ x : H, P (P x) = P x)
    (h_sa : ∀ u v : H, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜)
    (x : H) :
    ‖P x‖ ≤ ‖x‖ := by
  have hpyth : ‖x‖ ^ 2 = ‖P x‖ ^ 2 + ‖x - P x‖ ^ 2 :=
    orthogonal_projection_pythagoras P h_idem h_sa x
  have hsq : ‖P x‖ ^ 2 ≤ ‖x‖ ^ 2 := by
    nlinarith [sq_nonneg ‖x - P x‖]
  exact le_of_sq_le_sq hsq (norm_nonneg x)

/-- Operator norm bound for an orthogonal projection: `‖P‖ ≤ 1`. -/
theorem orthogonal_projection_opNorm_le_one
    {𝕜 : Type*} [RCLike 𝕜]
    {H : Type*} [NormedAddCommGroup H] [InnerProductSpace 𝕜 H]
    (P : H →L[𝕜] H)
    (h_idem : ∀ x : H, P (P x) = P x)
    (h_sa : ∀ u v : H, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜) :
    ‖P‖ ≤ 1 :=
  ContinuousLinearMap.opNorm_le_bound P zero_le_one (fun x => by
    simpa [one_mul] using orthogonal_projection_norm_le P h_idem h_sa x)

end MathFormalizer.Warmup

#print axioms MathFormalizer.Warmup.orthogonal_projection_norm_le
#print axioms MathFormalizer.Warmup.orthogonal_projection_opNorm_le_one
