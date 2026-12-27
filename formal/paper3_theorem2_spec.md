# Paper 3 Theorem 2 形式化规格：断键恒等式、反芝诺灾变与先存关联反弹

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Theorem~\ref{thm:zeno_firewall}`，第 234–253 行；相关 Lindblad 方程与分解定义见第 220–233 行）。  
> **与前序引理的依赖**：Theorem 2 不直接引用 Lemma 1 / Lemma 2 / Theorem 1。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + 形式化覆盖边界。  
> **硬边界**：以下仅标注形式化时显式补全的隐含前提与作用域边界；**不构成对原论文正确性的裁决**。

---

## 第一层：约定（Conventions）

1. **投影退相位通道约定**：对照第 237、252 行，设 $\{P_k\}_{k=0}^{m-1}$ 为有限维复矩阵空间 $\mathbb{C}^{n\times n}$ 上的一组完备正交厄米投影（$P_k^\dagger = P_k$、$P_k^2 = P_k$、$\sum_k P_k = \mathbb{I}_n$），定义瞬时中点退相位通道：
   $$\mathcal{P}_C(\rho) = \sum_{k=0}^{m-1} P_k \rho P_k.$$
   在论文中，$m = 4$ 对应 $C = \{3,4\}$ 的四个计算基投影 $P_{z_3, z_4}$。
2. **GKSL Lindblad 耗散子约定**：对照第 222–225 行，对满足厄米对合性 $L^\dagger = L$、$L^2 = \mathbb{I}$ 的跳变算子（如 $\sigma_3^z, \sigma_4^z$），耗散子定义为：
   $$\mathcal{D}[L](\rho) = L\rho L^\dagger - \frac{1}{2}\{L^\dagger L, \rho\} = L\rho L - \rho.$$
3. **二阶有效反芝诺跃迁率约定**：对照第 252 行，$\Gamma_{\mathrm{eff}}(J, \Delta E_{\mathrm{loc}}, \gamma_m) = \frac{J^2 \gamma_m}{\gamma_m^2 + \Delta E_{\mathrm{loc}}^2}$。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | Lean 4 / Mathlib 映射 |
| :--- | :--- | :--- | :--- |
| $P_k$ | `Fin m → Matrix (Fin n) (Fin n) ℂ` | 完备正交厄米投影族（论文取 `m = 4`） | `P : Fin m → Matrix (Fin n) (Fin n) ℂ` |
| $\mathcal{P}_C(\rho)$ | $\sum_k P_k \rho P_k$ | 中点瞬时 $Z$ 基退相位（pinching）通道 | `pinch P ρ : Matrix (Fin n) (Fin n) ℂ` |
| $H_M, H_{\mathrm{diag},C}, H_{\mathrm{hop},\mathrm{cut}}$ | $\mathbb{C}^{n\times n}$ | 总哈密顿量、对角块部分、断键跃迁项 | `H Hdiag Hcut : Matrix (Fin n) (Fin n) ℂ` |
| $\Delta E_{\mathrm{cut}}(\beta)$ | $\mathrm{Tr}[H_M(\mathcal{P}_C(\rho) - \rho)]$ | 瞬时断键能量账单 | `(H * (pinch P ρ - ρ)).trace` |
| $\mathcal{D}[L](\rho)$ | $L\rho L^\dagger - \frac{1}{2}(L^\dagger L \rho + \rho L^\dagger L)$ | GKSL Lindblad 耗散子 | `lindbladD L ρ : Matrix (Fin n) (Fin n) ℂ` |
| $\gamma_m, J, \Delta E_{\mathrm{loc}}$ | $\mathbb{R}$ | 监控率、跃迁强度、局域能级差 | `γ J ΔE : ℝ` |
| $\Gamma_{\mathrm{eff}}$ | $\frac{J^2 \gamma_m}{\gamma_m^2 + \Delta E_{\mathrm{loc}}^2}$ | 二阶有效块间跃迁率 | `gammaEff J ΔE γ : ℝ` |
| $s_3, s_4, s_3', s_4'$ | $\mathbb{R}$ ($\in \{+1, -1\}$) | 格点 $3, 4$ 的 $\sigma^z$ 本征值 | `s₃ s₄ s₃' s₄' : ℝ` |

---

## 第三层：命题（Proposition）与七类前提清单

### 核心命题（对照 `thm:zeno_firewall`）
1. **断键能量恒等式（Part 1，Eq. 10）**：
   - `pinch` 在迹内积下自伴：$\mathrm{Tr}[H \mathcal{P}_C(\rho)] = \mathrm{Tr}[\mathcal{P}_C(H) \rho]$。
   - 若 $H = H_{\mathrm{diag}} + H_{\mathrm{cut}}$，每个 $P_k$ 与 $H_{\mathrm{diag}}$ 对易且 $P_k H_{\mathrm{cut}} P_k = 0$，则 $\mathcal{P}_C(H) = H_{\mathrm{diag}} = H - H_{\mathrm{cut}}$，且对任意矩阵 $\rho$ 有：
     $$\mathrm{Tr}[H(\mathcal{P}_C(\rho) - \rho)] = -\mathrm{Tr}[H_{\mathrm{cut}} \rho].$$
2. **GKSL 耗散子保迹性与 `4γ_m` 衰减率（Eq. 9）**：
   - 对任意 $L, \rho$，$\mathrm{Tr}[\mathcal{D}[L](\rho)] = 0$（保迹性）。
   - 对任意厄米对合 $L$（$L^\dagger = L, L^2 = \mathbb{I}$），$\mathcal{D}[L](\rho) = L\rho L - \rho$。
   - 对同时在格点 $3, 4$ 上翻转的相干矩阵元（$s_3' = -s_3, s_4' = -s_4$, $s_3, s_4 \in \{+1, -1\}$），双格点耗散率为 $\gamma_m[(s_3 s_3' - 1) + (s_4 s_4' - 1)] = -4\gamma_m$。
3. **反芝诺有效跃迁率单峰与双端趋零（Part 2）**：
   - $\Gamma_{\mathrm{eff}}(J, \Delta E, 0) = 0$；
   - 对任意 $\Delta E > 0$ 与 $\gamma \ge 0$，$\Gamma_{\mathrm{eff}}(J, \Delta E, \gamma) \le \Gamma_{\mathrm{eff}}(J, \Delta E, \Delta E) = \frac{J^2}{2\Delta E}$（由 AM–GM 不等式严格证明）；
   - $\lim_{\gamma \to +\infty} \Gamma_{\mathrm{eff}}(J, \Delta E, \gamma) = 0$（`Filter.Tendsto` 严格证明）。

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化显式补全 / 标注 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 复矩阵空间与实参数 $\gamma_m, J, \Delta E_{\mathrm{loc}} \ge 0$ | 显式声明矩阵在 `ℂ` 上、速率参数在 `ℝ` 上 |
| **2. 维度（Dimension）** | 固定 $L = 8, C = \{3,4\}, |C| = 2$（大于或等于 $\Delta_2$ 作用程 `2`） | **关键缺口 1**：强 Zeno 极限下的左右哈密顿量严格退耦合依赖 **`|C| ≥ r_int`**（论文中 `|C| = 2 = r(Δ₂)` 使 `{0,1,2}` 与 `{5,6,7}` 间距 `3 > 2`）；若加入三体或更长程相互作用则该因式分解失效 |
| **3. 正则性（Regularity）** | 证明中直接写出 $\Gamma_{\mathrm{eff}} \sim J^2\gamma_m/(\gamma_m^2 + \Delta E_{\mathrm{loc}}^2)$ 并断言在 $\gamma_m \sim J$ 达峰 | **关键缺口 2**：AM–GM 极值点严格为 **$\gamma_m = \Delta E_{\mathrm{loc}}$**，要求 **`ΔE_loc > 0`**（若 $\Delta E_{\mathrm{loc}} = 0$ 则 $\Gamma_{\mathrm{eff}} = J^2/\gamma_m$ 在 $\gamma_m \to 0^+$ 处发散而无有限峰） |
| **4. 量词顺序（Quantifiers）** | 断键恒等式对所有 $\beta \ge 0$ 成立 | Lean 中 `bond_severing_identity` 甚至对**任意复矩阵 $\rho$**（不限于吉布斯态）成立，结论严格更强 |
| **5. 边界（Boundary）** | $\gamma_m = 0$ 与 $\gamma_m \to +\infty$ | 已分别以 `gammaEff_zero` 与 `gammaEff_tendsto_zero` 严格证明 |
| **6. 退化（Degeneracy）** | $J = 0$ 时 $\Gamma_{\mathrm{eff}} \equiv 0$；$\rho$ 已经与 $P_k$ 对易时 $\Delta E_{\mathrm{cut}} = 0$ | **关键缺口 3**：`pinch P ρ = ρ` 仍满足 Eq. (10)（此时两端皆为 $0$）；`D_nf(∞) > 0` 属于特定有限温相互作用吉布斯态的非零性陈述，未在抽象代数层强行公理化 |
| **7. 依赖（Dependencies）** | 绝热消元（$\gamma_m/J \to \infty$ 有效哈密顿量 $H_{\mathrm{Zeno}} = \mathcal{P}_C(H_M)$）与微扰论 | 绝热消元与 Lindblad 动力学半群极限属重型连续时间扰动理论，本文件将精确代数/迹/保迹/衰减率/单峰极限核心与物理微扰近似严格分层 |

---

## 第四层：形式化边界与证明蓝图

- **本文件严格覆盖（0 `sorry`）**：
  1. 有限维完备正交投影族 `pinch` 的迹自伴性与 **Eq. (10) 断键能量恒等式**；
  2. GKSL `lindbladD` 的无条件保迹性、厄米对合化简以及双格点 `4γ_m` 退相干率；
  3. 二阶有效反芝诺跃迁率 `gammaEff` 的零点、AM–GM 精确峰值（`γ = ΔE`）以及 `γ → +∞` 零极限（`Filter.Tendsto`）。
- **不在本文件微观覆盖范围内**：绝热消元的严格算子范数收敛速率、有限温相互作用链 `D_nf(∞) > 0` 的数值/非微扰存在性证明，以及猝灭激波 `A_{m→2}(Δt) > 0` 的具体时间演化轨迹。
