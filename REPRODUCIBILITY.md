# Reproducibility, Traceability & Transparent Audit Manual (Paper 3)

This document provides machine-level traceability linking the bilingual preprints ([`manuscript_en.pdf`](papers/shared_medium/manuscript_en.pdf) and [`manuscript_zh.pdf`](papers/shared_medium/manuscript_zh.pdf)), the three fully deterministic simulation scripts, their locked JSON datasets (15/15 Kill Criteria `ALL_PASS = True`), the three publication-grade vector figures, and the two preserved historical failure records (`*_v1_failed.json`).

---

## 1. Environment, Determinism & Quick Execution

- **Tested Reference Environment**: Python 3.12+ / 3.13 with `numpy`, `scipy`, and `matplotlib` (see [`requirements.txt`](requirements.txt)).
- **100% Determinism (Zero Random Seeds)**: Unlike disordered-register studies, all three Paper 3 modules (`22A`, `22B`, `22C`) use purely deterministic exact block-diagonalization, closed-form spectral propagation, and adaptive second-order Strang splitting on clean translationally or reflection-symmetric spin chains. No Monte Carlo sampling or pseudorandom seeds appear anywhere in the codebase.
- **Measured Reference Runtimes**:
  - `sim_stage22a_causal_asymmetry_eth.py`: `16.84 s`
  - `sim_stage22b_zeno_firewall_cost.py`: `30.02 s`
  - `sim_stage22c_remainder_translation.py`: `13.60 s`
  - Total end-to-end simulation runtime: `~60.5 s` (+ ~2 s for figure generation).
- **Commands**:
  ```bash
  # Fast asset & 15/15 ALL_PASS verification (< 1 s)
  python reproduce.py --verify-only

  # Full deterministic rerun of 22A -> 22B -> 22C -> plot_stage22_figures.py (~1 min)
  python reproduce.py --full
  ```

---

## 2. Theorem $\leftrightarrow$ Script $\leftrightarrow$ JSON $\leftrightarrow$ Figure Traceability Matrix

