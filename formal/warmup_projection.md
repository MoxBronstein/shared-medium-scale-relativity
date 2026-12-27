# 热身引理形式化规格：幂等自伴算子（正交投影）范数不增不等式

> **用途**：为 `skill/math-formalizer` 与本地 Lean 4 + Mathlib（`v4.37.0-rc2`）的校验闭环提供零 `sorry` 热身实证。  
> **协议**：四层结构（约定 → 对象 → 命题 → 证明）+ 七类前提清单 + 符号台账。

---

## 第一层：约定（Conventions）

1. **数域与内积约定**：设 `𝕜` 为满足 `RCLike 𝕜` 的标量域（涵盖 `ℝ` 与 `ℂ`）。内积记为 `⟪u, v⟫_𝕜`，遵循 Mathlib 惯例（第一变元共轭线性，第二变元线性；实域上为双线性对称正定）。
2. **范数约定**：`‖x‖` 为由内积诱导的范数，满足 `‖x‖^2 = re ⟪x, x⟫_𝕜`。
3. **自伴性约定**：采用内积对称形式 `∀ u v : H, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜`，避免依赖特定版本 `IsSelfAdjoint` 对连续线性算子的桥接引理名。
4. **公理纪律**：不使用 `sorry` 与自定义 `axiom`；末尾通过 `#print axioms` 输出实际依赖公理集合。

---

## 第二层：对象与符号台账（Objects & Symbol Ledger）

| 符号 | 类型 / 空间 | 作用 | Lean 标识符 |
| :--- | :--- | :--- | :--- |
| `𝕜` | `Type*`, `[RCLike 𝕜]` | 实/复标量域 | `𝕜` |
| `H` | `Type*`, `[NormedAddCommGroup H]`, `[InnerProductSpace 𝕜 H]` | 配备内积的向量空间 | `H` |
| `P` | `H →L[𝕜] H` | 连续线性算子（正交投影） | `P` |
| `x` | `H` | 任意输入向量 | `x` |
| `‖P‖` | `ℝ` | 算子范数 `sup_{‖x‖ ≤ 1} ‖P x‖` | `‖P‖` |

---

## 第三层：命题（Proposition）与七类前提清单

### 主命题（`orthogonal_projection_norm_le`）
若 `P : H →L[𝕜] H` 满足幂等性 `∀ x, P (P x) = P x` 与自伴性 `∀ u v, ⟪P u, v⟫_𝕜 = ⟪u, P v⟫_𝕜`，则对任意 `x : H`，
$$\|P x\| \le \|x\|.$$

### 推论（`orthogonal_projection_opNorm_le_one`）
在相同前提下，
$$\|P\| \le 1.$$

### 七类前提逐项核查

| 类别 | 核查内容 | 显式化状态 |
| :--- | :--- | :--- |
| **1. 域（Domain）** | `𝕜` 必须为 `ℝ` 或 `ℂ`（`RCLike 𝕜`），以保证内积诱导范数与 `re ⟪x, x⟫` 非负 | ✅ 已显式 |
| **2. 维度（Dimension）** | 证明仅使用内积正交分解，**不依赖有限维或完备性（Hilbert）假设**，适用于任意内积空间 | ✅ 已弱化为最小前提 |
| **3. 正则性（Regularity）** | 推论 `‖P‖ ≤ 1` 需要 `P` 为连续线性算子（`H →L[𝕜] H`），使算子范数良定义；单点不等式 `‖P x‖ ≤ ‖x‖` 实际上对任意线性算子也成立 | ✅ 已显式（统一用 `→L[𝕜]`） |
| **4. 量词顺序（Quantifiers）** | `h_idem` 与 `h_sa` 对 `∀ u v : H` 全局成立，而非仅对单个 `x` 成立（单点 `P (P x) = P x` 仍足以推 `⟪P x, x - P x⟫ = 0`，但需 `h_sa` 在 `(x, x - P x)` 上成立） | ✅ 已显式 |
| **5. 边界（Boundary）** | 当 `x = 0` 时两边均为 `0`，不等式取等；当 `x ∈ ker P` 时左边为 `0 ≤ ‖x‖` | ✅ 自动涵盖 |
| **6. 退化（Degeneracy）** | `P = 0`（零投影）与 `P = id`（恒等投影）均满足 `h_idem` 与 `h_sa`，无需排除；`H = {0}` 时 `‖P‖ = 0 ≤ 1` | ✅ 无需额外排除 |
| **7. 依赖（Dependencies）** | 仅依赖 Mathlib 内积空间基础引理（`inner_sub_right`, `map_sub`, `norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero`, `ContinuousLinearMap.opNorm_le_bound` 等） | ✅ 零自定义公理 |

---

## 第四层：证明蓝图（Proof Skeleton）

1. **正交性**：对任意 `x : H`，
   `⟪P x, x - P x⟫_𝕜 = ⟪x, P (x - P x)⟫_𝕜 = ⟪x, P x - P (P x)⟫_𝕜 = ⟪x, 0⟫_𝕜 = 0`。
2. **勾股分解**：由于 `x = P x + (x - P x)` 且 `⟪P x, x - P x⟫_𝕜 = 0`，
   `‖x‖^2 = ‖P x‖^2 + ‖x - P x‖^2`。
3. **平方不等式**：由 `0 ≤ ‖x - P x‖^2` 得 `‖P x‖^2 ≤ ‖x‖^2`。
4. **开方**：由 `0 ≤ ‖P x‖` 与 `0 ≤ ‖x‖` 得 `‖P x‖ ≤ ‖x‖`。
5. **算子范数**：应用 `ContinuousLinearMap.opNorm_le_bound P zero_le_one` 并代入 `‖P x‖ ≤ 1 * ‖x‖`。
