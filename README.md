# Shared-Medium Scale Relativity
### 共享介质尺度相对性：因果不平权、芝诺防火墙与测量诱导的剩余转译

**Author:** Mox Bronstein

[![DOI](https://zenodo.org/badge/github/1511619557.svg)](https://doi.org/10.5281/zenodo.25636352)
[![Paper 1 Sister DOI](https://img.shields.io/badge/Paper%201%20DOI-10.5281%2Fzenodo.25604910-1b4f72.svg)](https://doi.org/10.5281/zenodo.25604910)
[![Paper 2 Sister DOI](https://img.shields.io/badge/Paper%202%20DOI-10.5281%2Fzenodo.25628930-1b4f72.svg)](https://doi.org/10.5281/zenodo.25628930)
[![Preprint EN](https://img.shields.io/badge/Preprint-English%20PDF-1b4f72.svg)](papers/shared_medium/manuscript_en.pdf)
[![Preprint ZH](https://img.shields.io/badge/Preprint-中文版%20PDF-a93226.svg)](papers/shared_medium/manuscript_zh.pdf)
[![Reproducibility](https://img.shields.io/badge/Audit-REPRODUCIBILITY.md-1e8449.svg)](REPRODUCIBILITY.md)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-b7950b.svg)](LICENSE)
[![Paper License: CC BY 4.0](https://img.shields.io/badge/Paper%20License-CC%20BY%204.0-5b2c6f.svg)](papers/LICENSE-CC-BY-4.0.txt)
[![Python](https://img.shields.io/badge/Python-3.10%2B-4d5656.svg)](requirements.txt)

---

## 30-Second Overview

This standalone repository accompanies **Paper 3**, the concluding installment of the finite-observer scale-relativity trilogy. Whereas **Paper 1** ([`10.5281/zenodo.25604910`](https://doi.org/10.5281/zenodo.25604910)) and **Paper 2** ([`10.5281/zenodo.25628930`](https://doi.org/10.5281/zenodo.25628930)) kept every finite-temperature bath private to a single observer, **Paper 3** removes that final isolation idealization and embeds sequential observers in a single one-dimensional $U(1)$-conserving local spin chain—establishing a three-act **thesis (natural shared wake) – antithesis (midpoint Zeno firewall) – synthesis (measurement-induced remainder translation)** framework within standard linear quantum mechanics and local CPTP dynamics. All results carry **no absolute length, mass, or collapse-rate constants**, obey **strict unidirectional causality** ($\Sigma_{2\to 1} \equiv 0$) and **exact no-signaling averaging**, are **100% deterministic (zero random seeds)**, and pass **15/15 pre-registered machine Kill Criteria**.

### Preprints (Ready to Read)
- **English Preprint (LaTeX / PDF, 40 verified refs)**: [`papers/shared_medium/manuscript_en.pdf`](papers/shared_medium/manuscript_en.pdf) ([source `.tex`](papers/shared_medium/manuscript_en.tex))
- **中文学术预印本 (XeLaTeX / `ctexart`, 40 篇核验文献)**: [`papers/shared_medium/manuscript_zh.pdf`](papers/shared_medium/manuscript_zh.pdf) ([source `.tex`](papers/shared_medium/manuscript_zh.tex))
- **Full Audit & Traceability Matrix**: [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)
- **Trilogy Single-Source-of-Truth Ledgers**: [`NOTATION.md`](https://github.com/MoxBronstein/quantum-observer-scale-relativity/blob/main/docs/NOTATION.md) (unified symbols, measurement conventions & qubit budget) | [`THEOREM_LEDGER.md`](https://github.com/MoxBronstein/quantum-observer-scale-relativity/blob/main/docs/THEOREM_LEDGER.md) (Tier A/B/C formal results across Papers 1–3)

---

## Key Results at a Glance

| Act & Setting | Core Theoretical Result | Key Quantitative Verification | Figure |
| :--- | :--- | :--- | :---: |
| **Act I (Thesis): Causal Asymmetry & FDT–ETH $1/L$ Drift** | Exact two-stage light-cone leakage on the polarized XX vacuum ($|G|$ coherent leakage before $|G|^2$ causal contamination, **Lemma 1**); $\beta=0$ FDT zero-asymmetry boundary, $h_z=0$ spin-flip shielding vs.\ pure thermal-energy bond wake, and parameter-free FDT–ETH permanent thermal drift $A_{\mathrm{lin}} \simeq \mathcal{K}(\beta)/L$ (**Theorem 1**). | XX analytic err $9.47\times 10^{-16}$; $\max\Sigma_{2\to 1}=1.02\times 10^{-15}$; $\beta=0$ $D_{\mathrm{nf}}=0.0565$; $L=12$ ETH err $1.60\% / 0.22\%$, $A_{\mathrm{lin}}$ err $0.50\% / 1.45\%$ ($0.01319 / 0.01680$); chaotic $\sigma_t/\bar{A}_t=0.308$ vs.\ integrable XXZ ($0.496$) & XX ($0.800$). | [`Fig. 1`](papers/shared_medium/figures/fig_stage22a.png) |
| **Act II (Antithesis): Zeno Firewalls & Bond-Severing Bill** | Exact bond-severing energy identity $\Delta E_{\mathrm{cut}}(\beta) \equiv -\langle H_{\mathrm{hop,cut}}\rangle_\beta$, exact $\gamma_m\to\infty$ causal cutoff vs.\ intermediate-rate anti-Zeno self-contamination catastrophe, and non-monotonic rebound of $D_{\mathrm{nf}}(\gamma_m)$ back to a pre-existing correlation floor (**Theorem 2**). | Severing err $1.55\times 10^{-15}$ ($\Delta E_{\mathrm{cut}}=2.655\,\Delta E_{O_1}$, $\Delta S_{\mathrm{cut}}=0.7187\text{ nat}$ at $\beta=1.2$); $\Sigma(32)/\Sigma(0)=5.18\times 10^{-4}$; anti-Zeno peak $18.18\times$ ($5.01\,\Delta E_{O_1}$, $1.768\text{ nat}$); $D_{\mathrm{nf}}$ rebound $0.00209 \to 0.00619$; Strang $4.0\times$ convergence ($\le 7.03\times 10^{-4}$). | [`Fig. 2`](papers/shared_medium/figures/fig_stage22b.png) |
| **Act III (Synthesis): Remainder Translation & Communication Bill** | Exact $U(1)$ coaxial equatorial disentanglement no-go & MUB revival (**Lemma 2**); spacelike pre-existing entanglement-harvesting floor unifying all three acts (**Corollary 1**); no-signaling averaging, spatial coverage threshold, opposite finite-$T$ $Z\leftrightarrow X$ basis inversions, coupling-dependent ESD, and extensive classical communication bill (**Theorem 3**). | No-signaling err $1.78\times 10^{-15}$, $C_{\mathrm{uncond}}=0.0$; $Z_{\mathrm{rest}}+X_5 X_6 / Y_5 Y_6 = 0.0$ vs.\ $X_5 Y_6 = 0.30259$ (diff $2.41\times 10^{-10}$); spacelike floor $4.760\times 10^{-4}$ amplified $562.7\times$ to $0.2678$; inversions `spin` $3.63\times$ vs.\ `bond` $3.09\times$ ($10.50\times$ at $L=10, d=4$); $H_Z(K)/L = [0.8960, 0.9028, 0.8965]\text{ bit/site}$. | [`Fig. 3`](papers/shared_medium/figures/fig_stage22c.png) |

### Preview Figures

<p align="center">
  <img src="papers/shared_medium/figures/fig_stage22a.png" width="88%" alt="Figure 1: Shared-medium light-cone leakage and FDT-ETH 1/L permanent thermal drift" />
</p>
<p align="center">
  <img src="papers/shared_medium/figures/fig_stage22b.png" width="88%" alt="Figure 2: Midpoint Zeno firewall, anti-Zeno self-contamination catastrophe, and correlation rebound" />
</p>
<p align="center">
  <img src="papers/shared_medium/figures/fig_stage22c.png" width="88%" alt="Figure 3: Measurement-induced remainder translation, U(1) disentanglement no-go, and extensive communication bill" />
</p>

---

## Quickstart & One-Click Reproduction

Install minimal dependencies (`numpy`, `scipy`, `matplotlib`):
```bash
pip install -r requirements.txt
```

**Fast verification (< 1 s)** — checks all 3 verified JSON datasets (15/15 Kill Criteria `ALL_PASS == True`), key physical numerical cross-checks, both preserved failure audit logs (`*_v1_failed.json`), all 6 publication figure files (3 vector PDFs + 3 300-dpi PNGs), and both compiled bilingual PDFs:
```bash
python reproduce.py --verify-only
```

**Full deterministic end-to-end regeneration (~1 min)** — re-runs all three zero-seed simulation scripts (`22A -> 22B -> 22C`) and `plot_stage22_figures.py` from scratch, then runs the verification suite:
```bash
python reproduce.py --full
```

---

## Repository Structure

```text
shared-medium-scale-relativity/
├── README.md                                        # Repository overview (this file)
├── REPRODUCIBILITY.md                               # Theorem <-> Script <-> JSON <-> Figure traceability & failure audit log
├── reproduce.py                                     # One-click --verify-only / --full reproduction driver
├── requirements.txt                                 # Minimal Python dependencies (numpy, scipy, matplotlib)
├── CITATION.cff                                     # CFF 1.2.0 citation metadata (linking Paper 1 & Paper 2 DOIs)
├── LICENSE                                          # MIT License (code & archived JSON data)
├── LICENSE-SCOPE.md                                 # Dual-license scope split
├── .gitignore                                       # Excludes Python/LaTeX temporary artifacts
│
├── papers/
│   ├── LICENSE-CC-BY-4.0.txt                        # CC BY 4.0 License (preprints, drafts & figures)
│   └── shared_medium/
│       ├── manuscript_en.tex / .pdf                 # English preprint (pdflatex, 40 verified refs)
│       ├── manuscript_zh.tex / .pdf                 # Chinese preprint (xelatex / ctexart, 40 verified refs)
│       ├── stage22_shared_medium_draft.md           # Sealed technical verification draft
│       └── figures/                                 # Three PRA/PRX-style vector PDFs + 300-dpi PNGs (fig_stage22{a,b,c})
│
├── sim_stage22a_causal_asymmetry_eth.py             # Deterministic simulation: Lemma 1, Theorem 1
├── sim_stage22b_zeno_firewall_cost.py               # Deterministic simulation: Theorem 2
├── sim_stage22c_remainder_translation.py            # Deterministic simulation: Lemma 2, Corollary 1, Theorem 3
├── plot_stage22_figures.py                          # Generates papers/shared_medium/figures/fig_stage22{a,b,c}.{pdf,png}
│
└── results_stage22/                                 # 3 verified Stage 22 JSONs + 2 preserved *_v1_failed.json audit logs
```

---

## Lean 4 / Mathlib Formal Verification

The finite-dimensional algebraic, spectral, and calculus cores of all six formal results in Paper 3 (plus one warmup projection lemma) are machine-checked in Lean `4.37.0-rc2` + Mathlib (`v4.37.0-rc2`) with **zero `sorry`**, **zero custom axioms** (`ALLOWED_AXIOMS = {propext, Classical.choice, Quot.sound}`), and archived under [`formal/`](formal/) (full index: [`formal/paper3_index.md`](formal/paper3_index.md)).

| Lean File | Formal Result (Current Equation Numbers) | Spec | `verified_zero_sorry` | Time (s) | Theorems / Axioms |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [`formal/warmup_projection.lean`](formal/warmup_projection.lean) | Warmup: idempotent self-adjoint `‖P‖ ≤ 1` | [`warmup_projection.md`](formal/warmup_projection.md) | `true` | `11.295` | 2 / std 3 |
| [`formal/paper3_lemma1.lean`](formal/paper3_lemma1.lean) | **Lemma 1** (`lem:xx_vacuum`, Eqs. 9–10) | [`paper3_lemma1_spec.md`](formal/paper3_lemma1_spec.md) | `true` | `51.122` | 3 / std 3 |
| [`formal/paper3_lemma2.lean`](formal/paper3_lemma2.lean) | **Lemma 2** (`lem:u1_disentangle`, Eq. 18) | [`paper3_lemma2_spec.md`](formal/paper3_lemma2_spec.md) | `true` | `12.726` | 7 / std 3 |
| [`formal/paper3_theorem1.lean`](formal/paper3_theorem1.lean) | **Theorem 1** (`thm:fdt_eth`, Eq. 11) | [`paper3_theorem1_spec.md`](formal/paper3_theorem1_spec.md) | `true` | `13.519` | 6 / std 3 |
| [`formal/paper3_theorem2.lean`](formal/paper3_theorem2.lean) | **Theorem 2** (`thm:zeno_firewall`, Eqs. 15–17) | [`paper3_theorem2_spec.md`](formal/paper3_theorem2_spec.md) | `true` | `12.787` | 7 / std 3 |
| [`formal/paper3_theorem3.lean`](formal/paper3_theorem3.lean) | **Theorem 3** (`thm:remainder_translation`, Eq. 8 & Sec. IV) | [`paper3_theorem3_spec.md`](formal/paper3_theorem3_spec.md) | `true` | `13.383` | 8 / std 3 |
| [`formal/paper3_corollary1.lean`](formal/paper3_corollary1.lean) | **Corollary 1** (`cor:spacelike_harvest`, Eq. 4) | [`paper3_corollary1_spec.md`](formal/paper3_corollary1_spec.md) | `true` | `16.315` | 6 / std 3 |

**Scope boundary.** The Lean 4 proofs machine-check the finite-dimensional algebraic, spectral, trace-norm, and calculus identities with explicit mathematical hypotheses (e.g., `2 ≤ L`, `x₁ ≠ x₂`, `‖G‖ ≤ 1`, `0 < gibbsVar E β`, `ΔE > 0`, disjoint bonds, normalized pure single-sector states for Eq. 18). Physical hypotheses and numerical findings—including the ETH assumption, short-range thermal clustering, adiabatic elimination rates, von Neumann entropy monotonicity, finite-temperature `Z ↔ X` inversions, ESD thresholds, and the specific `C(0,8) = 4.760e-4` / `562.7×` amplification values—are *not* axiomatized in Lean and remain verified by the deterministic simulation suite and archived JSON datasets (`reproduce.py --verify-only`). Local Mathlib starter environment: `D:\AgentTools\Lean\mathlib-starter` (re-check via [`formal/lean_bridge.py`](formal/lean_bridge.py)).

---

## Scientific Integrity & Open Failure Logging

All three modules enforce pre-registered machine-checked **Kill Criteria** (15 boolean assertions in total) that halt execution immediately upon any breach. Two intermediate failure records encountered during development are preserved untouched inside `results_stage22/` and documented in full in [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md):

1. `stage22b_zeno_firewall_cost_v1_failed.json`: triggered `kc_22b_strang_convergence` (`delta_S_m = 2.79e-3 > 1e-3` at $\gamma_m=16, \Delta t=4.0$ under $\gamma_m h \le 1/6$). Resolved with zero threshold relaxation by tightening the adaptive Strang step to $\gamma_m h \le 1/12$, confirming exact $4.0\times$ second-order convergence (`4.33e-6 / 2.54e-5 / 7.03e-4`).
2. `stage22c_remainder_translation_v1_failed.json`: exposed both a nested square-root floating-point roundoff artifact ($\sqrt{\epsilon_{\mathrm{mach}}} \sim 10^{-8}$) on strictly separable states—resolved via an exact linear Hermitian Peres–Horodecki PPT gate—and a genuine physical discovery at $\Delta t = 0, N_m = 8, \beta = 2.0$ (`24/256` NPT branches, $\bar{C}=4.760\times 10^{-4}$), directly yielding **Corollary 1** (the spacelike pre-existing entanglement-harvesting floor unifying all three acts).

## Human–AI Collaboration Note / 人机协作声明

This repository documents an open human–AI collaborative study in quantum foundations and many-body dynamics. Mox Bronstein formulated the physical framework, established the five physical consistency requirements, locked the non-relaxable Kill Criteria, audited every failure halt, and directed the theoretical, numerical, and blind-review verification workflow, collaborating with AI assistants on analytical derivations, deterministic numerical implementations, and bilingual LaTeX typesetting. All reproduction scripts, verified datasets, and both historical failure records are released untouched for independent inspection.

本项目是一次公开的人机协作量子基础与多体动力学研究探索。Mox Bronstein 提出了核心物理框架，制定了五项物理自洽要求与不可事后放宽的停机判据（Kill Criteria），主持了全部失败停机的物理诊断与跨家族盲审收口，并借助 AI 协作完成了部分解析推演、确定性数值实现与中英双语排版。全部一键复现脚本、验通原始数据与 2 份历史失败停机档案均原样公开，欢迎独立复核。

---

## License, Citation & Trilogy Links

All simulation, plotting, and reproduction code (and archived JSON datasets) are licensed under the [MIT License](LICENSE) (Copyright © 2026 Mox Bronstein). All preprints, drafts, and figures under `papers/` are licensed under [CC BY 4.0](papers/LICENSE-CC-BY-4.0.txt) (see [`LICENSE-SCOPE.md`](LICENSE-SCOPE.md)). Citation metadata is provided in [`CITATION.cff`](CITATION.cff).

- **Paper 1 (Single-Observer Framework)**: *Scale Relativity of Finite Quantum Observers: Conservation-Law Amplification, Autonomous Clock Backaction, and Local Thermodynamic Causality*, Zenodo concept DOI [`10.5281/zenodo.25604910`](https://doi.org/10.5281/zenodo.25604910).
- **Paper 2 (Isolated Multi-Observer Laboratories)**: *Multi-Observer Scale Relativity: Conservation-Law Consensus, Finite-Resource Wigner's Friend, and Local Friendliness Phase Transitions*, Zenodo concept DOI [`10.5281/zenodo.25628930`](https://doi.org/10.5281/zenodo.25628930).
- **Paper 3 (Shared-Medium Trilogy Finale, this repo)**: *Shared-Medium Scale Relativity: Causal Asymmetry, Zeno Firewalls, and Measurement-Induced Remainder Translation*, Zenodo concept DOI [`10.5281/zenodo.25636352`](https://doi.org/10.5281/zenodo.25636352) (`v1.0.0` snapshot DOI [`10.5281/zenodo.25636353`](https://doi.org/10.5281/zenodo.25636353)).