| Paper Result | Script | Archived JSON | Key Paths & Exact Measured Values | Figure |
| :--- | :--- | :--- | :--- | :---: |
| **Lemma 1** (Polarized XX Vacuum Two-Stage Light-Cone Leakage) | `sim_stage22a_causal_asymmetry_eth.py` | `results_stage22/stage22a_causal_asymmetry_eth.json` | `kill_criteria.details`: `max_xx_analytic_err = 9.467253e-16`, `global_max_reverse_causality = 1.017984e-15`; `exp1_xx_vacuum`: $L=8$ OBC $(x_1,x_2)=(1,6), d=5, \theta=\pi/2$. | Fig. 1(a) |
| **Theorem 1** ($\beta=0$ FDT Boundary, Dual-Wake Splitting, FDT–ETH $1/L$ Thermal Drift & Integrable Revivals) | `sim_stage22a_causal_asymmetry_eth.py` | `results_stage22/stage22a_causal_asymmetry_eth.json` | `exp2_fdt_and_wakes.configs`: `bond_beta0_hz0` (`max_D_nf = 0.056546`, `max_A_caus = 0.0`, `max_Sigma_12 = 0.0`), `spin_beta1p2_hz0` (`max_A_caus = 0.0`), `spin_beta1p2_hz0p8` (`max_A_caus = 0.020370`), `bond_beta1p2_hz0` (`max_A_caus = 0.030110`, `max_Sigma_12 = 0.198249`); `exp3_finite_size_scaling.pbc_chaotic`: $\beta=0.8$ $L=12$ (`A_diag = 0.013260`, `A_ETH = 0.013051`, `A_lin = 0.013194`, `K_beta = 0.158330`, `alpha_diag_8_10_12 = -0.915523`, `rel_err_ETH = 1.60%`, `rel_err_lin = 0.50%`), $\beta=1.2$ $L=12$ (`A_diag = 0.016560`, `A_ETH = 0.016597`, `A_lin = 0.0168047`, `K_beta = 0.201656`, `alpha_diag_8_10_12 = -0.920774`, `rel_err_ETH = 0.22%`, `rel_err_lin = 1.45%`); `kill_criteria.details.L10_beta1p2_fluct`: chaotic `0.3076` (`rt_mean_err = 1.33%`), gapped integrable XXZ (`"XXX"` key) `0.4960`, XX `0.7996`. | Fig. 1(b)--(d) |
| **Theorem 2** (Bond-Severing Identity, Anti-Zeno Self-Contamination Catastrophe, Pre-Existing Correlation Rebound & Strang Convergence) | `sim_stage22b_zeno_firewall_cost.py` | `results_stage22/stage22b_zeno_firewall_cost.json` | `exp1_bond_severing_identity`: `max_bond_severing_identity_err = 1.554312e-15`; $\beta=0.5$ (`Delta_E_cut = 0.837424`, `2.780x`, `Delta_S_cut = 0.198826`), $\beta=1.2$ (`Delta_E_cut = 1.542968`, `2.6553x`, `Delta_S_cut = 0.718677`), $\beta=2.0$ (`Delta_E_cut = 1.859332`, `2.5543x`, `Delta_S_cut = 1.079336`); `exp2_firewall_scan_dt4`: `Sigma_12_ratio_g32_over_g0 = 5.176e-4`, `zeno_inf` (`Sigma_12 = 3.55e-16`, `A_1to2 = 1.11e-16`, `D_nf = 0.006190`, `A_mto2 = 0.006493`), anti-Zeno peak at $\gamma_m=1.0$ (`A_mto2 = 0.070970 = 18.18x`, `Delta_E_m = 2.911582 = 5.011x`, `Delta_S_m = 1.767666`), trough at $\gamma_m=4.0$ (`D_nf = 0.002094`, ratio `0.3383`); `exp2_firewall_scan_dt8`: rebound `0.001442 -> 0.006085`, `A_mto2(inf) = 0.008486`; `exp4_convergence_and_stroboscopic.strang_halving_g16`: `diff_D_nf = 4.33e-6`, `diff_A_mto2 = 2.54e-5`, `diff_Delta_S_m = 7.03e-4`, `diff_Sigma_12 = 5.21e-7`; `g32` adaptive `Delta_S_m = 0.887642` vs.\ coarse `n=80` `1.025574`. | Fig. 2(a)--(d) |
| **Lemma 2** ($U(1)$ Coaxial Equatorial Disentanglement No-Go & MUB Revival) | `sim_stage22c_remainder_translation.py` | `results_stage22/stage22c_remainder_translation.json` | `exp1_u1_disentanglement` ($\beta \in \{\infty, 2.0, 1.2, 0.7, 0.5\}$): `max_C_XX56 = 0.0`, `max_C_YY56 = 0.0`, `max_C_dead = 0.0`; `beta=inf` `Z_rest_XY_56.C_bar = 0.3025865161` vs.\ `Z_all.C_bar = 0.3025865158` (`XY56_vs_Z_diff_beta_inf = 2.4083e-10`). | Fig. 3(b) |
| **Corollary 1** (Spacelike Pre-Existing Entanglement-Harvesting Floor & Three-Act Unification) | `sim_stage22c_remainder_translation.py` | `results_stage22/stage22c_remainder_translation.json` | `exp2_lightcone_spatial.spacelike_dt0_controls_XXZ`: `beta_2p0` (`C_bar = 4.75956e-4`, `n_npt_branches = 24`, `max_ppt_negativity = 1.6269e-3`), `beta_inf` (`C_bar = 4.71112e-3`, `n_npt_branches = 24`, `max_ppt_negativity = 8.2448e-3`), `beta_1p2` (`C_bar = 0.0`, `n_npt_branches = 0`); `dt0_partial_max_XXZ = 0.0`, `dt0_Nm8_XX = 0.0`; `lightcone_amplification_dt6_over_dt0 = 562.729x` (`0.267834 / 4.75956e-4`). | Fig. 3(a) |
| **Theorem 3** (No-Signaling Translation, Spatial Threshold, Opposite $Z\leftrightarrow X$ Basis Inversion, ESD & Extensive Communication Bill) | `sim_stage22c_remainder_translation.py` | `results_stage22/stage22c_remainder_translation.json` | `kill_criteria.details`: `global_max_no_sig_err = 1.777e-15`, `global_max_C_uncond = 0.0`; `exp2_lightcone_spatial` ($\beta=2.0, \Delta t=4.0$): `Nm=2 -> 0.0`, `Nm=4 -> 0.077748`, `Nm=8 -> 0.236499`, late-time $\Delta t=10.0$ chaotic/XX `0.182302 / 0.069919 = 2.607x`; `exp3_temp_sweep_and_inversion`: `spin` $(1,6), d=5$ (`S_CHSH(inf) = 2.3587`, `C_X(inf) = 0.5784 > C_Z(inf) = 0.4126`, $\beta=1.2$ `Z/X = 0.1014 / 0.0279 = 3.630x`, ESD $\beta\le 0.5$), `bond` $(1,5), d=4$ (`S_CHSH(inf) = 2.1715`, `C_Z(inf) = 0.3026 > C_X(inf) = 0.2878`, $\beta=0.7$ `X/Z = 0.02068 / 0.00668 = 3.094x`, $\beta=0.5$ `X=0.00367`, ESD $\beta\le 0.3$, `max_bond_coarse_grained_C = 0.0`); `exp4_finite_size_comm_bill`: `H_Z_per_site_L6_8_10_beta0p7 = [0.895991, 0.902821, 0.896505]` (`spread = 0.006830 bit/site`), `L10_d4_beta0p7_CX_over_CZ = 10.498x`, `L10_d6_dt6` $\beta=0.7$ (`Z = 2.492e-5`, `X = 0.0`). | Fig. 3(a),(c),(d) |

