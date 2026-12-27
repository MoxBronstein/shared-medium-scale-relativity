# Paper 3 Theorem 1 形式化规格：无限温边界、双尾迹分裂与 FDT–ETH $1/L$ 永久热漂移

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Theorem~\ref{thm:fdt_eth}`，第 187–204 行；相关定义见第 80–160 行）。  
> **与前序引理的依赖**：Theorem 1 不直接引用 Lemma 1 或 Lemma 2；但本文件在证明 `A_caus = (1/2)|δu|` 时复用了 `paper3_lemma1.lean` 中已验证的具体 `hermitianTraceNorm` 实现。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + 形式化覆盖边界。  
> **硬边界**：以下仅标注形式化时显式补全的隐含前提与作用域边界；**不构成对原论文正确性的裁决**。

---

## 第一层：约定（Conventions）

1. **无限温态与幺正不变性约定**：对照第 91、190、201 行，$\beta = 0$ 时吉布斯态为 $\rho_M^{(0)} = 2^{-L}\mathbb{I}_M$，任一分支幺正演化 $W$ 满足 $W W^\dagger = \mathbb{I}$。
2. **单格点自旋翻转对称性约定**：对照第 86、201 行，Pauli 矩阵取 $\sigma^z = \mathrm{diag}(1, -1)$、$\sigma^x = \begin{pmatrix}0 & 1 \\ 1 & 0\end{pmatrix}$。单格点约化密度矩阵 $\rho \in \mathbb{C}^{2\times 2}$ 满足 $\mathrm{Tr}\,\rho = 1$、$\sigma^z \rho \sigma^z = \rho$（对角）与 $\sigma^x \rho \sigma^x = \rho$（翻转不变）。
3. **纯退相位 Choi 态差阵与迹范数约定**：对照第 203 行，在支撑子空间 $\{|00\rangle, |11\rangle\}$ 上，$\mathcal{J}_2 - \mathcal{J}_1 = \frac{1}{2}\begin{pmatrix}0 & \delta u \\ \delta u^* & 0\end{pmatrix}$，其中迹范数定义为具体厄米特征值绝对值之和 `hermitianTraceNorm A hA := ∑ i, |hA.eigenvalues i|`。
4. **吉布斯系综与热响应导数约定**：对照第 191–195、203 行，在离散有限能谱 $\{E_k\}_{k=0}^{d-1} \subset \mathbb{R}$ 上，配分函数 $Z(\beta) = \sum_k e^{-\beta E_k}$，可观测量 $O_k \in \mathbb{C}$ 的热期望为 $\langle O\rangle_\beta = Z(\beta)^{-1} \sum_k O_k e^{-\beta E_k}$，能量方差与复协方差定义为：
   $$\mathrm{Var}_\beta(H) = \langle H^2\rangle_\beta - \langle H\rangle_\beta^2, \qquad \mathrm{Cov}_\beta(O, H) = \langle O H\rangle_\beta - \langle O\rangle_\beta \langle H\rangle_\beta.$$

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | Lean 4 / Mathlib 映射 |
| :--- | :--- | :--- | :--- |
| $L$ | $\mathbb{N}$, $L > 0$ | 一维自旋链格点数（热容尺度） | `L : ℕ` (含 `hL : 0 < L`) |
| $\rho_M^{(0)}$ | $2^{-L} \mathbb{I}_M$ | $\beta = 0$ 无限温最大混合态 | `(c : ℂ) • (1 : Matrix (Fin n) (Fin n) ℂ)` |
| $\sigma^z, \sigma^x$ | $\mathbb{C}^{2\times 2}$ | 单格点 Pauli 矩阵 | `pauliZ`, `pauliX : Matrix (Fin 2) (Fin 2) ℂ` |
| $\delta u$ | $\mathbb{C}$ | 键能相干算子期望差 $\langle \hat{U}_{\mathrm{eff}}\rangle_{\rho_M(\Delta t)} - \langle \hat{U}_{\mathrm{eff}}\rangle_\beta$ | `δu : ℂ` |
| $\mathcal{J}_2 - \mathcal{J}_1$ | $\mathbb{C}^{2\times 2}$ 厄米矩阵 | 纯退相位支撑上的 Choi 态差阵 | `bondChoiDiff δu : Matrix (Fin 2) (Fin 2) ℂ` |
| $E_k$ | `Fin d → ℝ` | 有限维哈密顿量本征能量 | `E : Fin d → ℝ` |
| $O_k$ | `Fin d → ℂ` | 能量本征基对角元 $\langle E_k \| \hat{U}_{\mathrm{eff}} \| E_k \rangle$ | `O : Fin d → ℂ` |
| $Z(\beta)$ | $\sum_k e^{-\beta E_k} \in \mathbb{R}_{>0}$ | 有限维正则配分函数 | `gibbsZ E β : ℝ` |
| $E_{\mathrm{eq}}(\beta)$ | $\langle H \rangle_\beta \in \mathbb{R}$ | 平衡态内能 | `gibbsEnergy E β : ℝ` |
| $\langle O \rangle_\beta$ | $\mathbb{C}$ | 复可观测量（如非厄米 $\hat{U}_{\mathrm{eff}}$）热期望 | `gibbsExpectC E O β : ℂ` |
| $\mathrm{Var}_\beta(H)$ | $\mathbb{R}_{\ge 0}$ | 能量方差 | `gibbsVar E β : ℝ` |
| $\mathrm{Cov}_\beta(O, H)$ | $\mathbb{C}$ | 非厄米能量协方差 | `gibbsCovC E O β : ℂ` |
| $A_{\mathrm{lin}}, \mathcal{K}(\beta)$ | $\mathbb{R}_{\ge 0}$ | 线性 FDT 永久热漂移及其 $O(1)$ 系数 | `Alin`, `Kconst : ℝ` |

---

## 第三层：命题（Proposition）与七类前提清单

### 核心命题（对照 `thm:fdt_eth`）
1. **无限温幺正不变性（Part 1a）**：任意幺正矩阵 $W$（$W W^\dagger = \mathbb{I}$）保持任意标量单位阵 $c\mathbb{I}$ 不变（$W(c\mathbb{I})W^\dagger = c\mathbb{I}$）。
2. **自旋翻转对称性屏蔽（Part 1b）**：任意满足 $\mathrm{Tr}\,\rho = 1$、$\sigma^z \rho \sigma^z = \rho$、$\sigma^x \rho \sigma^x = \rho$ 的 $2\times 2$ 复矩阵 $\rho$ 必为最大混合态 $\frac{1}{2}\mathbb{I}_2$。
3. **键能 Choi 差阵迹距离闭式公式（Part 2a）**：对任意 $\delta u \in \mathbb{C}$，$\frac{1}{2}\left\|\frac{1}{2}\begin{pmatrix}0 & \delta u \\ \delta u^* & 0\end{pmatrix}\right\|_1 = \frac{1}{2}|\delta u|$（基于具体 `hermitianTraceNorm` 证得，含 $\delta u = 0$ 退化分支）。
4. **吉布斯系综精确导数恒等式（Part 2b）**：对任意非空有限能谱 `d ≥ 1` 与任意 $\beta \in \mathbb{R}$：
   $$\frac{\mathrm{d}}{\mathrm{d}\beta} E_{\mathrm{eq}}(\beta) = -\mathrm{Var}_\beta(H), \qquad \frac{\mathrm{d}}{\mathrm{d}\beta} \langle O \rangle_\beta = -\mathrm{Cov}_\beta(O, H).$$
5. **线性 FDT 标度恒等式（Part 2c，Eq. 8）**：若 $\Delta E_{O_1} \ge 0$、$\mathrm{Var}_\beta(H) \neq 0$、$L > 0$，且定义 $\delta\beta = -\Delta E_{O_1}/\mathrm{Var}_\beta(H)$、$\delta\langle O\rangle = -\delta\beta \cdot \mathrm{Cov}_\beta(O, H)$、$A_{\mathrm{lin}} = \frac{1}{2}|\delta\langle O\rangle|$，则：
   $$A_{\mathrm{lin}} = \frac{\Delta E_{O_1}}{2}\,\frac{|\mathrm{Cov}_\beta(O, H)|}{\mathrm{Var}_\beta(H)} = \frac{\mathcal{K}(\beta)}{L}.$$

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化显式补全 / 标注 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 复矩阵空间、实逆温度 $\beta \ge 0$ 与非厄米 $\hat{U}_{\mathrm{eff}}$ | 显式声明 `E : Fin d → ℝ`, `O : Fin d → ℂ`, `β : ℝ`，保留 `O` 的复值非厄米性 |
| **2. 维度（Dimension）** | 有限维希尔伯特空间 $d = 2^L \ge 1$ | **关键缺口 1**：吉布斯配分函数 $Z(\beta) > 0$ 要求希尔伯特空间维度非空（`hd : 0 < d`），若 `d = 0` 则 `Z(β) = 0` 导致除零；热力学 $1/L$ 标度要求 `hL : 0 < L` |
| **3. 正则性（Regularity）** | 证明直接写出 $\delta\beta = -\Delta E_{O_1}/\mathrm{Var}_\beta(H)$ | **关键缺口 2**：原文未在定理声明中显式写出 **`Var_β(H) ≠ 0`**（等价于哈密顿量非纯标量阵，至少存在两个不同能级 $E_i \neq E_j$）。在 Lean 中已显式补入 `hvar : gibbsVar E β ≠ 0` |
| **4. 量词顺序（Quantifiers）** | 第 1 款对 $\beta = 0$ 及所有 $\Delta t$；第 2 款固定 $\beta$ 取线性响应阶 | `HasDerivAt` 对任意 $\beta \in \mathbb{R}$ 成立（不限于 $\beta \ge 0$）；线性响应等式针对 $\Delta E \ge 0$ 显式成立 |
| **5. 边界（Boundary）** | `δu = 0` 与 `β = 0` | `bondChoiDiff_trace_dist` 按 `δu = 0` 与 `δu ≠ 0` 分情况处理，无除零风险 |
| **6. 退化（Degeneracy）** | 简并能谱与 `Var_β(H) = 0` | `gibbsEnergy_hasDerivAt` 与 `gibbsExpectC_hasDerivAt` 对任意简并能谱无条件成立；`Alin` 分式要求 `Var_β(H) ≠ 0`（可通过 `gibbsVar_nonneg` 验证其非负性） |
| **7. 依赖（Dependencies）** | ETH（对角系综≈吉布斯态）与短程热聚类（$\mathrm{Cov}_\beta = \mathcal{O}(1)$） | **关键缺口 3**：Part 2 的 `A_diag ≈ A_ETH` 依赖物理假设 ETH（本征态热化假说），Part 3 的混沌链长时涨落压制亦属物理/数值性质；本 Lean 文件严格把**数学可证明的精确部分**（幺正不变性、对称屏蔽、迹距离闭式、吉布斯导数、FDT 线性比率）与 **ETH/聚类物理输入**解耦，不将未经证明的物理假说伪装成 Lean 公理 |

---

## 第四层：形式化边界与证明蓝图

- **本文件严格覆盖（0 `sorry`）**：Part 1 的幺正不变性与 $\sigma^z/\sigma^x$ 对称性屏蔽；Part 2 的键能 Choi 差阵迹距离闭式 $\frac{1}{2}|\delta u|$、有限维吉布斯配分函数正性、能量期望与复可观测量期望的精确 $\beta$ 导数（`-\mathrm{Var}_\beta(H)` 与 `-\mathrm{Cov}_\beta(O,H)`）、方差非负性以及 Eq. (8) 的线性 FDT 恒等式。
- **不在本文件微观覆盖范围内**：从多体局域哈密顿量出发的 ETH 假设（`A_diag ≈ A_ETH`）、短程热聚类常数界（$\mathcal{K}(\beta) = \mathcal{O}(1)$）以及 Part 3 可积链与混沌链长时涨落比数值比较。
