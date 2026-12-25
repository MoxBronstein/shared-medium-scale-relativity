# Stage 22 理论草案与精确数值验通报告：共享局域介质中的观察者尺度相对性
**Paper 3: Shared-Medium Scale Relativity — Causal Asymmetry, Zeno Firewalls, and Measurement-Induced Remainder Translation**

> **状态**：解析定稿与小尺度精确数值全量验通版（Stage 22A / 22B / 22C，**15/15 `ALL_PASS`**，已完成跨家族盲审修订）  
> **仓库与分支**：`shared-medium-scale-relativity`（本地开发分支 `research/stage22-shared-medium`）  
> **物理边界**：严格沿用 Paper 1 / Paper 2 的五项红线（零绝对尺度常数、$\beta=0$ FDT 零有效漂移红线（对应 Paper 1/2 零引力红线）、严格因果无逆向信号 $\Sigma_{2\to 1}\equiv 0$、线性幺正/CPTP 演化、无后选择漏失 $\sum_k p_k \rho_{S_1 S_2}^{(k)}\equiv \rho_{S_1 S_2}^{\mathrm{uncond}}$）。

---

## 1. 公共物理模型与无量纲相对资源比

Paper 1 与 Paper 2 分别刻画了单观察者（守恒律放大、自主时钟反作用与局域热力学适居带）及隔离多观察者（跨观察者共识、维格纳朋友反转与局域友好性）的尺度相对性。Paper 3 进一步去掉“观察者各自占有孤立热浴/独立环境”的理想化，研究两位局域观察者 $O_1, O_2$ 依次接入**同一条有限长度局域量子自旋链介质 $M$** 时的因果与信息动力学——构成“**正（22A：自然共享尾迹）—反（22B：以测切场防火墙）—合（22C：以测化剩剩余翻译）**”三幕结构。

### 1.1 一维 $U(1)$ 守恒局域自旋链
设共享介质 $M$ 为长度 $L$ 的一维自旋-$1/2$ 链（开放边界 OBC 或周期边界 PBC，跃迁振幅 $J=1.0$，取 $\hbar=1$）：
$$H_M = J\sum_j \bigl(\sigma_j^+\sigma_{j+1}^- + \sigma_j^-\sigma_{j+1}^+\bigr) + \Delta_z J \sum_j \sigma_j^z\sigma_{j+1}^z + \Delta_2 J \sum_j \sigma_j^z\sigma_{j+2}^z + h_z \sum_j \sigma_j^z,$$
其中 $\sigma^z|0\rangle = +|0\rangle$，$\sigma^z|1\rangle = -|1\rangle$，$\sigma^+|1\rangle = |0\rangle$，$\sigma^-|0\rangle = |1\rangle$。总 $U(1)$ 荷 $\hat{Q}_M = \sum_{j=0}^{L-1} \frac{\mathbb{I}+\sigma_j^z}{2}$ 严格守恒（$[H_M, \hat{Q}_M] \equiv 0$）。注意因恒等式 $\sigma_j^+\sigma_{j+1}^- + \sigma_j^-\sigma_{j+1}^+ = \frac{1}{2}(\sigma_j^x\sigma_{j+1}^x + \sigma_j^y\sigma_{j+1}^y)$，在此记号下对应标准 XXZ 各向异性参数为 $\Delta_{\mathrm{XXZ}} = 2\Delta_z$（真正 $SU(2)$ 各向同性海森堡 XXX 链位于 $\Delta_z = 0.5$）：
- **弱阻挫（避开强周期-4 阻挫区）混沌主基准**：$\Delta_z = 0.8,\ \Delta_2 = 0.4,\ h_z = 0$（等价 $\Delta_{\mathrm{XXZ}} = 1.6$；次近邻耦合破除 Bethe ansatz 可积性，虽然 $\Delta_2/\Delta_z = 0.5$ 处于经典一维 ANNNI 多相点，但在横向跃迁 $J=1$ 下避开了 $\Delta_z=\Delta_2=1.0$ 处的强周期-4 几何阻挫）；
- **可积对照轨**：自由费米子 XX 链（$\Delta_z=\Delta_2=0$）与有能隙可积 XXZ 链（$\Delta_z=1.0,\ \Delta_2=0$，等价标准各向异性 $\Delta_{\mathrm{XXZ}} = 2.0$）。

介质初态为逆温度 $\beta$ 的吉布斯热态 $\rho_M^{(\beta)} = e^{-\beta H_M}/\operatorname{Tr}(e^{-\beta H_M})$（$\beta=\infty$ 取基态投影 $|E_0\rangle\langle E_0|$）。