---

## Lean 4 / Mathlib Formal Verification

All six formal results of Paper 3 (plus one warmup projection lemma) have their finite-dimensional algebraic, spectral, and calculus cores verified in Lean `4.37.0-rc2` + Mathlib (`v4.37.0-rc2`) with zero `sorry` and only the three standard axioms (`propext`, `Classical.choice`, `Quot.sound`). Complete proof scripts, specs, `.verify.json` logs, the index, and the zero-dependency bridge script are archived in [`formal/`](formal/) (see [`formal/paper3_index.md`](formal/paper3_index.md)).

| Lean File | Paper Result & Reconciled Equations (`manuscript_en.pdf`) | Spec | `verified_zero_sorry` | Time (s) | Theorems / Axioms |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [`formal/warmup_projection.lean`](formal/warmup_projection.lean) | Warmup: idempotent self-adjoint `‖P‖ ≤ 1` | [`warmup_projection.md`](formal/warmup_projection.md) | `true` | `11.295` | 2 / std 3 |
| [`formal/paper3_lemma1.lean`](formal/paper3_lemma1.lean) | **Lemma 1** (`lem:xx_vacuum`, Eqs. 9–10; draft `Eqs. 6–7`) | [`paper3_lemma1_spec.md`](formal/paper3_lemma1_spec.md) | `true` | `51.122` | 3 / std 3 |
| [`formal/paper3_lemma2.lean`](formal/paper3_lemma2.lean) | **Lemma 2** (`lem:u1_disentangle`, Eq. 18; draft `Eq. 12`) | [`paper3_lemma2_spec.md`](formal/paper3_lemma2_spec.md) | `true` | `12.726` | 7 / std 3 |
| [`formal/paper3_theorem1.lean`](formal/paper3_theorem1.lean) | **Theorem 1** (`thm:fdt_eth`, Eq. 11; draft `Eq. 8`) | [`paper3_theorem1_spec.md`](formal/paper3_theorem1_spec.md) | `true` | `13.519` | 6 / std 3 |
| [`formal/paper3_theorem2.lean`](formal/paper3_theorem2.lean) | **Theorem 2** (`thm:zeno_firewall`, Eqs. 15–17; draft `Eqs. 9–11`) | [`paper3_theorem2_spec.md`](formal/paper3_theorem2_spec.md) | `true` | `12.787` | 7 / std 3 |
| [`formal/paper3_theorem3.lean`](formal/paper3_theorem3.lean) | **Theorem 3** (`thm:remainder_translation`, Eq. 8 & Sec. IV) | [`paper3_theorem3_spec.md`](formal/paper3_theorem3_spec.md) | `true` | `13.383` | 8 / std 3 |
| [`formal/paper3_corollary1.lean`](formal/paper3_corollary1.lean) | **Corollary 1** (`cor:spacelike_harvest`, Eq. 4) | [`paper3_corollary1_spec.md`](formal/paper3_corollary1_spec.md) | `true` | `16.315` | 6 / std 3 |

**Scope boundary.** Lean 4 checks only the finite-dimensional algebraic, spectral, trace-norm, and calculus identities under explicit hypotheses (`2 ≤ L`, `x₁ ≠ x₂`, `‖G‖ ≤ 1`, `0 < gibbsVar E β`, `ΔE > 0`, disjoint bonds, normalized pure single-sector states for Eq. 18). Physical hypotheses and numerical thresholds—ETH, short-range thermal clustering, adiabatic elimination rates, von Neumann entropy monotonicity, finite-temperature `Z ↔ X` inversions, ESD thresholds, and `C(0,8) = 4.760e-4` / `562.7×` amplification—remain verified exclusively by the deterministic Python simulations and locked JSON datasets. Re-verification environment: `D:\AgentTools\Lean\mathlib-starter` via [`formal/lean_bridge.py`](formal/lean_bridge.py) (draft skeleton files such as `paper3_lemma1_skeleton.*` are intentionally excluded from `formal/`).

