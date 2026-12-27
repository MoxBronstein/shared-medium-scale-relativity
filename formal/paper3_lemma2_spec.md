# Paper 3 Lemma 2 形式化规格：$U(1)$ 同轴赤道断纠缠不可行引理

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Lemma~\ref{lem:u1_disentangle}`，第 277–298 行；相关定义见第 80–110 行与第 269–272 行）。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + 形式化边界说明。  
> **硬边界**：以下仅标注形式化时需要显式补全的隐含前提与作用域边界；**不构成对原论文正确性的裁决**，一切结论差异须由人工审校判定。

---

## 第一层：约定（Conventions）

1. **计算基与升降算子约定**：对照 `manuscript_en.tex` 第 86 行，$\sigma^z|0\rangle = +|0\rangle$、$\sigma^z|1\rangle = -|1\rangle$，$\sigma^+ = |0\rangle\langle 1|$、$\sigma^- = |1\rangle\langle 0|$。双格点键 $(5,6)$ 的计算基按字典序排列为 `(|00⟩, |01⟩, |10⟩, |11⟩)`（对应 `Fin 4` 的 `0, 1, 2, 3`）。
2. **键动能算子与 DFS 逻辑 Pauli 算子约定**：对照第 104–109 行与第 278 行：
   - $\hat{B}_{56} = \sigma_5^+\sigma_6^- + \sigma_5^-\sigma_6^+ = |01\rangle\langle 10| + |10\rangle\langle 01|$；
   - 死核投影 $\hat{P}_{\mathrm{even}} = |00\rangle\langle 00| + |11\rangle\langle 11|$（局域荷 $n_{56} \in \{0,2\}$）；
   - 活性奇宇称 DFS 投影 $\hat{P}_{\mathrm{odd}} = |01\rangle\langle 01| + |10\rangle\langle 10|$（局域荷 $n_{56} = 1$）；
   - 逻辑 $X$ 本征态 $|+_{X,L}\rangle = \frac{1}{\sqrt{2}}(|01\rangle + |10\rangle)$、$|-_{X,L}\rangle = \frac{1}{\sqrt{2}}(|01\rangle - |10\rangle)$；
   - 逻辑 $Y$ 本征态 $|\pm_{Y,L}\rangle = \frac{1}{\sqrt{2}}(|01\rangle \pm i|10\rangle)$。
3. **赤道积态约定**：对照第 287 行，$|\phi, \phi'\rangle = \frac{1}{2}(|0\rangle + e^{i\phi}|1\rangle) \otimes (|0\rangle + e^{i\phi'}|1\rangle)$；特别地 $|+_x, \pm_y\rangle$ 对应 $\phi = 0, \phi' = \pm \pi/2$。
4. **Concurrence 与行列式关系**：对照第 289–295 行，对未归一化双比特纯态振幅矩阵 $C^{(b)} \in \mathbb{C}^{2\times 2}$，有 $p_b\, C(|\psi_{S_1 S_2}^{(b)}\rangle) = 2|\det C^{(b)}|$；对 $U_2$ 前的 $S_1 \cup \{5,6\}$ 纯态在 $\{|+_{X,L}\rangle, |-_{X,L}\rangle\}$ 基下的振幅矩阵 $\begin{pmatrix}u_0 & v_0 \\ u_1 & v_1\end{pmatrix}$，有 $C^{(\mathrm{pre})}_{S_1,56} = 2|u_0 v_1 - u_1 v_0|$。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | Lean 4 / Mathlib 映射 |
| :--- | :--- | :--- | :--- |
| $\hat{B}_{56}$ | $\mathbb{C}^{4\times 4}$ | 双格点键动能算子 / 逻辑 $\hat{X}^L_{56}$ | `B56 : Matrix (Fin 4) (Fin 4) ℂ` |
| $\hat{P}_{\mathrm{odd}}, \hat{P}_{\mathrm{even}}$ | $\mathbb{C}^{4\times 4}$ | 奇/偶宇称正交投影 | `Podd`, `Peven : Matrix (Fin 4) (Fin 4) ℂ` |
| $\|\pm_{X,L}\rangle$ | $\mathbb{C}^4$ | $\hat{B}_{56}$ 的 $\pm 1$ 本征态 | `ketPlusXL`, `ketMinusXL : Fin 4 → ℂ` |
| $\|\phi, \phi'\rangle$ | $\mathbb{C}^4$ | 双格点赤道积态 | `equatorialProd (φ φ' : ℝ) : Fin 4 → ℂ` |
| $\theta$ | $\mathbb{R}$ | 键门 $U_2^{\mathrm{bond}}(\theta)$ 耦合角 | `θ : ℝ` |
| $u_0, v_0, u_1, v_1$ | $\mathbb{C}$ | $U_2$ 前 $S_1 \cup \{5,6\}$ 纯态振幅 | `u₀ v₀ u₁ v₁ : ℂ` |
| $\alpha, \beta$ | $\mathbb{C}$, $\|\alpha\|^2 + \|\beta\|^2 = 1$ | $n_{56}=1$ 测量基矢 $\|b\rangle = \alpha\|+_{X,L}\rangle + \beta\|-_{X,L}\rangle$ | `α β : ℂ` (含 `hnorm : ‖α‖^2 + ‖β‖^2 = 1`) |
| $C^{(b)}$ | $\mathbb{C}^{2\times 2}$ | 投影至 $\|b\rangle$ 后的未归一化双比特振幅矩阵 | `condAmpMatrix (θ : ℝ) (u₀ v₀ u₁ v₁ α β : ℂ) : Matrix (Fin 2) (Fin 2) ℂ` |
| $C^{(\mathrm{pre})}_{S_1,56}$ | $\mathbb{R}_{\ge 0}$ | $U_2$ 前二体纯态 concurrence $2\|u_0 v_1 - u_1 v_0\|$ | `preConcurrence u₀ v₀ u₁ v₁ : ℝ` |
| $p_b C(\|\psi^{(b)}\rangle)$ | $\mathbb{R}_{\ge 0}$ | 加权条件 concurrence $2\|\det C^{(b)}\|$ | `weightedConcurrence θ u₀ v₀ u₁ v₁ α β : ℝ` |

---

## 第三层：命题（Proposition）与七类前提清单

### 核心命题（对照 `lem:u1_disentangle`）
1. **死核湮灭（Part 1）**：$\hat{B}_{56}$ 在 $|00\rangle, |11\rangle$ 上严格为零（$\hat{B}_{56} \hat{P}_{\mathrm{even}} = 0$），且 $\hat{B}_{56}^2 = \hat{P}_{\mathrm{odd}}$、$\hat{P}_{\mathrm{odd}} + \hat{P}_{\mathrm{even}} = \id_4$。
2. **同轴赤道投影与不可行（Part 2）**：
   - 对任意 $\phi \in \mathbb{R}$，$\hat{P}_{\mathrm{odd}}|\phi, \phi\rangle = \frac{1}{\sqrt{2}} e^{i\phi}|+_{X,L}\rangle$ 且 $\hat{P}_{\mathrm{odd}}|\phi, \phi + \pi\rangle = -\frac{1}{\sqrt{2}} e^{i\phi}|-_{X,L}\rangle$；
   - $\hat{B}_{56}|+_{X,L}\rangle = +|+_{X,L}\rangle$，$\hat{B}_{56}|-_{X,L}\rangle = -|-_{X,L}\rangle$；
   - 当 $|\alpha|\cdot|\beta| = 0$（即同轴基 $\pm_{X,L}$）时，$\det C^{(b)} = 0$，加权 concurrence 恒为 $0$。
3. **行列式—concurrence 闭式恒等式与正交基求和（Part 3，Eq. 12）**：
   - $\det C^{(b)} = -i \sin(2\theta)\,\alpha^*\beta^*(u_0 v_1 - u_1 v_0)$；
   - 对满足 $|\alpha|^2 + |\beta|^2 = 1$ 的正交基对 $\{|b_+\rangle, |b_-\rangle\}$（其中 $|b_+\rangle = \alpha|+_{X,L}\rangle + \beta|-_{X,L}\rangle$、$|b_-\rangle = -\beta^*|+_{X,L}\rangle + \alpha^*|-_{X,L}\rangle$），
     $$\sum_{b\in\{b_+,b_-\}} p_b\, C(|\psi_{S_1 S_2}^{(b)}\rangle) = |\sin(2\theta)|\,(2|\alpha||\beta|)\,C^{(\mathrm{pre})}_{S_1,56};$$
   - 对 $Z_{\mathrm{rest}} + X_5 Y_6$ 测量，$|+_x, \pm_y\rangle$ 在 $\hat{P}_{\mathrm{odd}}$ 下的归一化投影为 $\frac{1}{\sqrt{2}}(|01\rangle \pm i|10\rangle) = |\pm_{Y,L}\rangle$，在 $|+_{X,L}\rangle, |-_{X,L}\rangle$ 基下满足 $|\alpha| = |\beta| = 1/\sqrt{2}$，故 $2|\alpha||\beta| = 1$，精确取等 $|\sin(2\theta)| C^{(\mathrm{pre})}_{S_1,56}$，并在 $\theta = \pi/4$ 处饱和为 $C^{(\mathrm{pre})}_{S_1,56}$。

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化显式补全 / 标注 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 复希尔伯特空间与实角度 $\phi, \theta \in \mathbb{R}$ | 显式声明 `φ θ : ℝ`，振幅矩阵元与相位因子均为 `ℂ` |
| **2. 维度（Dimension）** | 隐含总链长支持键 $(1,2)$ 与 $(5,6)$ 互不相交（$L \ge 7$） | **关键缺口 1**：原文在 $L=8$ 几何中直写 $(1,2)$ 与 $(5,6)$，未在引理声明中显式写出键不相交与最小链长假设；本 Lean 文件抽象至局域双格点子空间 `Fin 4` 与探测比特 `Fin 2`，故需在物理建模层补充 `L ≥ 7` 与两键无重叠 |
| **3. 正则性（Regularity）** | 依赖 $|b\rangle$ 与 $\{|b_+\rangle, |b_-\rangle\}$ 归一化、以及 `U_2` 前态为单荷扇区纯态 | **关键缺口 2**：`p_b C(|ψ^{(b)}⟩) = 2|det C^{(b)}|` 仅对**纯态**（单一总荷扇区 $Q$ 下的归一化态）成立；有限温 $\beta < \infty$ 混合态不再满足该等式（原文在证明末尾定性说明 $\bar{C}_{XY} < \bar{C}_Z$） |
| **4. 量词顺序（Quantifiers）** | 第 2 款对 $\forall \phi \in [0, 2\pi), \forall \beta, \forall \Delta t$；第 3 款对单 $Q$ 扇区任意纯态与任意正交基对 | 拆分为独立定理，其中 $\phi$ 直接推广至 $\forall \phi \in \mathbb{R}$（无需限制 $[0, 2\pi)$） |
| **5. 边界（Boundary）** | `θ = π/4` 为饱和点；`θ = kπ/2` 时 `sin(2θ) = 0` | 等式对所有 $\theta \in \mathbb{R}$ 成立；`θ = π/4` 饱和为独立推论 |
| **6. 退化（Degeneracy）** | **相位符号与归一常数**：原文第 287 行写 $\hat{P}_{\mathrm{odd}}|\phi, \phi+\pi\rangle$ 投影至 $|-_{X,L}\rangle$（省略了全局相位系数 $-\frac{1}{\sqrt{2}}e^{i\phi}$） | **关键缺口 3**：`equatorialProd φ (φ + π)` 经 `Podd` 投影得到的是 `-(1/√2) * e^{iφ} • ketMinusXL`（与 `|φ, φ⟩` 的 `+(1/√2) * e^{iφ} • ketPlusXL` 相差一个负号全局相位），**物理态相同但不严格相等**，Lean 形式化中必须显式写出该系数 |
| **7. 依赖（Dependencies）** | 依赖 `Complex.exp` 欧拉公式、`Real.sin_two_mul`、`Matrix.det_fin_two` 与 `Complex.norm_mul` | 全部属于标准 Mathlib 实复分析与 `2×2` 矩阵代数，**零抽象接口、零自定义公理** |

---

## 第四层：形式化边界与证明蓝图

### 形式化覆盖边界
- **本文件严格覆盖（0 `sorry`）**：双格点局域子空间 `Fin 4` 上的 $\hat{B}_{56}/\hat{P}_{\mathrm{odd}}/\hat{P}_{\mathrm{even}}$ 代数恒等式、赤道积态 $|\phi,\phi\rangle, |\phi,\phi+\pi\rangle, |+_x, \pm_y\rangle$ 的精确投影、Eq. (12) 条件振幅矩阵行列式恒等式、正交基对加权 concurrence 求和、同轴断纠缠推论以及 $\theta = \pi/4$ 处的 MUB 饱和推论。
- **不在本文件微观覆盖范围内（留待后续多体扩展）**：从完整 $2^{L+2}$ 维哈密顿量 $H_M$ 与吉布斯态 $\rho_M^{(\beta)}$ 的荷守恒交换律 $[H_M, \hat{Q}_M] = 0$ 推出 $M \setminus \{5,6\}$ 测量后的块对角化，以及有限温下 $\bar{C}_{XY} < \bar{C}_Z$ 的一般混合态严格不等式（涉及 Wootters concurrence 嵌套矩阵平方根的凸顶定义）。

### 证明蓝图
1. `B56_sq_eq_Podd`, `B56_mul_Peven_eq_zero`, `Podd_add_Peven_eq_one`：直接 `ext i j; fin_cases i <;> fin_cases j <;> simp [...]`。
2. `B56_mulVec_ketPlusXL`, `B56_mulVec_ketMinusXL`：直接 `ext i; fin_cases i <;> simp [...]`。
3. `Podd_mulVec_coaxial_same`, `Podd_mulVec_coaxial_opp`：利用 `Complex.exp_add` 与 $e^{i\pi} = -1$ 逐分量闭合。
4. `det_condAmpMatrix`：用 `Matrix.det_mul`、`Matrix.det_fin_two` 与 `Complex.exp_sub`/`Complex.sin`（`e^{-2iθ} - e^{2iθ} = -2i sin(2θ)`）严格证出 $-i\sin(2\theta)\alpha^*\beta^*(u_0 v_1 - u_1 v_0)$。
5. `sum_orthonormal_weightedConcurrence`：直接将 `|b_+⟩ = (α, β)` 与 `|b_-⟩ = (-β*, α*)` 相加。
6. `coaxial_zero_concurrence`, `mub_saturated_at_pi_div_four` 与 `xy_prod_projects_to_YL`：直接代值闭合。