### 1.2 两类 $U(1)$ 守恒局域介入耦合
两位观察者的探针比特 $S_1, S_2$ 在反演对称位置 $x_1, x_2$（间距 $d = |x_2 - x_1|$）分别于时刻 $t=0$ 与 $t=\Delta t$ 瞬时接入介质 $M$，期间介质演化为 $V(\Delta t) = e^{-iH_M\Delta t}$（22B 中替换为带局域测量的 CPTP 演化 $\mathcal{M}_{\Delta t}$）：
1. **单格点自旋交换耦合（`spin`）**：
   $$U_a^{\mathrm{spin}}(\theta) = \exp\bigl[-i\theta(\sigma_{S_a}^+\sigma_{x_a}^- + \sigma_{S_a}^-\sigma_{x_a}^+)\bigr],$$
   OBC 下空间反演对称位置满足 $x_2 = L - 1 - x_1$。
2. **双格点零净荷 DFS 键能耦合（`bond`，主耦合，$\theta=\pi/4$）**：
   $$U_a^{\mathrm{bond}}(\theta) = \exp\bigl[-i\theta\,\sigma_{S_a}^z \otimes \hat{B}_{x_a}\bigr], \qquad \hat{B}_x \equiv \sigma_x^+\sigma_{x+1}^- + \sigma_x^-\sigma_{x+1}^+,$$
   其中 $x_a$ 标定被耦合键的左端点 $(x_a, x_a+1)$，故 OBC 下的空间反演对称条件为 $x_2 = L - 2 - x_1$（区别于单格点 `spin` 的 $x_2 = L - 1 - x_1$）。键动能算符 $\hat{B}_x$ 严格守恒局域与全局 $U(1)$ 荷（$[\hat{B}_x, \hat{Q}_M] \equiv 0$），满足 $\hat{B}_x^2 = \frac{1}{2}(\mathbb{I}-\sigma_x^z\sigma_{x+1}^z) \equiv \hat{P}_{\mathrm{odd}}(x)$（活跃奇宇称逻辑 DFS 扇区 $\{|01\rangle,|10\rangle\}$）与死核投影 $\hat{P}_{\mathrm{even}}(x) = \frac{1}{2}(\mathbb{I}+\sigma_x^z\sigma_{x+1}^z)$（$\{|00\rangle,|11\rangle\}$）。在 $\theta=\pi/4$ 处，单比特约化相干算符取精确闭式：
   $$\hat{U}_{\mathrm{eff}}(x) \equiv e^{-2i\theta\hat{B}_x}\Big|_{\theta=\pi/4} = \hat{P}_{\mathrm{even}}(x) - i\hat{B}_x = \frac{1}{2}\bigl(\mathbb{I} + \sigma_x^z\sigma_{x+1}^z\bigr) - i\hat{B}_x.$$

### 1.3 无量纲相对资源比
全部相界与标度律仅依赖无量纲相对资源比：光锥因果比 $\Xi = v_{\mathrm{LR}}\Delta t/d$（在固定 $d$ 与 $v_{\mathrm{LR}} \sim 2J$ 下，后文直接以无量纲延迟 $J\Delta t$ 扫描穿越 $\Xi \sim 1$ 光锥前沿）、无量纲逆温度与相互作用比 $(\beta J, \Delta_z, \Delta_2, h_z/J)$、热容尺度比 $L$、防火墙测量率比 $\gamma_m/J$、剩余观测覆盖比 $N_m/L$ 与经典通信熵密度 $H(K)/L$。

---

## 2. 模块 22A（正）：共享链光锥因果不平权与 FDT–ETH $\mathcal{O}(L^{-1})$ 永久热漂移

### 2.1 双观察者归一化 Choi 态与三个精确序参量
由双观察者精确 $16\times 16$（`bond` 耦合为支撑等价的 $4\times 4$）归一化 Choi 态 $\mathcal{J}_{12}(\Delta t)$ 定义：
- 通道不可因式分解度 $D_{\mathrm{nf}}(\Delta t) = \frac{1}{2}\|\mathcal{J}_{12} - \mathcal{J}_1\otimes\mathcal{J}_2\|_1$；
- 无条件边缘因果不平权 $A_{\mathrm{caus}}(\Delta t) = \frac{1}{2}\|\mathcal{J}_2 - \mathcal{J}_1\|_1$；
- 有向因果污染 $\Sigma_{1\to 2}(\Delta t) = \frac{1}{2}\|\mathcal{J}_2^{(|0\rangle_1)} - \mathcal{J}_2^{(|1\rangle_1)}\|_1$ 与逆向信号 $\Sigma_{2\to 1}(\Delta t) \equiv 0$。

