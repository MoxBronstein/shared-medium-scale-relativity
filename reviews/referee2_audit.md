# Paper 3 对抗性形式审稿与维护清单（Referee 2 + Proof Auditor）

- **对象**：Paper 3 — *Shared-Medium Scale Relativity: Causal Asymmetry, Zeno Firewalls, and Measurement-Induced Remainder Translation*（`manuscript_en.tex` + `sim_stage22a_causal_asymmetry_eth.py` / `sim_stage22b_zeno_firewall_cost.py` / `sim_stage22c_remainder_translation.py`）
- **审稿日期**：2026-12-27
- **来源说明**：原始审稿清单位于仓库 `待处理/paper3_referee2_audit.md`（未改动）；本副本置于 `papers/shared-medium-scale-relativity/reviews/referee2_audit.md` 并记录完成状态。
- **用途**：GitHub 仓库后续维护、定理降级/补证与实验章节修订对照表

## 修改优先级总览

- **P0（实质反例 / 必须降级或修正归因）**：
  - [x] **条目 5**：将 `Nm >= L/2` 从 Theorem `thm:remainder_translation` Part 1 中移出，显式区隔精确无信号恒等式与 $L=8, d=4$ 几何下的经验观察，并补入 $L=8$ 必要性/充分性反例及 $L=6$ 标度反例。
  - [x] **条目 3**：更正 `manuscript_en.tex` 对 $\alpha_{\mathrm{diag}}=-0.916/-0.921$ 的误差归因（主因是有限尺寸 ETH 残差 $A_{\mathrm{diag}}-A_{\mathrm{ETH}}$，而非 $\mathcal{O}(L^{-2})$ 热响应修正），并补全 $\mathcal{O}(L^{-2})$ 成立前提。
  - [x] **条目 4**：修正 Theorem `thm:zeno_firewall` Part 3 的 `enforcing a strictly positive floor`（$\beta=0$ 为严格反例），改为 `generically yields a positive non-factorizability floor` 并补入可计算协方差下界 $D_{\mathrm{nf}}(\infty) \ge \frac{1}{4}|\mathrm{Cov}_{\mathcal{P}_C(\rho_M^{(\beta)})}(\hat{U}_{\mathrm{eff}}(x_1), \hat{U}_{\mathrm{eff}}^{(H_{\mathrm{Zeno}})}(x_2,\Delta t))|$ 及数值核验。
  - [x] **条目 6**：批量修正全文 5 处越界强措辞（Sec. 1.2 $\beta=0$ 归因、Thm `thm:zeno_firewall` Part 3、Cor `cor:spacelike_harvest`、Thm `thm:remainder_translation` Part 1、Conclusions `lemma`），并在 Sec. 1 显式补出与 Nottale scale relativity 的区隔声明。
- **P1（证明跳步 / 必须补显式推导）**：
  - [x] **条目 1**：补全 $\mathcal{J}_1=\mathrm{Tr}_{R_2 S_2}\mathcal{J}_{12}$ 消去 $U_2$ 与 $V(\Delta t)$（及 Zeno CPTP $\mathcal{M}_{\Delta t}$）的显式三步偏迹等式（Eq. `eq:J1_marginal`）。
  - [x] **条目 2**：在 Theorem `thm:fdt_eth` Part 1 证明中补全 $4\times 4$ 单观察者 `spin` Choi 矩阵元（Eq. `eq:J_spin_explicit`），证明全部 16 个矩阵元仅依赖单点期望 $\langle\sigma_{x_a}^z\rangle,\langle\sigma_{x_a}^\pm\rangle$（并已用 SymPy 符号复核）。
- **P2（实验可行性补强）**：
  - [x] **条目 7**：在 Sec. 5.1 与 Table `tab:qubits` 补入次近邻 $\Delta_2$ 的 Trotter SWAP 门深度（$\sim 100\text{--}300$ 双比特门）、MCM 重置误差与串扰（$1\text{--}3\%$）、全链读出保真度（$(0.98)^8\approx 0.85$ 至 $(0.98)^{10}\approx 0.82$）与采样次数（$\gtrsim 10^7\text{--}10^8$ shots），并将近期可测目标收窄至高对比度签名。

## 核验命令复核摘要（2026-12-27）

1. **条目 2（SymPy 符号验证）**：`2 * J_a^spin(rho_x)` 全部 16 个矩阵元与审稿清单完全一致（在 $p_0+p_1=1$ 条件下差矩阵恒为零）。
2. **条目 3（`sim_stage22a_causal_asymmetry_eth.exact_eth_and_diagonal_ensemble`）**：
   - $\beta=0.8$: $\alpha_{\mathrm{lin}}=-0.9971$, $\alpha_{\mathrm{ETH}}=-0.9864$, $\alpha_{\mathrm{diag}}=-0.9155$; `ETH/lin`: $0.9849\to 0.9892$; `diag/ETH`: $0.9872\to 1.0160$。
   - $\beta=1.2$: $\alpha_{\mathrm{lin}}=-1.0200$, $\alpha_{\mathrm{ETH}}=-1.0040$, $\alpha_{\mathrm{diag}}=-0.9208$; `ETH/lin`: $0.9813\to 0.9877$; `diag/ETH`: $0.9639\to 0.9978$。
3. **条目 4（`sim_stage22b_zeno_firewall_cost.evolve_exact_zeno_limit`）**：
   - $\beta=0.0$: $D_{\mathrm{nf}}(\infty)=4.36\times 10^{-17}$, `cov_lb` $=1.33\times 10^{-17}$。
   - $\beta=0.8$: $D_{\mathrm{nf}}(\infty)=2.044\times 10^{-3} \ge 1.009\times 10^{-3}$。
   - $\beta=1.2$: $D_{\mathrm{nf}}(\infty)=6.190\times 10^{-3} \ge 3.081\times 10^{-3}$。
4. **条目 5（`sim_stage22c_remainder_translation`）**：
   - $L=8$ `subset=[2,3,5]`: $\bar{C}=0.002979$；`[3,4]`, `[2,5]`, `[5,6]`: $0.000000$；`[0,1,2,3]`: $0.000000$；`[0,1,6,7]`: $0.167207$；`[2,3,4,5]`: $0.077748$。
   - $L=6, d=4$ `[1,2,3]`, `[1,4,5]`: $0.000000$；`[1,2,3,4]`: $0.080229$。
5. **LaTeX 编译**：`pdflatex` 两遍编译均返回 exit code `0`，无错误、无未定义引用（`21 pages, 616188 bytes`）。
