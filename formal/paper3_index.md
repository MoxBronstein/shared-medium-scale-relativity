# Paper 3 Lean 4 形式化总索引（`shared-medium-scale-relativity`）

> **论文真源**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（2026-12-26）  
> **工具链**：Lean `4.37.0-rc2` + Mathlib（`v4.37.0-rc2`，环境目录 `D:\AgentTools\Lean\mathlib-starter`）+ 零依赖桥接器 [`./lean_bridge.py`](./lean_bridge.py)  
> **统一标准**：全部正式证明均为**单文件自包含、零抽象接口、零 `sorry`、零自定义公理**，且通过 `ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}` 白名单强校验。

---

## 一、全篇校验状态总表

| 文件 | 对应命题 / 公式 | 规格书 | `verified_zero_sorry` | 耗时 (`s`) | 定理数 / 公理集 | 形式化覆盖边界 |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| [`warmup_projection.lean`](./warmup_projection.lean) | 热身：幂等自伴算子范数不增与 `‖P‖ ≤ 1` | [`warmup_projection.md`](./warmup_projection.md) | `true` | `11.295` | 2 / `[propext, Classical.choice, Quot.sound]` | 任意 `RCLike` 内积空间，无有限维/完备性要求 |
| [`paper3_lemma1.lean`](./paper3_lemma1.lean) | **Lemma 1**（`lem:xx_vacuum`, Eqs. 9–10） | [`paper3_lemma1_spec.md`](./paper3_lemma1_spec.md) | `true` | `51.122` | 3 / 标准三公理 | 具体 `hermitianTraceNorm`（特征多项式+`8×8` 显式幺正对角化） |
| [`paper3_lemma2.lean`](./paper3_lemma2.lean) | **Lemma 2**（`lem:u1_disentangle`, Eq. 18） | [`paper3_lemma2_spec.md`](./paper3_lemma2_spec.md) | `true` | `12.726` | 7 / 标准三公理 | 局域 `Fin 4` 键算子/赤道投影、`2×2` 振幅矩阵行列式与正交基求和 |
| [`paper3_theorem1.lean`](./paper3_theorem1.lean) | **Theorem 1**（`thm:fdt_eth`, Eq. 11） | [`paper3_theorem1_spec.md`](./paper3_theorem1_spec.md) | `true` | `13.519` | 6 / 标准三公理 | 幺正不变性、$\sigma^z/\sigma^x$ 屏蔽、具体 `bondChoiDiff` 迹距离、有限谱吉布斯导数与 `K/L` 标度 |
| [`paper3_theorem2.lean`](./paper3_theorem2.lean) | **Theorem 2**（`thm:zeno_firewall`, Eqs. 15–17） | [`paper3_theorem2_spec.md`](./paper3_theorem2_spec.md) | `true` | `12.787` | 7 / 标准三公理 | `pinch` 迹自伴与 Eq. 15 断键恒等式、Lindblad 保迹与 `4γ_m` 衰减率、反芝诺 `AM–GM` 单峰与 `γ→+∞` 零极限 |
| [`paper3_theorem3.lean`](./paper3_theorem3.lean) | **Theorem 3**（`thm:remainder_translation`） | [`paper3_theorem3_spec.md`](./paper3_theorem3_spec.md) | `true` | `13.383` | 8 / 标准三公理 | 完备投影无信号迹平均、凸见证保持、随机幺正 unital/保迹、Shannon 熵 `0 ≤ H(K) ≤ log₂ K` 与广延密度坍缩 |
| [`paper3_corollary1.lean`](./paper3_corollary1.lean) | **Corollary 1**（`cor:spacelike_harvest`, Eq. 4） | [`paper3_corollary1_spec.md`](./paper3_corollary1_spec.md) | `true` | `16.315` | 6 / 标准三公理 | `Δt=0` 不相交键对易性、`Ueff(θ)` 幺正性与 `θ=π/4` 闭式、PPT/NPT 特征值判据与放大比界 |

---

## 二、全篇揪出的隐含前提与边界汇总

> **硬边界**：以下仅标注形式化过程中显式补全的数学前提与物理/数学分层；**不构成对原论文正确性的裁决**。

### A. 必补数学前提（缺失会导致除零/分解失效）
1. **Lemma 1**：`2 ≤ L` 与 `x₁ ≠ x₂`（防止反射对称探针在奇数链中点重合）；`‖G‖ ≤ 1`（幺正性界，用于去除特征值绝对值符号）。
2. **Lemma 2**：两键 `(1,2)` 与 `(5,6)` 严格不相交（隐含 `L ≥ 7`）。
3. **Theorem 1**：非空有限能谱 `hd : 0 < d`（确保 $Z(\beta) > 0$）、能量方差严格正 `hvar : 0 < gibbsVar E β`（防止 $\delta\beta = -\Delta E/\mathrm{Var}_\beta(H)$ 除零）及 `hL : 0 < L`。
4. **Theorem 2**：局域能级差严格正 `ΔE > 0`（防止反芝诺有限峰值退化为 `γ → 0⁺` 发散）；强 Zeno 退耦合要求防火墙宽度 `|C| ≥ r_int`（论文中 `|C| = 2 = r(Δ₂)`）。
5. **Theorem 3**：熵界要求 `0 < K`、密度要求 `0 < L`；需明确 `0 log₂ 0 = 0` 约定。
6. **Corollary 1**：张量积对易要求两键严格不相交；放大比要求 `0 < C₀`（高温/可积对照下 `C₀ = 0` 时无定义）。

### B. 建议明确的表述细节（物理等价、形式化需显式写出）
1. **Lemma 1**：极端点 `|G| = 1` 时 `r = 0`，余向量 `r|r⊥⟩` 应作整体处理而非除零归一化。
2. **Lemma 2**：反平行同轴赤道态 `|φ, φ+π⟩` 经 `P_odd` 投影后精确结果为 `-(1/√2) e^{iφ} |-_{X,L}⟩`（带有负号全局相位）。
3. **Lemma 2**：Eq. (18) 仅对单荷扇区 $Q$ 下的**归一化纯态**成立；有限温混合态不再满足 $p_b C(|\psi^{(b)}\rangle) = 2|\det C^{(b)}|$。

### C. 数学可证核 vs. 物理假说 / 数值结论边界
以下内容未被写成 Lean 公理，明确留作物理输入或数值实证层：
- **ETH 假说**（Theorem 1：`A_diag ≈ A_ETH`）与短程热聚类（`K(β) = O(1)`）；
- **绝热消元收敛速率**、`D_nf(∞) > 0` 与猝灭激波 `A_{m→2}(Δt) > 0`（Theorem 2）；
- **von Neumann 熵单调性**（Theorem 3，涉及矩阵对数凹性）、具体 `N_m ≥ L/2` 阈值、有限温 `Z ↔ X` 反转与 ESD 阈值；
- **具体混沌链 `C(0, 8) = 4.760×10⁻⁴ > 0` 与 `562.7×` 放大**（Corollary 1）。