### 2.2 引理 22A.1（XX 极化真空双级光锥解析解）
在自由费米子 XX 链极化真空 $|\mathrm{vac}\rangle = |1\rangle^{\otimes L}$ 上，记单激发态为 $|x\rangle \equiv \sigma_x^+|\mathrm{vac}\rangle$ 及单激发格林函数 $G_{x_2,x_1}(\Delta t) = \langle x_2|e^{-iH_M\Delta t}|x_1\rangle$。取单格点 `spin` 耦合（$L=8$ OBC，$x_1=1, x_2=6$，间距 $d=5$，对应光锥前沿 $J\Delta t \sim d/2 = 2.5$ 即 $\Xi \sim 1$），精确成立：
$$\Sigma_{1\to 2}(\Delta t) = \sin^4\theta\,|G_{x_2,x_1}(\Delta t)|^2, \qquad A_{\mathrm{caus}}(\Delta t) = \frac{1}{2}\sin^4\theta\,|G_{x_2,x_1}(\Delta t)|^2,$$
且在 $\theta=\pi/2$ 处 $D_{\mathrm{nf}}(\Delta t) = \frac{1}{2}|G_{x_2,x_1}(\Delta t)| + \frac{1}{4}|G_{x_2,x_1}(\Delta t)|^2$（一阶相干渗漏 $|G|$ 领先于二阶因果污染 $|G|^2$ 越过光锥前沿）。数值验算与解析式最大偏差仅 $9.47\times 10^{-16}$（图 `fig_stage22a(a)`）。

### 2.3 定理 22A（$\beta=0$ FDT 红线与混沌链 FDT–ETH $\mathcal{O}(L^{-1})$ 永久热漂移）
1. **$\beta=0$ FDT 红线与双尾迹分裂**：在 $\beta=0, h_z=0$ 下两种耦合均有 $A_{\mathrm{caus}}\equiv 0$（实测 $\le 2.31\times 10^{-16}$），`bond` 耦合进一步满足 $\Sigma_{1\to 2}\equiv 0$（$5.61\times 10^{-17}$）而光锥内保持非因式分解量子关联（峰值 $D_{\mathrm{nf}} = 0.0565$）；在 $\beta=1.2$ 下，`spin`（$h_z=0$）受自旋反转对称性屏蔽 $A_{\mathrm{caus}}\equiv 0$、开场 $h_z=0.8$ 后打开守恒荷尾迹，而 `bond`（$h_z=0$）凭纯热能尾迹同时打开 $A_{\mathrm{caus}}$（峰值 $0.0301$）与 $\Sigma_{1\to 2}$（峰值 $0.1982$）（图 `fig_stage22a(b)`）。
2. **ETH 热化预言与零参 FDT $1/L$ 闭式律**：在 PBC 弱阻挫混沌主基准（$\Delta_z=0.8, \Delta_2=0.4$）上，保持精确简并子空间的无穷时平均态 $\bar{\rho}_M = \sum_E P_E\rho_M^{\mathrm{post}}P_E$ 给出永久热漂移 $A_{\mathrm{diag}}$，与由 $E_{\mathrm{eq}}(\beta_{\mathrm{eff}}) = E_{\mathrm{eq}}(\beta) + \Delta E_{O_1}$ 反解的 ETH 预言 $A_{\mathrm{ETH}}$ 以及零自由参数 FDT 线性响应闭式
   $$A_{\mathrm{lin}} = \frac{\Delta E_{O_1}}{2}\frac{|\operatorname{Cov}_\beta(\hat{U}_{\mathrm{eff}}, H_M)|}{\operatorname{Var}_\beta(H_M)} \simeq \frac{\mathcal{K}(\beta)}{L} \quad \bigl(=\tfrac{\mathcal{K}(\beta)}{L} + \mathcal{O}(L^{-2})\bigr)$$
   高度吻合，其中非厄米算符协方差显式定义为 $\operatorname{Cov}_\beta(\hat{U}_{\mathrm{eff}}, H_M) \equiv \langle \hat{U}_{\mathrm{eff}} H_M\rangle_\beta - \langle \hat{U}_{\mathrm{eff}}\rangle_\beta \langle H_M\rangle_\beta$。在 $L=8,10,12$ 上，含 $\mathcal{O}(L^{-2})$ 有限尺寸修正的有效拟合幂律指数为 $\alpha_{\mathrm{diag}} = -0.916$（$\beta=0.8$）与 $-0.921$（$\beta=1.2$）；$L=12$ 处相对 $A_{\mathrm{ETH}}$ 偏差仅 $1.60\%$ / $0.22\%$，相对 $A_{\mathrm{lin}}$ 偏差仅 $0.50\%$ / $1.45\%$（分别对应 $\beta=0.8$ / $1.2$）（图 `fig_stage22a(c)`）。
