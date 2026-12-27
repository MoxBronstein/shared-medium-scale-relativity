# Paper 3 Theorem 3 形式化规格：无信号转译、空间阈值、反向基底反转与广延通信账单

> **来源论文**：`shared-medium-scale-relativity/papers/shared_medium/manuscript_en.tex`（`Theorem~\ref{thm:remainder_translation}`，第 316–332 行；相关定义见第 269–272 行）。  
> **与前序引理的依赖**：Theorem 3 在论证 `bond`  COUPLING 的 `Z`-基死核零纠缠与有限温 $Z \leftrightarrow X$ 反转时直接引用 **Lemma 2（`lem:u1_disentangle`）**。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账 + 形式化覆盖边界。  
> **硬边界**：以下仅标注形式化时显式补全的隐含前提与作用域边界；**不构成对原论文正确性的裁决**。

---

## 第一层：约定（Conventions）

1. **完备投影测量与无信号平均**：对照第 319、331 行，测量基 $\{\Pi_k\}_{k=0}^{K-1}$ 满足完备性 $\sum_k \Pi_k = \mathbb{I}$。
2. **随机幺正（unital）通道**：对照第 331 行，随机幺正通道定义为 $\Phi(\rho) = \sum_i w_i U_i \rho U_i^\dagger$，其中 $w_i \ge 0, \sum_i w_i = 1, U_i U_i^\dagger = \mathbb{I}$。
3. **Shannon 通信熵（比特）**：对照第 271、326、331 行，$H(K) = -\sum_{k=0}^{K-1} p_k \log_2 p_k = -\sum_k p_k \frac{\ln p_k}{\ln 2}$（约定 $0 \ln 0 = 0$，Mathlib 中 `Real.log 0 = 0` 天然满足）。
4. **PPT 见证者**：对任意有限维线性见证算子 $W$，态 $\rho$ 满足 $\mathrm{Tr}(W \rho) \ge 0$ 时视为未违反该见证。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 论文符号 | 数学定义 / 空间 | 物理/逻辑角色 | Lean 4 / Mathlib 映射 |
| :--- | :--- | :--- | :--- |
| $\Pi_k$ | `Fin K → Matrix (Fin m) (Fin m) ℂ` | 完备投影测量算符族 | `Π : Fin K → Matrix (Fin m) (Fin m) ℂ` |
| $w_i, U_i$ | $w_i \in \mathbb{R}_{\ge 0}$, $U_i \in U(n)$ | 随机幺正通道权重与幺正算子 | `w : Fin r → ℝ`, `U : Fin r → Matrix (Fin n) (Fin n) ℂ` |
| $\Phi(\rho)$ | $\sum_i w_i U_i \rho U_i^\dagger$ | 介后随机幺正 CPTP 通道 | `randomUnitary w U ρ` |
| $p_k$ | `Fin K → ℝ` ($\ge 0, \sum p_k = 1$) | 测量结果概率分布 | `p : Fin K → ℝ` |
| $H(K)$ | $-\sum_k p_k \log_2 p_k \in \mathbb{R}$ | 经典广播通信账单（比特） | `shannonBits p : ℝ` |
| $L, K$ | $L > 0$, $K = 2^L$ | 自旋链长与全链 $Z$ 基结果数 | `L : ℕ`, `K = 2 ^ L` |

---

## 第三层：命题（Proposition）与七类前提清单

### 核心命题（对照 `thm:remainder_translation`）
1. **无信号平均与凸保持性（Part 1）**：
   - 完备投影满足 $\sum_k \mathrm{Tr}(\Pi_k X) = \mathrm{Tr}(X)$ 与 $\sum_k \Pi_k X = X$；
   - 对任意概率分布 $p_k \ge 0, \sum_k p_k = 1$ 与见证算子 $W$，若每个分支 $\mathrm{Tr}(W\rho_k) \ge 0$，则无条件平均态 $\sum_k p_k \rho_k$ 满足 $\mathrm{Tr}(W\sum_k p_k\rho_k) \ge 0$。
