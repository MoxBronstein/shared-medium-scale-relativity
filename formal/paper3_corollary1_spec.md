# Paper 3 Corollary 1 形式化规格：类空先存纠缠收割地板与三幕统一

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Corollary~\ref{cor:spacelike_harvest}`，第 304–310 行；相关 `bond` 耦合定义见第 101–109 行，PPT 门控见第 271 行）。  
> **与前序引理的依赖**：Corollary 1 在三幕统一解释中关联 `D_nf(0) > 0`（Sec. 2）与 `D_nf(∞) > 0`（Theorem 2），但在数学结构上不依赖 Lemma 1 / Lemma 2 / Theorem 1 的数值结论。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + 形式化覆盖边界。  
> **硬边界**：以下仅标注形式化时显式补全的隐含前提与作用域边界；**不构成对原论文正确性的裁决**。

---

## 第一层：约定（Conventions）

1. **不相交键门张量积约定**：对照第 101–109、309 行，在 $\Delta t = 0$ 时，作用于互不相交区域的两个键门表现为 $(A \otimes \mathbb{I})$ 与 $(\mathbb{I} \otimes B)$，使用 Mathlib 的 `Matrix.kroneckerMap (· * ·)`。
2. **约化键相干幺正门约定**：对照第 106–109 行（Eq. 4），在双格点基 `(|00⟩, |01⟩, |10⟩, |11⟩)` 上：
   $$\hat{U}_{\mathrm{eff}}(\theta) = \hat{P}_{\mathrm{even}} + \cos(2\theta)\hat{P}_{\mathrm{odd}} - i\sin(2\theta)\hat{B}_{56}.$$
   在 $\theta = \pi/4$ 处精确退化为 $\hat{P}_{\mathrm{even}} - i\hat{B}_{56}$。
3. **PPT 门控与放大比约定**：对照第 271、305 行，负偏转置特征值（NPT）证伪半正定性；类空地板 $C_0 = \bar{C}(0, L)$ 与光锥内放大值 $C_1 = \bar{C}(\Delta t, L)$ 的放大比为 $C_1/C_0$。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | Lean 4 / Mathlib 映射 |
| :--- | :--- | :--- | :--- |
| $U_1, U_2$ | $A \otimes \mathbb{I},\ \mathbb{I} \otimes B$ | $\Delta t = 0$ 不相交键上的双观察者门 | `kroneckerMap (· * ·) A 1`, `kroneckerMap (· * ·) 1 B` |
| $\hat{U}_{\mathrm{eff}}(\theta)$ | $\mathbb{C}^{4\times 4}$ | 键能约化相干幺正算子（Eq. 4） | `Ueff θ : Matrix (Fin 4) (Fin 4) ℂ` |
| $\bar{C}(0, L), \bar{C}(\Delta t, L)$ | $\mathbb{R}$ | 类空收割地板与光锥内转译纠缠 | `C₀ C₁ : ℝ` |
| $\lambda_{\min}(\rho^{T_2})$ | $\mathbb{R}$ | 部分转置最小特征值（PPT 判据） | `hA.eigenvalues i` |

---

## 第三层：命题（Proposition）与七类前提清单

### 核心命题（对照 `cor:spacelike_harvest`）
1. **严格类空对易性（$\Delta t = 0$ 无因果信号）**：任意不相交局域算子满足 $(A \otimes \mathbb{I})(\mathbb{I} \otimes B) = (\mathbb{I} \otimes B)(A \otimes \mathbb{I})$。
2. **约化键门幺正性与 $\theta = \pi/4$ 闭式（Eq. 4）**：对任意 $\theta \in \mathbb{R}$，$\hat{U}_{\mathrm{eff}}(\theta) \hat{U}_{\mathrm{eff}}(\theta)^\dagger = \mathbb{I}_4$，且 $\hat{U}_{\mathrm{eff}}(\pi/4) = \hat{P}_{\mathrm{even}} - i\hat{B}$。
3. **PPT 门控证伪性**：若厄米矩阵 $M$（代表 $\rho^{T_2}$）存在严格负特征值 $\lambda_i < 0$，则 $M$ 不是半正定矩阵（`¬ M.PosSemidef`）。
4. **类空地板放大比界**：若 $0 < C_0$ 且 $M \cdot C_0 \le C_1$，则 $M \le C_1 / C_0$（且 $C_0 < C_1 \implies 1 < C_1 / C_0$）。

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化显式补全 / 标注 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 复希尔伯特空间张量积与实角 $\theta \in \mathbb{R}$ | 显式声明 `A : Matrix (Fin n₁) (Fin n₁) ℂ`, `B : Matrix (Fin n₂) (Fin n₂) ℂ`, `θ : ℝ` |
| **2. 维度（Dimension）** | 隐含两键不相交（$d \ge 2$） | **关键缺口 1**：张量积对易性依赖两键支撑集严格不相交；若两观察者共享同一格点，则即使 $\Delta t = 0$ 亦不对易 |
| **3. 正则性（Regularity）** | 依赖低温相互作用吉布斯态存在跨链先存纠缠 | **关键缺口 2**：$\bar{C}(0, L) > 0$ 的**存在性**本身依赖具体低温相互作用哈密顿量的多体纠缠（论文给出 $L=8, \beta=2.0$ 数值实证 `4.760×10⁻⁴`），不属于一般代数必然；Lean 形式化严格区分代数对易/PPT 判据与具体数值存在性 |
| **4. 量词顺序（Quantifiers）** | 对易性与 `Ueff` 幺正性对所有 $A, B, \theta$ 成立 | 无额外限制 |
| **5. 边界（Boundary）** | `θ = π/4` 闭式与 `C₀ > 0` 放大比分母 | 放大比定理显式要求 `hC0 : 0 < C₀` |
| **6. 退化（Degeneracy）** | 高温/可积对照下 $\bar{C}(0, L) = 0$（此时放大比无定义） | 已通过 `hC0 : 0 < C₀` 避免除零 |
| **7. 依赖（Dependencies）** | Mathlib `Matrix.kroneckerMap`、`Matrix.PosSemidef` 与 `Matrix.IsHermitian.eigenvalues` | 零抽象接口、零自定义公理 |

---

## 第四层：形式化边界与证明蓝图

- **本文件严格覆盖（0 `sorry`）**：$\Delta t = 0$ 不相交键门严格对易性、`Ueff(θ)` 幺正性与 $\theta = \pi/4$ 闭式（Eq. 4）、NPT 特征值证伪半正定性（PPT 门控代数核）、类空地板放大比界。
- **不在本文件微观覆盖范围内**：具体 $L=8$ 混沌 XXZ 吉布斯态在 $\beta = 2.0$ 下 `C(0, 8) = 4.760×10⁻⁴ > 0` 与 `562.7×` 放大的数值存在性证明。