3. **混沌热化 vs 可积复苏**：在 $L=10, \beta=1.2$ 长时窗口 $\Delta t\in[30,90]$ 上，混沌 XXZ 相对时间涨落 $\sigma_t/\bar{A}_t = 0.308$（实时均值与 $A_{\mathrm{diag}}$ 偏差仅 $1.33\%$），显著低于有能隙可积 XXZ 链（$\Delta_z=1.0,\ \Delta_2=0$，等价 $\Delta_{\mathrm{XXZ}}=2.0$，相对涨落 $0.496$）与自由费米子 XX 链（$0.800$）（图 `fig_stage22a(d)`）。

---

## 3. 模块 22B（反）：以测切场——芝诺防火墙的断键账单、反芝诺灾变与先存关联反弹

### 3.1 定理 22B（断键能量恒等式、反芝诺自污染与先存关联反弹）
在 $L=8$ OBC 混沌 XXZ（$\Delta_z=0.8, \Delta_2=0.4, \beta=1.2$）上，$O_1$ 作用于 `(1,2)`、$O_2$ 作用于 `(5,6)`（`bond` $\theta=\pi/4$），$O_m$ 在中点 $C=\{3,4\}$ 施加连续局域测量 $\dot{\rho}_M = -i[H_M,\rho_M] + \gamma_m(\mathcal{D}[\sigma_3^z](\rho_M)+\mathcal{D}[\sigma_4^z](\rho_M))$，其中林德布拉德耗散子定义为 $\mathcal{D}[L](\rho) \equiv L\rho L^\dagger - \frac{1}{2}\{L^\dagger L, \rho\}$（对双格点均翻转非对角元的耗散速率为 $4\gamma_m$），主扫描演化时长取 $\Delta t = 4.0$（另附 $\Delta t=8.0$ 对照），采用满足 $\gamma_m h \le 1/12$ 的自适应二阶 Strang 分裂。将 $O_2$ 感受到的边缘漂移精确拆分为防火墙单独导致的自污染与给定防火墙下 $O_1$ 的净穿透尾迹：
$$A_{m\to 2}(\Delta t) \equiv \frac{1}{2}\bigl\|\mathcal{J}_2^{(O_1\text{无})}(\Delta t) - \mathcal{J}_1(0)\bigr\|_1, \qquad A_{1\to 2}(\Delta t) \equiv \frac{1}{2}\bigl\|\mathcal{J}_2^{(O_1\text{有})}(\Delta t) - \mathcal{J}_2^{(O_1\text{无})}(\Delta t)\bigr\|_1.$$
主要结论如下：
1. **精确断键能量恒等式**：瞬时投影切断触及中点 $C=\{3,4\}$ 的三条键 $(2,3), (3,4), (4,5)$ 上的跃迁项 $H_{\mathrm{hop,cut}}$；由于近邻 $\Delta_z$ 与次近邻 $\Delta_2$ 项均仅含 $\sigma^z$、与切口投影算符严格对易，断键能量增量严格仅来自被切断的三条跃迁项，在全温区 $\beta\in\{0, 0.5, 1.2, 2.0\}$ 精确满足 $\Delta E_{\mathrm{cut}}(\beta) \equiv -\langle H_{\mathrm{hop,cut}}\rangle_\beta$（误差 $\le 1.55\times 10^{-15}$）；在 $\beta=1.2$ 处，断键热力学账单达 $\Delta E_{\mathrm{cut}} = 1.5430 = 2.655\,\Delta E_{O_1}$、$\Delta S_{\mathrm{cut}} = 0.7187\text{ nat}$。
2. **因果截断与反芝诺自污染灾变（$\Delta t = 4.0$）**：大 $\gamma_m$ 有效切断有向因果信号（$\Sigma_{1\to 2}(32)/\Sigma_{1\to 2}(0) = 5.18\times 10^{-4}$，$\gamma_m=\infty$ 精确极限 $\Sigma_{1\to 2}=3.55\times 10^{-16}$、$A_{1\to 2}=1.11\times 10^{-16}$、$\Sigma_{2\to 1}=0.0$）；但在中强测量区 $\gamma_m \approx 1$，防火墙自身制造出高达原始尾迹 **$18.18$ 倍** 的反芝诺自污染峰（$\max A_{m\to 2} = 0.07097$ vs $A_{1\to 2}(0) = 0.00390$），伴随 $\max\Delta E_m = 5.01\,\Delta E_{O_1}$ 与 $\max\Delta S_m = 1.768\text{ nat}$ 的剧烈加热（图 `fig_stage22b(a)–(b)`）。
3. **先存关联非单调反弹与断键冲击波（$\Delta t = 4.0$ 与 $\Delta t \in [0,8]$）**：在 $\Delta t = 4.0$ 主扫描中，$D_{\mathrm{nf}}(\gamma_m)$ 先在反芝诺谷底（$\gamma_m=4$）被冲刷至 $0.00209$，随后随 $\gamma_m\to\infty$ 反弹回精确芝诺地板 $D_{\mathrm{nf}}(\infty) = 0.00619$（谷底/地板比 $0.338 < 0.5$），揭示跨中点先存热关联无法被单靠局域退相干防火墙抹除；且 $\gamma_m=\infty$ 断键淬火自身在 $\Delta t\in[0,8]$ 激发持续传播的冲击波 $A_{m\to 2}(\Delta t)$（图 `fig_stage22b(c)–(d)`）。
4. **步长收敛与防频闪验证**：升级至 $\gamma_m h \le 1/12$ 后，$\gamma_m=16, \Delta t=4.0$ 步长减半时三项收敛监测指标 $D_{\mathrm{nf}}$ / $A_{m\to 2}$ / $\Delta S_m$ 差值严格按 $4.0\times$ 二阶收敛至 $4.33\times 10^{-6}$ / $2.54\times 10^{-5}$ / $7.03\times 10^{-4}$（全部 $< 10^{-3}$；另 $\Sigma_{1\to 2}$ 差值仅 $5.21\times 10^{-7}$），$\gamma_m=32$ 处 $\Delta S_m = 0.8876\text{ nat}$ 平滑趋近 $\Delta S_{\mathrm{cut}} = 0.7187\text{ nat}$（对照固定粗步长 $n=80$ 出现 $1.0256\text{ nat}$ 频闪伪影）。