2. **随机幺正通道的 unital 与保迹性（Part 3 前置）**：
   - 对 $w_i \ge 0, \sum_i w_i = 1, U_i U_i^\dagger = \mathbb{I}, U_i^\dagger U_i = \mathbb{I}$，有 $\Phi(\mathbb{I}) = \mathbb{I}$ 且 $\mathrm{Tr}(\Phi(\rho)) = \mathrm{Tr}(\rho)$。
3. **Shannon 通信熵双边不等式与广延密度坍缩（Part 3）**：
   - $0 \le H(K) \le \log_2 K$（由 $\ln x \le x - 1$ 严格证明）；
   - 当 $K = 2^L$ 时，$H_Z(K) \le L$；
   - 若 $c_{\mathrm{low}} \cdot L \le H_Z(K) \le L$（$L > 0$），则 $c_{\mathrm{low}} \le H_Z(K)/L \le 1$。

### 七类前提逐项核查

| 类别 | 原文陈述状态 | Lean 形式化显式补全 / 标注 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | 复矩阵空间、概率分布 $p_k \ge 0$、实熵（比特） | 显式声明 `p : Fin K → ℝ`, `hp : ∀ k, 0 ≤ p k`, `hsum : ∑ k, p k = 1` |
| **2. 维度（Dimension）** | 全链 $Z$ 基读出隐含 $K = 2^L$ 与 $L > 0$ | **关键缺口 1**：熵上界 `H(K) ≤ log₂ K` 要求 **`0 < K`**（`K = 0` 时 `log₂ 0 = 0` 虽不报错但不存在概率分布）；密度 $H_Z(K)/L$ 要求 **`0 < L`** |
| **3. 正则性（Regularity）** | 隐含 $0 \log_2 0 = 0$ 连续延拓约定 | Lean 中 `Real.log 0 = 0`，但证明 `log x ≤ x - 1` 时必须按 `p k = 0` 与 `0 < p k` 分情况处理 |
| **4. 量词顺序（Quantifiers）** | 第 1 款对任意测量子集 $A_m$ 与基底 $\{\Pi_k\}$；第 3 款固定 $d, \Delta t, \beta$ 扫描 $L$ | 无信号恒等式与熵界对所有有限 `K, L` 无条件成立 |
| **5. 边界（Boundary）** | 确定性分布（某个 $p_k = 1$）与均匀分布（$p_k = 1/K$） | 确定性分布 $H = 0$；均匀分布取满上界 $\log_2 K$ |
| **6. 退化（Degeneracy）** | `∑ k, p k = 1` 自动排除全零分布 | 已由 `hsum` 排除 |
| **7. 依赖（Dependencies）** | Part 1 的 $N_m \ge L/2$ 空间阈值与 Part 2 的 $Z\leftrightarrow X$ 反转/ESD 阈值依赖具体有限尺寸多体哈密顿量谱与数值演化 | **关键缺口 2**：论文中 `N_m = 4 (L/2)` 阈值、`β ≤ 0.5 / 0.3` ESD 阈值及「每个 unital CPTP 通道使冯·诺依曼熵不减」（Klein 不等式 / 量子 Pinsker 不等式）属于具体数值结论或较重的矩阵对数凹性理论，本文件将精确可证的代数/无信号/随机幺正/香农熵上界核与物理数值结论严格分层，不将后者写成 Lean 公理 |

---

## 第四层：形式化边界与证明蓝图

- **本文件严格覆盖（0 `sorry`）**：完备投影无信号迹平均、凸见证保持性、随机幺正通道的 unital 与保迹性、Shannon 比特熵非负性、Gibbs 上界 $H(K) \le \log_2 K$、$K = 2^L$ 特例 $H_Z(K) \le L$ 以及广延密度双边坍缩 $c_{\mathrm{low}} \le H_Z(K)/L \le 1$。
- **不在本文件微观覆盖范围内**：von Neumann 熵 $S(\Phi(\rho)) \ge S(\rho)$ 的算子单调/凹性证明（涉及矩阵对数）、具体 $L=8, 10$ 自旋链的 $N_m$ 阈值与 $Z \leftrightarrow X$ 反转数值比值。
