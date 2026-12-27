# Paper 3 Lemma 1 形式化规格：极化 XX 真空中的精确双级光锥渗漏

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Lemma~\ref{lem:xx_vacuum}`，第 165–181 行；相关定义见第 80–160 行）。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + Mathlib 类型映射。  
> **硬边界**：以下仅标注形式化时需要显式补全的隐含前提与 Mathlib 映射难点；**不构成对原论文正确性的裁决**，一切结论差异须由人工审校判定。

---

## 第一层：约定（Conventions）

1. **物理单位**：$\hbar = 1$，均匀跃迁强度 $J = 1.0$。自由费米子 XX 链取 $\Delta_z = \Delta_2 = h_z = 0$。
2. **计算基约定**：单比特基满足 $\sigma^z|0\rangle = +|0\rangle$、$\sigma^z|1\rangle = -|1\rangle$，升降算子 $\sigma^+ = |0\rangle\langle 1|$、$\sigma^- = |1\rangle\langle 0|$。极化真空态为 $|\mathrm{vac}\rangle = |1\rangle^{\otimes L}$，满足 $\hat{Q}_M |\mathrm{vac}\rangle = 0$。
3. **Choi 态约定**：双观察者顺序通道用两对最大纠缠 Bell 态 $|\Phi^+\rangle_{R_1 S_1} \otimes |\Phi^+\rangle_{R_2 S_2}$ 经 $U_1, V(\Delta t), U_2$ 后对介质 $M$ 求偏迹得到归一化 $16 \times 16$ 联合 Choi 态 $\mathcal{J}_{12}(\Delta t)$；单观察者边缘 Choi 态为 $\mathcal{J}_1, \mathcal{J}_2 \in \mathbb{C}^{4\times 4}$。
4. **迹范数约定**：对有限维复矩阵 $A$，迹范数定义为 $\|A\|_1 = \operatorname{Tr}\sqrt{A^\dagger A}$（奇异值之和）。三个操作性序参量均带前置因子 $\frac{1}{2}$。
5. **反射对称约定**：单格点 `spin` 耦合在 OBC 下满足 $x_2 = L - 1 - x_1$，且隐含 $x_1 \neq x_2$（两观察者作用于不同格点）。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | 拟用 Mathlib / Lean 映射 |
| :--- | :--- | :--- | :--- |
| $L$ | $\mathbb{N}$, $L \ge 2$ | 一维自旋链格点数 | `L : ℕ` (含 `hL : 2 ≤ L`) |
| $x_1, x_2$ | $\{0, \dots, L-1\}$, $x_1 \neq x_2$ | 反射对称探测格点 | `x₁ x₂ : Fin L` (含 `hx_ne : x₁ ≠ x₂`, `hx_sym`) |
| $\theta$ | $\mathbb{R}$ | `spin` 耦合门旋转角 | `θ : ℝ` |
| $\Delta t$ | $\mathbb{R}$, $\Delta t \ge 0$ | 两次介入间隔时间 | `Δt : ℝ` (含 `hΔt : 0 ≤ Δt`) |
| $G_{x_2,x_1}(\Delta t)$ | $\langle x_2 \| e^{-i H_M^{\mathrm{XX}} \Delta t} \| x_1 \rangle \in \mathbb{C}$ | 单激发格林函数（幺正振幅） | `G : ℂ` (含 `hG_le : ‖G‖ ≤ 1`) |
| $\mathcal{J}_1, \mathcal{J}_2$ | $\mathbb{C}^{4\times 4}$ 密度矩阵 | 边缘 Choi 态 | `Matrix (Fin 4) (Fin 4) ℂ` |
| $\mathcal{J}_{\mathrm{vac}}, \mathcal{J}_{\mathrm{occ}}$ | $\mathbb{C}^{4\times 4}$ | 真空/占据振幅阻尼 Choi 态 | `J_vac θ`, `J_occ θ : Matrix (Fin 4) (Fin 4) ℂ` |
| $\mathcal{J}_2^{(\|s\rangle_1)}$ | $\mathbb{C}^{4\times 4}$ ($s \in \{0,1\}$) | 给定 $S_1$ 输入时的条件 Choi 态 | `J2_cond (s : Bool) : Matrix (Fin 4) (Fin 4) ℂ` |
| $\mathcal{J}_{12}(\Delta t)$ | $\mathbb{C}^{16\times 16}$ 密度矩阵 | 双观察者联合 Choi 态 | `Matrix (Fin 16) (Fin 16) ℂ` |
| $\|A\|_1$ | $\operatorname{Tr}\sqrt{A^\dagger A} \in \mathbb{R}_{\ge 0}$ | 矩阵迹范数（Schatten-1 范数） | `traceNorm : {n : ℕ} → Matrix (Fin n) (Fin n) ℂ → ℝ`（骨架中作为抽象范数接口，待后续接 `Matrix.PosSemidef.sqrt` / 奇异值分解） |
| $\Sigma_{1\to 2}(\Delta t)$ | $\frac{1}{2}\|\mathcal{J}_2^{(\|0\rangle_1)} - \mathcal{J}_2^{(\|1\rangle_1)}\|_1$ | 定向信号强度 | `Sigma12` |
| $A_{\mathrm{caus}}(\Delta t)$ | $\frac{1}{2}\|\mathcal{J}_2 - \mathcal{J}_1\|_1$ | 无条件边缘因果不平权 | `Acaus` |
| $D_{\mathrm{nf}}(\Delta t)$ | $\frac{1}{2}\|\mathcal{J}_{12} - \mathcal{J}_1 \otimes \mathcal{J}_2\|_1$ | 信道非因式分解度 | `Dnf` |

---

## 第三层：命题（Proposition）与七类前提清单

### 主命题（`lem:xx_vacuum`）
在极化 XX 真空态 $|\mathrm{vac}\rangle = |1\rangle^{\otimes L}$ 上，反射对称单格点 `spin` 耦合 $U_a^{\mathrm{spin}}(\theta)$ 满足：
1. 对所有 $\theta \in \mathbb{R}$ 与 $\Delta t \ge 0$：
   $$\Sigma_{1\to 2}(\Delta t) = \sin^4\theta \, |G_{x_2,x_1}(\Delta t)|^2, \qquad A_{\mathrm{caus}}(\Delta t) = \frac{1}{2}\sin^4\theta \, |G_{x_2,x_1}(\Delta t)|^2.$$
2. 在全交换角 $\theta = \pi/2$ 处：
   $$D_{\mathrm{nf}}(\Delta t) = \frac{1}{2}|G_{x_2,x_1}(\Delta t)| + \frac{1}{4}|G_{x_2,x_1}(\Delta t)|^2.$$
3. 层级推论：因为 $|G_{x_2,x_1}(\Delta t)| \le 1$，有 $|G_{x_2,x_1}(\Delta t)|^2 \le |G_{x_2,x_1}(\Delta t)|$，故一阶相干信道渗漏 $|G|$ 先于二阶因果布居污染 $|G|^2$。

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化需显式补全的缺口 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 隐含复有限维希尔伯特空间 $\mathbb{C}^{2^{L+2}}$ 与实参数 $\theta, \Delta t$ | 显式声明 `θ Δt : ℝ`, `G : ℂ` 及矩阵元域为 `ℂ` |
| **2. 维度（Dimension）** | 隐含 $L \ge 2$ 且 $x_1 \neq x_2$（在证明中使用正交基 $\{|\mathrm{vac}\rangle, |x_2\rangle, |r_\perp\rangle, \sigma_{x_2}^+|r_\perp\rangle\}$） | **关键缺口 1**：当 $x_1 = x_2$（例如 $L=1$ 或奇数链中点 $x_1 = x_2 = (L-1)/2$）时，反射对称点重合，单格点正交分解与证明中的四态正交基不再成立。需显式要求 `2 ≤ L` 与 `x₁ ≠ x₂` |
| **3. 正则性（Regularity）** | 依赖 $e^{-i H_M^{\mathrm{XX}} \Delta t}$ 的幺正性与 $U(1)$ 荷守恒，由此隐含 $|G| \le 1$ 与 $\langle r_\perp | r_\perp \rangle = 1$ | **关键缺口 2**：需显式给出 `‖G‖ ≤ 1`（用于 $\frac{1}{4}|G| \ge \frac{1}{8}|G|^2$ 的特征值绝对值去符号）；且若要从 $H_M^{\mathrm{XX}}$ 出发证 `‖G‖ ≤ 1`，需引入有限维矩阵指数 `NormedSpace.exp` 的幺正性引理 |
| **4. 量词顺序（Quantifiers）** | 第 (1) 式为 $\forall \theta \in \mathbb{R}, \forall \Delta t \ge 0$；第 (2) 式固定 $\theta = \pi/2$ 后对 $\forall \Delta t \ge 0$ | 拆分为两个独立定理 `xx_vacuum_sigma_and_acaus` 与 `xx_vacuum_dnf_swap` |
| **5. 边界（Boundary）** | 边界条件涉及 `OBC` 反射对称 $x_2 = L - 1 - x_1$；极端情况 $|G| = 0$ 或 $|G| = 1$ | **关键缺口 3**：当 $|G| = 1$ 时 $r = \sqrt{1 - |G|^2} = 0$，证明中写的正交归一态 $|r_\perp\rangle$ 实际上零化（范数因子 $r$ 把它乘成 $0$），需按 $r |r_\perp\rangle$ 整体向量处理而非除零归一化；当 $|G| = 0$ 时 $\Sigma = A = D = 0$ |
| **6. 退化（Degeneracy）** | $\theta = k\pi$ 时 $\sin\theta = 0$，退化为恒等通道；`J_occ - J_vac` 在 $\theta = k\pi$ 时为零矩阵 | 等式 (6) 仍成立（两端皆为 $0$）；骨架证明只需注意 `sin θ = 0` 不做除法 |
| **7. 依赖（Dependencies）** | 证明依赖「迹范数 = 特征值绝对值之和（对厄米矩阵）」「分块对角矩阵特征值并集」「$2\times 2$ 厄米矩阵特征值公式」 | Mathlib 中 `Matrix.PosSemidef.sqrt` / `Matrix.IsHermitian.eigenvalues` 存在但与分块矩阵、张量积 `kroneckerMap`、偏迹 `partialTrace` 之间缺乏现成的量子信息封装引理 |

---

## 第四层：证明蓝图与骨架策略（Proof Strategy & Skeleton）

在 `paper3_lemma1_skeleton.lean` 中，本轮采用**可类型检查骨架**策略（`error_count == 0`, `sorry_count >= 1`）：
1. **精确构造单激发通道矩阵**：显式写出 $\mathcal{J}_{\mathrm{vac}}(\theta)$、$\mathcal{J}_{\mathrm{occ}}(\theta)$、$\mathcal{J}_2^{(|1\rangle_1)}$、$\mathcal{J}_2^{(|0\rangle_1)}$ 与 $\mathcal{J}_2$（基于论文第 180 行的闭式表达式）。
2. **明确分离物理模型接口与量子信息代数**：
   - 将 `traceNorm` 作为显式参数/公理化接口（此处使用 `structure TraceNormSpec` 传入，**不使用自定义 `axiom`**，确保 `custom_axiom_count == 0`），记录迹范数对正定/厄米矩阵的核心性质（齐次性、非负性、以及对论文中显式对角差阵与 $2\times 2$ 相干块的求值公式）。
3. **三条定理签名**：
   - `xx_vacuum_sigma_and_acaus`：对应式 (6)（`Σ_{1→2} = sin⁴θ |G|²` 与 `A_{caus} = (1/2) sin⁴θ |G|²`）。
   - `xx_vacuum_dnf_swap`：对应式 (7)（`θ = π/2` 时 `D_{nf} = (1/2)|G| + (1/4)|G|²`）。
   - `xx_vacuum_two_stage_hierarchy`：由 `‖G‖ ≤ 1` 推得 `‖G‖ ^ 2 ≤ ‖G‖`（此条可直接无 `sorry` 证完，验证骨架代数一致性）。

> **下一轮（Round 2）完成记录**：已新增全具体化正式证明文件 [`paper3_lemma1.lean`](./paper3_lemma1.lean)，**完全消除了抽象 `TraceNormInterface` 参数**——直接基于 Mathlib `Matrix.IsHermitian.eigenvalues` 定义 `hermitianTraceNorm A hA := ∑ i, |hA.eigenvalues i|`，通过 `Matrix.charpoly_diagonal`、`Matrix.charpoly_mul_comm` 与显式 $8\times 8$ 幺正矩阵 `swapDiagUnitary`（含 `G = 0` 退化分支）完成三条定理的 0-`sorry`、0-自定义公理证明（`xx_vacuum_sigma_and_acaus`、`xx_vacuum_dnf_swap`、`xx_vacuum_two_stage_hierarchy` 均仅依赖 `[propext, Classical.choice, Quot.sound]`）。原骨架 [`paper3_lemma1_skeleton.lean`](./paper3_lemma1_skeleton.lean) 予以保留作 Round 1 对照。