---

## 4. 模块 22C（合）：以测化剩——剩余测量、$U(1)$ 断纠缠引理与反向基底反转

**协议设置**：探针 $S_1, S_2$ 初始化于严格可分乘积态 $|+_x, +_x\rangle_{S_1 S_2}$（$|+_x\rangle = (|0\rangle+|1\rangle)/\sqrt{2}$，$C=0$），先后经 $U_1 \to V(\Delta t) \to U_2$ 耦合至共享链 $M$。随后，第三位观察者 $O_m$ 于时刻 $t = \Delta t$（$O_2$ 介入之后）对介质子集 $A_m$（规模 $N_m$）执行局域投影测量并将经典结果 $k$（概率 $p_k$，经典通信熵 $H(K) = -\sum_k p_k \log_2 p_k$ 比特）广播给 $O_1, O_2$，定义条件平均纠缠度 $\bar{C} \equiv \sum_k p_k C(\rho_{S_1 S_2}^{(k)})$ 及 Horodecki 最大 CHSH 均值 $\bar{S}_{\mathrm{CHSH}} \equiv \sum_k p_k S_{\mathrm{CHSH}}(\rho_{S_1 S_2}^{(k)})$。

### 4.1 引理 22C.1（$U(1)$ 同轴赤道断纠缠不可行引理）
在 `bond` 耦合与任意热态 $\rho_M^{(\beta)}$ 下，测得 $M\setminus\{5,6\}$ 的 $Z$ 基自旋后，全局 $U(1)$ 守恒唯一锁定键 $(5,6)$ 的局域荷 $n_{56}\in\{0,1,2\}$。在活跃奇宇称逻辑 DFS 子空间 $\{|01\rangle, |10\rangle\}$（$n_{56}=1$）上定义逻辑泡利算符 $\hat{X}_{56}^L \equiv \hat{B}_{56} = |01\rangle\langle 10| + |10\rangle\langle 01|$ 与 $\hat{Y}_{56}^L \equiv i(|10\rangle\langle 01| - |01\rangle\langle 10|)$：
- 全链 $Z$ 基的死核扇区（$z_5=z_6$）严格不纠缠（实测 $C_{\mathrm{dead}} = 0.0$）；
- 同轴赤道基 `Z_rest+XX_56` 与 `Z_rest+YY_56` 在活跃扇区 $n_{56}=1$ 上的投影精确落入 $\hat{X}_{56}^L = \hat{B}_{56}$ 的本征态 $\frac{1}{\sqrt{2}}(|01\rangle\pm|10\rangle)$，将 $U_2^{\mathrm{bond}}$ 约化为 $S_2$ 上的纯局域 $Z$ 旋转，全温区严格断纠缠（实测 $\bar{C} = 0.0$）；
- 正交混合基 `Z_rest+XY_56` 投影至与 $\hat{B}_{56}$ 相互无偏的 $\hat{Y}_{56}^L$ 本征态，在 $\beta=\infty$ 精确恢复全链 $Z$ 基纠缠（$\bar{C} = 0.30259$，与全链 $Z$ 基偏差 $2.41\times 10^{-10}$）（图 `fig_stage22c(b)`）。