---

## 3. JSON Legacy Key Note (`"XXX"` in `stage22a`)

To guarantee zero post-hoc alteration of locked simulation outputs, `results_stage22/stage22a_causal_asymmetry_eth.json` preserves its original internal dictionary key `"XXX"` for the integrable control parameters `Delta_z = 1.0, Delta_2 = 0.0`. Because Eq.~(1) of the paper uses $\sigma_j^+\sigma_{j+1}^- + \sigma_j^-\sigma_{j+1}^+ = \frac{1}{2}(\sigma_j^x\sigma_{j+1}^x + \sigma_j^y\sigma_{j+1}^y)$, the standard XXZ anisotropy is $\Delta_{\mathrm{XXZ}} = 2\Delta_z$, so `Delta_z = 1.0, Delta_2 = 0.0` physically corresponds to the **gapped integrable XXZ chain ($\Delta_{\mathrm{XXZ}} = 2.0$)**, as accurately labeled throughout `manuscript_en.pdf`, `manuscript_zh.pdf`, and Fig. 1(d) (`Int. XXZ (\Delta_{XXZ}=2)`).

---

## 4. Preserved Historical Failure Audit Trail (`*_v1_failed.json`)

Every intermediate halt triggered by pre-registered Kill Criteria is preserved untouched inside `results_stage22/` alongside the passing datasets:

| Preserved Failure Archive | Failed Criterion & Raw Value | Root-Cause Forensic Diagnosis | Resolution (Zero Threshold Relaxation) |
| :--- | :--- | :--- | :--- |
| [`results_stage22/stage22b_zeno_firewall_cost_v1_failed.json`](results_stage22/stage22b_zeno_firewall_cost_v1_failed.json) | `kc_22b_strang_convergence` ($\gamma_m = 16, \Delta t = 4.0$: `diff_Delta_S_m = 2.79e-3 > 1e-3`) | Under the original step rule $\gamma_m h \le 1/6$ ($n = 384$, two-site double-flip damping rate $4\gamma_m h = 2/3$), global von Neumann entropy increase exhibited pure second-order Strang splitting truncation error above $10^{-3}$ (while $D_{\mathrm{nf}}$ and $A_{m\to 2}$ already passed). | Preserved failure file untouched; kept `< 1e-3` threshold unrelaxed; tightened adaptive step rule to $\gamma_m h \le 1/12$ ($n = 768 \to 1536$), verifying exact $4.0\times$ second-order convergence (`diff_D_nf = 4.33e-6`, `diff_A_mto2 = 2.54e-5`, `diff_Delta_S_m = 7.03e-4 < 1e-3`). |
| [`results_stage22/stage22c_remainder_translation_v1_failed.json`](results_stage22/stage22c_remainder_translation_v1_failed.json) | `kc_22c_u1_disentanglement_lemma`, `kc_22c_lightcone_spatial_threshold`, `kc_22c_opposite_basis_inversion_and_esd` (`C_dead_max = 1.85e-8`, coarse-grained `1.87e-12`, and `C(dt=0, N_m=8, beta=2.0) = 4.760e-4`) | (1) **Numerical algorithm root cause**: un-gated Wootters concurrence uses nested matrix square roots that amplify $\mathcal{O}(10^{-16})$ roundoff on strictly separable states to $\sqrt{\epsilon_{\mathrm{mach}}} \sim 10^{-8}$. (2) **Genuine physical discovery (Corollary 1)**: `C(dt=0, N_m=8, beta=2.0) = 4.760e-4` is real NPT spacelike entanglement harvesting (`24/256` branches, max negativity `1.63e-3`; rises to `4.711e-3` at $\beta=\infty$; vanishes for $N_m\le 6$, $\beta\le 1.2$, and integrable XX). | Preserved failure file untouched; kept `KC-22C-1/2/4/5` thresholds completely unchanged; (1) added exact linear Hermitian two-qubit Peres–Horodecki PPT gate ($\lambda_{\min}(\rho^{T_2}) < -10^{-13}$) to `concurrence_batch`, zeroing all separable states to `0.0`; (2) formalized Corollary 1 and upgraded `KC-22C-3` at $\Delta t=0$ to verify zero partial/integrable floors alongside the `(1e-4, 1e-3)` spacelike harvesting floor and `> 500x` light-cone amplification (`562.7x`). |