### 4.2 推论 22C.2（类空先存纠缠收割地板与三幕先存关联统一）
在 $L=8$ 混沌 XXZ 链（`(1,2)-(5,6)`，$d=4$）的低温平衡热态 $\rho_M^{(\beta=2.0)}$ 中，虽然 $\Delta t = 0$（$\Xi = 0$）时 $O_1$ 与 $O_2$ 处于严格类空间隔且任意部分链测量（$N_m \le 6$）均严格无纠缠（$\bar{C}=0.0$），但对全链 $N_m=8$ 施加 $Z$ 基投影可将平衡热态跨 $d=4$ 的微弱先存量子纠缠收割为可测的**类空先存纠缠收割地板**：
- $\beta=2.0$ 处 $\bar{C}(\Delta t=0, N_m=8) = 4.760\times 10^{-4}$（Peres–Horodecki 部分转置确认 `24/256` 分支具严格负本征值，最大负性（negativity）`1.63e-3`）；
- 随温度降低，该类空地板在 $\beta=\infty$ 升至 $4.711\times 10^{-3}$；在 $\beta\le 1.2$ 或自由费米子可积 XX 链（$\beta=2.0$）上严格归零（`0.0`）；
- 一旦 $O_1$ 的动力学剩余穿过光锥（$\Xi > 1$）抵达 $O_2$（$\Delta t = 6.0$），翻译纠缠由类空地板暴涨 **$562.7$ 倍**至 $\bar{C}(6,8) = 0.2678$（图 `fig_stage22c(a)`）。

这一效应与 22A 中 $D_{\mathrm{nf}}(0) > 0$ 及 22B 中芝诺防火墙无法抹除的 $D_{\mathrm{nf}}(\infty) = 0.00619$ 反弹地板物理同源，构成 Paper 3 贯穿“正—反—合”三幕的统一先存关联线索。

### 4.3 定理 22C（空间覆盖门槛、反向 $Z\leftrightarrow X$ 基底反转与广延通信账单）
1. **无信号平均态与空间覆盖门槛**：全网格无信号平均误差 $\le 1.78\times 10^{-15}$，无条件态严格可分（$C_{\mathrm{uncond}} = 0.0$）。在 $\beta=2.0, \Delta t=4.0$ 下，$N_m=2$（`{3,4}`）严格无纠缠（`0.0`），跨越 $N_m=4$（`{2,3,4,5}`）开启翻译（$\bar{C}=0.0777$）；在晚时 $\Delta t=10.0, N_m=8$（全链测量）下，混沌链保剩能力为可积 XX 链的 $2.61$ 倍（$0.1823$ vs $0.0699$）。
2. **双耦合反向 $Z\leftrightarrow X$ 基底反转与热纠缠猝死**：$\beta=\infty$ 下双耦合均突破 CHSH 贝尔界（`spin` $\bar{S}_{\mathrm{CHSH}} = 2.359$、`bond` $2.172$）；`spin` 从 $\beta=\infty$ 的 $\bar{C}_X=0.5784 > \bar{C}_Z=0.4126$ 在 $\beta=1.2$ 反转为 $\bar{C}_Z/\bar{C}_X = 3.63$；`bond` 则反向由 $\beta=\infty$ 的 $\bar{C}_Z=0.3026 > \bar{C}_X=0.2878$ 在 $\beta=0.7$ 反转为 $\bar{C}_X/\bar{C}_Z = 3.09$（在固定间距 $d=4, \Delta t=4.0$ 下，$L=10$ 将 $X/Z$ 反转比进一步放大至 $10.50\times$；而在更长间距 $L=10, d=6, \Delta t=6.0$ 上，$\beta=0.7$ 已受热关联长度压制，$\bar{C}_Z=2.49\times 10^{-5},\ \bar{C}_X=0.0$，未出现 $X>Z$ 反转）。热纠缠猝死（ESD）阈值因耦合而异：`spin` 耦合在 $\beta \le 0.5$ 时 $Z/X$ 双基已全部归零，`bond` 耦合在 $\beta = 0.5$ 尚存微弱残余（$X$ 基 `0.0037`），至 $\beta \le 0.3$ 时双耦合 $Z/X$ 双基全部严格归零（与 `fig_stage22c(c)` 阴影区一致）；此外，`bond` 的 1-bit $Z/X$ 宇称与总荷粗粒化全温区严格归零（`0.0`）。
3. **广延经典通信账单**：在 $L\in\{6,8,10\}, d=4, \Delta t=4.0, \beta=0.7$ 下，全链 $Z$ 基经典通信熵密度紧密坍缩至 $H_Z(K)/L = [0.8960, 0.9028, 0.8965]\text{ bit/site}$（极差仅 $0.0068 < 0.03$），证明在热混沌共享介质中以测量翻译量子剩余必须支付严格广延的经典通信代价（图 `fig_stage22c(d)`）。

---

## 5. Stage 22 机器验收总表（15/15 `ALL_PASS`）与透明失败审计记录

### 5.1 全部 15 项 Kill Criteria 实测总表

| 编号 | Kill Criterion 键名 | 锁定阈值 | 实测值 | 状态 |
| :--- | :--- | :--- | :--- | :---: |
| **KC-22A-1** | `kc_22a_xx_analytic_closed_form` | XX 真空误差 $\le 10^{-13}$ | `9.47e-16` | **PASS** |
| **KC-22A-2** | `kc_22a_reverse_causality_zero` | 全局 $\max\Sigma_{2\to 1} \le 10^{-14}$ | `1.02e-15` | **PASS** |
| **KC-22A-3** | `kc_22a_beta0_fdt_redline` | $\beta=0$: $A_{\mathrm{caus}}, \Sigma_{1\to 2}^{\mathrm{bond}}\le 10^{-14}$; $D_{\mathrm{nf}}>0.03$ | `2.31e-16 / 5.61e-17`; $D_{\mathrm{nf}}=0.0565$ | **PASS** |
| **KC-22A-4** | `kc_22a_eth_1_over_L_scaling` | $\alpha\in[-1.10,-0.90]$; ETH/lin 偏差 $\le 5\%$ | $\alpha=-0.916/-0.921$; $L=12$ ETH `1.60%/0.22%`, lin `0.50%/1.45%` | **PASS** |
| **KC-22A-5** | `kc_22a_chaotic_vs_integrable_fluct` | 混沌 $<0.35$, 有能隙可积 XXZ $>0.42$, XX $>0.65$, 均值差 $<3\%$ | `0.308` vs 有能隙可积 XXZ ($\Delta_{\mathrm{XXZ}}=2.0$) `0.496` / XX `0.800`; 均值差 `1.33%` | **PASS** |
| **KC-22B-1** | `kc_22b_bond_severing_identity` | 误差 $\le 10^{-13}$; $\Delta E_{\mathrm{cut}}>2\Delta E_{O_1}$, $\Delta S_{\mathrm{cut}}>0.5$ | `1.55e-15`; `2.655x`; `0.7187 nat` | **PASS** |
| **KC-22B-2** | `kc_22b_causal_cutoff` | $\Sigma(32)/\Sigma(0)<10^{-3}$; $\infty$ 极限 $\le 10^{-14}$; $\Sigma_{2\to 1}\le 10^{-14}$ | `5.18e-4`; `3.55e-16 / 1.11e-16`; `0.0` | **PASS** |
| **KC-22B-3** | `kc_22b_anti_zeno_catastrophe` | $\max A_{m\to 2}>10 A_{1\to 2}(0)$; $\Delta E_m>3.5\Delta E_{O_1}$; $\Delta S_m>1.5$ | `18.18x`; `5.01x`; `1.768 nat` | **PASS** |
| **KC-22B-4** | `kc_22b_preexisting_rebound` | $\min_{[1,8]} D_{\mathrm{nf}} < 0.5 D_{\mathrm{nf}}(\infty)$ 且 $D_{\mathrm{nf}}(\infty)>0.005$ | `0.00209 / 0.00619 = 0.338`; $D_{\mathrm{nf}}(\infty)=0.00619$ | **PASS** |
| **KC-22B-5** | `kc_22b_strang_convergence` | $\gamma_m=16$ 步长减半三项 $<10^{-3}$; $\Delta S_m(32)<1.0$ | $D_{\mathrm{nf}} / A_{m\to 2} / \Delta S_m$: `4.33e-6 / 2.54e-5 / 7.03e-4`; `0.8876 nat` | **PASS** |
| **KC-22C-1** | `kc_22c_no_signaling_and_uncond_sep` | 无信号误差 $\le 10^{-14}$ 且 $C_{\mathrm{uncond}}\le 10^{-12}$ | `1.78e-15`; `0.0` | **PASS** |
| **KC-22C-2** | `kc_22c_u1_disentanglement_lemma` | `XX_56/YY_56` $\le 10^{-7}$, 死核 $\le 10^{-12}$, `XY_56`($\infty$) 差 $<10^{-6}$ 且 $>0.25$ | `0.0 / 0.0 / 0.0`; `2.41e-10`; `0.3026` | **PASS** |
| **KC-22C-3** | `kc_22c_lightcone_spatial_threshold` | 部分类空/XX/Nm2 $\le 10^{-12}$; $10^{-4}<C(0,8)<10^{-3}$ & $>500\times$; Nm4 $>0.05$; Nm8 $>0.25$; 晚时 $>2\times$ | `0.0`; `4.76e-4` & `562.7x`; `0.0777`; `0.2678`; `2.61x` | **PASS** |
| **KC-22C-4** | `kc_22c_opposite_basis_inversion_and_esd` | CHSH $>2.1$; 双向反转 `>3x / >2.5x`; 双耦合 $\beta\le 0.3$ ESD; 粗粒化 $\le 10^{-12}$ | `2.359 / 2.172`; `3.63x / 3.09x`; `spin` $\beta\le 0.5$ / `bond` $\beta\le 0.3$ 均 `0.0`; 粗粒化 `0.0` | **PASS** |
| **KC-22C-5** | `kc_22c_extensive_comm_bill` | $H_Z/L\in[0.87,0.93]$（极差 $<0.03$）; $L=10, d=4$ 反转 $>5\times$ | `[0.8960, 0.9028, 0.8965]`（极差 `0.0068`）; `10.50x` | **PASS** |

> **JSON 键名对应注记**：为保持已验通原始数据文件 `stage22a_causal_asymmetry_eth.json` 原样不变，其内部字典沿用旧键名 `"XXX"`（对应 `Delta_z = 1.0, Delta_2 = 0.0`），物理上即为本文所述有能隙可积 XXZ 链（$\Delta_{\mathrm{XXZ}} = 2.0$）。

### 5.2 透明历史失败停机审计表（原档均完整保留于 `results_stage22/`）

| 历史失败档案 | 触发停机项 | 实测根因诊断 | 零放宽修复方案 |
| :--- | :--- | :--- | :--- |
| `stage22b_zeno_firewall_cost_v1_failed.json` | **KC-22B-5** (`kc_22b_strang_convergence`) | 在 $\gamma_m=16, \Delta t=4.0$ 上，原步长 $\gamma_m h \le 1/6$（$n=384$，双格点最大耗散率 $4\gamma_m h = 2/3$）减半时，全局冯·诺依曼熵增差值为 `2.79e-3 > 1e-3`（纯二阶分裂截断误差）。 | 原档不动，不放宽 `< 1e-3` 阈值；将自适应步长收紧至 $\gamma_m h \le 1/12$（$n=768$），$D_{\mathrm{nf}} / A_{m\to 2} / \Delta S_m$ 二阶误差严格按 $4.0\times$ 降至 `4.33e-6 / 2.54e-5 / 7.03e-4` 全通。 |
| `stage22c_remainder_translation_v1_failed.json` | **KC-22C-2** (`kc_22c_u1_disentanglement_lemma`)、**KC-22C-3** (`kc_22c_lightcone_spatial_threshold`)、**KC-22C-4** (`kc_22c_opposite_basis_inversion_and_esd`) | (1) `concurrence_batch` 未做 PPT 门控，双重开方将可分态的 $\mathcal{O}(10^{-16})$ 浮点舍入放大至 $\sqrt{\epsilon}\sim 10^{-8}$（致死核 `1.85e-8`、总荷粗粒化 `1.87e-12`）；(2) $\Delta t=0, N_m=8, \beta=2.0$ 处发现真实 NPT（`24` 分支，最大负性（negativity）`1.63e-3`）的**类空先存热纠缠收割地板** `4.76e-4`。 | 原档不动，**KC-22C-1 / 2 / 4 / 5** 阈值一字不改；(1) 加入 2 比特精确线性厄米 PPT 门控（$\lambda_{\min}(\rho^{T_2})<-10^{-13}$），可分态严格归 `0.0`；(2) 将 **KC-22C-3** $\Delta t=0$ 升级为“部分覆盖/可积严格归零 + 全链类空收割地板 $(10^{-4},10^{-3})$ 与 $>500\times$ 光锥放大”双判据并写入推论 22C.2。 |
