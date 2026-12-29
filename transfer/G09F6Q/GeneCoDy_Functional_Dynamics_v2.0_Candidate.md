# GeneCoDy · Functional Dynamics v2.0 候选合同

2026-12-29 · **v2.0-candidate.7 · A1（X3）三点编码，末次观测起步**

## 1. 决策与边界

根据负责人批准的 G09F7A 选型规则和[独立验收](../G09F7A/G09F7A_Review_CN.md)，采用 A1。输入三次观测，在最后时刻直接组装状态，从该时刻连续积分。训练与推断执行相同的初始化。初始化选型到此结束。若更换起点，只用新提供的三点历史作一次初始化。

| 项目 | 当前约定 |
|---|---|
| 状态 | 同一基因节点的表达量和八个有符号隐属性，由同一有向图 ODE 联合更新 |
| 历史 | 编码器使用三次表达、真实间隔、节点元数据和图邻居。表达初值取第三次观测，历史损失权重为零 |
| 预测 | 不在历史段积分。末次观测后不替换表达、不重置隐属性、不注入后续观测 |
| 模型 | X3 的 256 宽编码器，54→512→512 共享节点网络，直接速度项和 S3 自适应时间尺度。共 451,566 个参数，全部可训练。无基因身份嵌入 |
| 训练参考 | G09F7A 的随机起点、随机跨度、全部合法未来训练窗与重叠段一致性。沿用 R2 数值控制 |
| 评价 | 按最后观测到目标的跨度分组。按共同历史配对比较九窗留出 MSESS，单列区间内部变化和训练拟合 |

本版将初始化写入当前候选，以下同时记录与它一起实际测试的网络、训练及评价配置，供复现。三组共享这些配置，本次不能单独判定容量或抽样策略相对旧版的贡献。第 7 节的早期方案仅供追溯。正式发布前 main 的 v1.0 合同继续有效。本文件不批准结构网络、耦合机制或生产权重的变更。

## 2. 输入及时间轴

以 [main 基线](https://github.com/Lord-Valeska/GeneCoDy/tree/f62e2c87eeee6e051d21537c336b4f1a77d76d8c) 的官方数据轴和图为准。任一版本、哈希、顺序、计数或划分不匹配时停止。下列 middle1 数量用于复现本次开发实验，其他保留时段须提前冻结各自的划分和目标清单。

- 每个窗口含 30 个等权细胞。每个细胞先以其全部 27,565 个基因的计数总和为分母，再选定 2,000 维，取窗口均值并乘 $10^6$。$X$ 全程使用线性 CPM。不得按选中基因重新归一化。
- 190 个序列位置的时钟为 $s_k=(\rho_k-\rho_0)/(\rho_{189}-\rho_0)$，其中 $\rho_k$ 是窗口中心秩坐标。局部轨迹不重标时间。模型刻画群体沿伪时间的变化，时间单位不能直接解释为小时。
- 节点静态向量 $m_i$ 依次含 TF 标志、相对中点、以 kb 计的长度的 log1p、24 维染色体独热和 2 维生物类型独热，共 29 维。177 个节点为 TF。
- 采用 233,632 条有向弧，含已有 265 个自环。边特征按 canonical_ppi、HI-Union、HuRI、Lit-BM、STRING_raw、TFLink、TRRUST_present、TRRUST_sign 排列，第五项除以 1000。使用原方向、原自环及原证据。无需另建边状态。
- middle1 共 1,024 行 M3，884 组不同三点历史。训练窗 0–136、168–189 共 159 个，覆盖 556 个细胞。留出目标 146–148、150–152、156–158 共 65 个细胞，与训练细胞不相交。训练时只读合法训练表达，未观测区间只使用时钟。不得插入伪标签。三条近端验证行单列，条件历史可能和预测目标共享细胞。

## 3. 同一节点上的状态与历史编码

节点 $i$ 的状态 $Z_i=(X_i,Y_i)$，其中 $Y_i\in\mathbb R^8$，存储时先拼接全部 $X$，再按基因顺序展平 $Y$。定义 $C=10^6$，$K=C/27565$，$r(x)=x/(x+K)$，$\ell(x)=\log(1+x/K)$，$\psi(x)=x^2/(x^2+K^2)$。

取三次历史观测 $x_0,x_1,x_2$，间隔 $a=s_1-s_0>0$、$b=s_2-s_1>0$、$d=a+b$。定义 $D_{ij}(f)=0.1[f(x_j)-f(x_i)]/(s_j-s_i)$。以下符号中的方括号表示拼接。每个基因的九维历史特征为

$$
\phi=[r(x_0),\ell(x_0),D_{01}(r),D_{02}(r),D_{12}(r)-D_{01}(r),
D_{01}(\ell),D_{02}(\ell),\log(a/0.1),\log(b/0.1)].
$$

记 $d_i$ 为含原自环的入度与 1 的最大值。$L$ 表示可训练仿射映射。初始编码器为

$$
p_i=\tanh L_{38\to256}([\phi_i,m_i]),\qquad
\bar p_i=d_i^{-1}\sum_{j\to i}\psi(x_{0j})p_j,
$$

$$
X_i(s_2)=x_{2i},\qquad
Y_i(s_2)=\tanh L_{256\to8}\big(\tanh L_{512\to256}([p_i,\bar p_i])\big).
$$

历史聚合权重仍由第一帧 $x_0$ 确定。编码器输出解释为 $s_2$ 的隐属性。给定任意预测时刻 $s>s_2$，计算

$$
Z(s)=Z(s_2)+\int_{s_2}^{s} F_\theta(Z(u);G,m)\,du .
$$

模型无需构造 $s_0$ 和 $s_1$ 的 ODE 状态。每条路径只在 $s_2$ 初始化一次。所有预测时刻共享同一积分解，读取中间时刻不会改变后续状态。保留功能网络独立调用接口。耦合时的时间对齐由后续合同规定。

## 4. 有向消息与共享节点更新

在每次求导时重新计算以下量。令 $r_i=r(X_i)$，$v_i=[r_i,Y_i,m_i]$，$u=1-\sum_i X_i/C$。每条弧独立计算门和有符号强度，门使用 sigmoid。

$$
z_{ji}=\tanh\left(L_{68\to64}([r_j,m_j,r_i,m_i,e_{ji}])+W_{16\to64}[Y_j,Y_i]\right),
$$
$$
q_{ji}=\psi(X_j)\,\sigma(L_g z_{ji}),\qquad b_{ji}=L_b z_{ji},
$$
$$
P_{ji}=Kq_{ji}[b_{ji}]_+,\qquad D_{ji}=q_{ji}[-b_{ji}]_+,\qquad
M_i=d_i^{-1}\sum_{j\to i}q_{ji}\tanh L_{64\to16}(z_{ji}).
$$

隐属性边映射 $W$ 无偏置。$L_g,L_b$ 是两个独立的标量仿射映射。内禀速率由 $m_i$ 经过 29→32→2 的网络得到，隐层 tanh，输出 softplus，第一项乘 $K$ 得 $\beta_i$，第二项为 $\gamma_i$。定义

$$
A_i=\beta_i+\sum_{j\to i}P_{ji},\qquad B_i=\gamma_i+\sum_{j\to i}D_{ji}.
$$

仅向量消息 $M_i$ 按入度平均，速率按弧求和。两组导数使用同一个 512 维节点表示。共享的两层节点网络为

$$
H(q)=\tanh\!\left(L^{(2)}_{512\to512}\left(\tanh L^{(1)}_{54\to512}(q)\right)\right).
$$

$$
h_i=H([v_i,M_i]),\qquad h_i^0=H([r_i,0_8,m_i,0_{16}]).
$$

$$
\eta_i=\tanh L_X(h_i)-\tanh L_X(h_i^0),\qquad
g_i=W_v(h_i-h_i^0),
$$
$$
\frac{dX_i}{ds}=u A_i\exp(\eta_{i1})-X_i B_i\exp(\eta_{i2})+u X_i g_i,
$$
$$
\frac{dY_i}{ds}=\alpha_i\odot\left[\tanh L_Y(h_i)-\operatorname{softplus}(\lambda)\odot Y_i\right].
$$

$$
a=(1,1,4,4,4,4,16,16),\qquad
\alpha_i=a\odot 2^{\tanh(W_\alpha h_i)}.
$$

$L_X$ 输出两个速率修正，$L_Y$ 输出八个驱动。$\lambda$ 为跨基因共享的八个可训练原始阻尼参数。实际与参考分支共用 $H$ 和 $L_X$。两层均为带偏置仿射变换后接 tanh。$L_X$、$L_Y$ 分别是 512→2 和 512→8 的带偏置仿射变换。$W_v$ 为无偏置的 $1\times512$ 线性映射，输出有符号速率，参考分支与实际分支在每次求导时使用相同的表达和静态信息。直接项仅由当前状态和图决定，不需要 RNA velocity 数据。先计算原生内禀、自环和非自环项，再用 expm1 累加两项修正，最后加 $u X_i g_i$。

$W_\alpha\in\mathbb R^{8\times512}$ 是无偏置、跨基因共享的线性映射。每个 RK4 阶段以当前 $h_i$ 重算八个速度倍率，逐通道范围为 $[a_k/2,2a_k]$。速度同时乘在驱动和阻尼上，不缩放表达导数或时钟。给定冻结驱动与倍率，被动半衰期为 $\log(2)/(\alpha_{ik}\operatorname{softplus}(\lambda_k))$，以秩时钟为单位。它不代表真实时间中的生物半衰期。门的梯度经隐属性积分影响后续表达。

新增项在 $X_i=0$ 或 $u=0$ 时为零。在 $X_i=0$ 且总量合法时，表达导数非负。在总量达到 $C$ 时，所有表达导数非正。连续场具有对应的边界方向约束。离散积分每个阶段仍需检查，不得裁剪状态来掩盖越界。

## 5. A1 训练参考实现

以[锁定执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/989c7a0a014a51e97c64b8351f450ff197ec443e/transfer/G09F7A/GeneCoDy_G09F7A_Execution_v1.zip) 的 A1、field.py、fit.py 和 middle1 配置为实现依据，包 SHA-256 为 `f93adab788f57c66bc657c9350f81b5871b13548ecb655e873176608db37ab61`。按实现顺序从种子构建全部模块，不加载旧 checkpoint。初始参数 SHA-256 为 `182f57c150c84b388b1a8ec9eda43e2d37db204feb64bc2d8efc22e133dceaee`。扩展后的速度、直接项和消息相关模块均可训练。

每次更新取两条轨迹。给定历史 $(a,b,c)$ 和终点 $e$，只对 $c<j\le e$ 的全部合法训练窗口 $j$ 计分。两条历史的首窗不同、末窗不同，至少有三个共同目标。时间距离按 $e-c$ 分为 S（6–20）、M（21–60）、L（61–120）、F（≥121）。按 shoot.py 和种子 61206 从训练清单重建 middle1_schedule.json。前 400 步只取 SM，之后加入长程和超长程。共 4,000 条路径，依次为 800、1,000、1,000、1,200 条，其中一半 F 抽样槽指定积分至 189。无固定 Global 或六点 Local 附加损失。

每条路径以自己的 $X_c$ 为基线。令 $B=\hat X-X$，$\mathcal C$ 对每个基因沿该路径的计分时点减均值。平方和覆盖全部计分时点和基因。用 FP64 计算

$$
R=\frac{\sum B^2}{\sum(X-X_c)^2},\qquad
Q=\frac{\sum(\mathcal C B)^2}{\sum(\mathcal C X)^2}.
$$

对共同目标，$D_X$ 为两条预测表达之间的均方差除以真实表达分别相对两条末次观测的均方位移的平均值。$D_Y$ 为两条预测隐属性之间的均方差除以 0.01 加两条隐属性均方值的平均值。两条路径和隐属性分母均保留梯度。第 $i$ 次更新的目标为

$$
L_i=\frac{R_1+Q_1+R_2+Q_2}{4}+0.1\min(1,i/400)\frac{D_X+D_Y}{2}.
$$

每组从空 Adam 开始，2,000 次更新，betas 为 (0.9,0.999)，epsilon 为 $10^{-8}$，无权重衰减，foreach 和 fused 关闭。总梯度范数上限为 1。前 1,200 步学习率为 0.001，随后为 $10^{-5}+0.00099[1+\cos(\pi(i-1200)/800)]/2$。冻结第 2,000 步评价，不按留出表现选快照。

## 6. 数值门与验收

- 所有路径从开始即采用 R2 数值控制。状态使用确定性 FP32，禁用 TF32。按实际时钟做 RK4，相邻窗口一个名义子步，125→126 为十个。每个内部阶段要求状态有限、$X_i\ge0$、$\sum_iX_i\le10^6$。非有限值立即停止，禁止裁剪状态。
- 每个名义子步从 $m=1$ 个等长 RK4 步开始，用相同入口的 $2m$ 步探针检查表达与隐属性两块的相对二范数差。两项均须不超过 $5\times10^{-6}$，分母为探针范数与 $10^{-12}$ 的较大者。有限越界或超差时从入口加倍细分，$m$ 至多 64。采用首次通过的粗解并保留梯度，网格选择和探针不反传。全路径精细网格独立积分，每段至少采用相应粗解的两倍步数，至多 128。
- 初始表达逐元素等于末次观测。原生场一致性容差为绝对 $2\times10^{-5}$ 和相对 $10^{-5}$。短程直接反传与检查点反传各组及总体差范数须不超过 $\max(10^{-8},10^{-4}\|g_{ref}\|)$。保持激活、梯度、参数链、训练事件及 Adam 状态检查。
- 配置中 15 次双网格审计的两块相对状态差各不超过 0.001，目标差不超过 $2\times10^{-6}+10^{-4}|L_f|$，各组及总体梯度差范数不超过 $\max(10^{-8},0.02\|g_f\|)$。仅末步未使用的诊断梯度失败允许继续描述性评价，此时仍判未完成，不参与选型。所有训练进程退出后才可读留出表达。
- 评价用种子 61208，每组历史每档至多三个不同终点。先平均同一起点的终点，再平均历史，四档等权汇总。验证时完整九窗与按距离截取的子集分开。主比较要求九个目标分别全部落在 L 或全部落在 F。训练与验证分开，末次观测基线不变，严禁按起点切换模型。

原始 MSESS 为 $100(1-R)$，去均值技能分为 $100(1-Q)$，满分 100%，基线为 0%，允许负值。设 $E,P$ 为 $R$ 的分子、分母，$M,T$ 为 $Q$ 的分子、分母。累计位移贡献 $100[(P-T)-(E-M)]/P$ 和区间内部变化贡献 $100(T-M)/P$ 的和等于 MSESS。只有 $T>0$ 才报告去均值分。不同跨度的持久性基线不同，跨跨度比较同时报告原始 RMSE。不能把 MSESS 当作预测准确率或已恢复的生物动力学比例。

## 7. 依据与版本管理

### G09F7A 选型与 candidate.7

- [前版 candidate.6](https://github.com/Lord-Valeska/GeneCoDy/blob/dc6e40b756af44e11b72e4c747e7a59a0355994c/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) 的 SHA-256 为 `52b9f4fbf8883df6e516988845e9dcd0be958517daf2166e228e629368f662bf`。第 1–6 节现按 A1 的三点编码、t2 初态、网络尺寸、随机路径训练、数值控制和多起点评价统一记录。旧版固定单起点的 Global 结果保留下方作为历史证据。
- [回传包](../G09F7A/GeneCoDy_G09F7A_return_v1.zip) 中 A1、A2、A3 的长程九窗 MSESS 依次为 57.51%、54.84%、45.00%，超长程为 59.13%、58.06%、46.73%。事先约定 A2 或 A3 需在两个面板均胜过另外两组，且训练 S 相对 A1 下降不超过 1 个百分点。两网格须同向且差值均大于双方网格偏移绝对值之和。A2、A3 通过短程条件，均未通过两项留出条件。
- A1 在 194 组长程、56 组超长程历史中分别有 193、40 组超过 A2，且全部超过 A3。A2 的超长程去均值分更高，A3 在末次观测窗 126–130 的 86 组中更有利。单种子、同一九窗、内部缺口且后续时段参与训练。A1 的证据主要支持预测从末次观测到未来区间的累计表达变化。未证明精细时间变化、任意起点或跨数据泛化。

### G09F6U 复核（candidate.6 历史记录）

- [完整验收](../G09F6U/G09F6U_Review_CN.md) · [三组结果及前版合同](https://github.com/Lord-Valeska/GeneCoDy/tree/80ba4dbd873c4b69b6d736f7d91ccbcb2cce28cd/transfer) · 前版合同 SHA-256 `a9e8c8aaba7d44f31fcde4b3e1b76d5628e7e2b452d07a62d28c76f54616e505`。
- 预定第 2,000 步，U 组三种方案中最好的 Global 训练为 U2 的 50.963%，最好的 Global held-out 为 U3 的 21.690%。两项均低于 T3。U 组最好的 Local held-out 和 B1 无重叠重启分别为 U3 的 8.760% 和 U2 的 12.857%，均未达到 T3。增加一致性约束后，U2 在五个训练范围重启区间均优于 U1，但两项 held-out 都下降。宽编码器对后段有利，未稳定改善不同起点。
- Local 训练总分的提升集中在跨 125→126 的六窗口样本。段内合并得分 T3 为 17.507%，U 组最高 11.541%。候选决策继续优先考虑整条轨迹和保留区间。尚未证明可从任意历史稳定恢复同一轨迹。

### G09F6T 选型

- candidate.6 以 [G09F6T 执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/d4b960e563c7373e8f28c7e95a05a556b46cea62/transfer/G09F6T/GeneCoDy_G09F6T_Execution_v1.zip) 的 T3 为实现依据，SHA-256 为 `1ddd18b973cb91a373ced8f8a6a1d9eda719eaa71456cbaae26961e34d2805e4`。[T3 返回包](https://github.com/Lord-Valeska/GeneCoDy/raw/d4b960e563c7373e8f28c7e95a05a556b46cea62/transfer/G09F6T/GeneCoDy_G09F6T_T3_return_v1.zip) 的 SHA-256 为 `9443dcf5a6ed45c7945988812f1cb06cc879495795aaa1fc7a3577209e9ea485`。本次只更新开发合同，不替换正式模型或检查点。
- T3 在第 2,000 步的 Global 验证和训练 MSESS 为 25.107% 与 58.211%。相对 S3 分别提高 2.899 与 18.673 个百分点。相对 R3 的验证优势为 2.253 个百分点。Local 验证从 S3 的 14.557% 降至 11.303%，B1 无重叠 46 点从 21.583% 降至 15.440%。T3 在九个验证目标上的 centered skill 为 1.225%。这些是单种子、反复使用 early0 的开发结果，尚无独立时段的确认。

### [candidate.5](https://github.com/Lord-Valeska/GeneCoDy/blob/d4b960e563c7373e8f28c7e95a05a556b46cea62/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md)

- [G09F6S 执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/a1c33e25c4f3c02005f01d8cca4ff6387d3ddc95/transfer/G09F6S/GeneCoDy_G09F6S_Execution_v1.zip) 中的 S3 为 candidate.5 实现依据，SHA-256 为 `d4cf6441919800a57413a41b3f5c21ffb5a8d34282a6dd9f0bd4acd0ac72aab4`。[S3 返回包](https://github.com/Lord-Valeska/GeneCoDy/raw/a1c33e25c4f3c02005f01d8cca4ff6387d3ddc95/transfer/G09F6S/GeneCoDy_G09F6S_S3_return_v1.zip) SHA-256 为 `e3edba637e87f8bf0b019ca1af2e559defad7c2ca9c44238961a9c8968702edf`。
- [S 验收](../research_state.md#g09f6s-review)中，S3 相对 R3 的 Global 验证 MSESS 从 22.854% 降至 22.208%，Global 训练从 32.532% 升至 39.538%，Local 验证从 9.469% 升至 14.557%。S3 的验证区间累计位移得分为 29.144%，内部变化为 −0.143%。单种子及反复使用的 early0 仅支持候选选择。

### [candidate.4](https://github.com/Lord-Valeska/GeneCoDy/blob/a1c33e25c4f3c02005f01d8cca4ff6387d3ddc95/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md)

- R3 的实现依据为 [G09F6R 执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/dae43ac696f6f6a2644414f31b958137218001f4/transfer/G09F6R/GeneCoDy_G09F6R_Execution_v1.zip) 中的 R3 分支，SHA-256 `d202222e14291bb46a7aa2674f83a7ac9c872226eeb5047225942f7b35f9cebd`。[R3 返回包](https://github.com/Lord-Valeska/GeneCoDy/raw/b8294171ed6b1a7e609ba35233e52a1306919bc6/transfer/G09F6R/GeneCoDy_G09F6R_R3_return_v1.zip) SHA-256 为 `8fc31fa9afdba0c5e4f1287f5517c89751e0f27bbd19766f09739b23cc9595ff`。
- 相对 [candidate.3](https://github.com/Lord-Valeska/GeneCoDy/blob/7ac5fd7966fc102ac79e72b97cd7cfac1436a907/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md)，candidate.4 按负责人决定更换机制和主指标。R3 的 held_global9、global131 MSESS 为 22.854% 和 32.532%，相应剩余误差为 77.146% 和 67.468%。held_global9 的基线能量中 76.318% 源于累计位移。该部分得分 29.997%，区间内变化得分 −0.163%。这次根据已见结果改换标准属于开发决策，不把 R3 追认为通过旧门槛。

### 早期版本记录

- [P3 所属执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/1a4f8a1f31798680a5a64b3d49f26acd5b1f0495/transfer/G09F6P/GeneCoDy_G09F6P_Execution_v1.zip) 中的 field.py、config.json、pins.json、schedule.json 和 P3 分支是旧版实现依据。field.py 的 SHA-256 为 `3aae49f9c333700db07ede1eb141c3efd6a79e4ecb98568cda4fe5524c77673a`。
- [P3 返回包](https://github.com/Lord-Valeska/GeneCoDy/raw/92465ecef9ab6d7d62e6cccd029d996cfe3a2437/transfer/G09F6P/GeneCoDy_G09F6P_P3_return_v1.zip) 和[独立验收记录](https://github.com/Lord-Valeska/GeneCoDy/blob/3d1cf9a8ed0997735557f5c5aa7af769e39a063d/transfer/research_state.md#g09f6p-review)给出单次开发基线。Global held-out 的 MSESS 为 18.601%，centered skill 为 0.638%。Local held-out 分别为 4.141% 和 −2.471%。这些相关窗口已用于模型选择。
- v2.0-candidate.2 相对[执行前的 candidate.1](https://github.com/Lord-Valeska/GeneCoDy/blob/7be6daad5220a1794ff3163fd728eb676a00bf38/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md)只确定 Global 起始历史策略。模型、历史编码、Local 抽样、损失及数值门不变。[Q 验收记录](../research_state.md#g09f6q-review)及[返回包](./GeneCoDy_G09F6Q_return_v1.zip)记录了决策依据。执行包保留原版合同。
- 轮换训练在 14 组配对历史中使 held_global9 的平均 centered skill 从 0.450% 升至 0.606%，其中 13 组提高。固定起点也从 0.638% 升至 0.686%，但原始 MSESS 从 18.601% 降至 16.859%，未通过预设的两项原始 held-out MSESS 均不得下降的条件。单个种子、同一组九个相关窗口只支持开发决策。
- v2.0-candidate.3 在 [candidate.2](https://github.com/Lord-Valeska/GeneCoDy/blob/8afe17358d46af2ccf81306fe3c520d3952e2bb2/transfer/G09F6Q/GeneCoDy_Functional_Dynamics_v2.0_Candidate.md) 的基础上记录 [G09F6R 验收结论](../research_state.md#g09f6r-review)，补充百分比报告口径。保留 P3 的 12,076 个参数、四维隐属性、固定三点历史、原导数、训练和数值门。执行前的 [R 方案](../G09F6R/GeneCoDy_G09F6R_Execution_v1.zip) 及其内置合同保持原样。
- 在 2,000 步的固定终点，R2 的训练 centered skill 从 17.966% 提高到 19.099%，去趋势得分从 2.350% 提高到 3.146%，但 Global held-out 的 centered skill 从 0.638% 降至 0.466%，MSESS 从 18.601% 降至 18.329%。R3 的 Global 和 Local held-out MSESS 最好，分别为 22.854% 和 9.469%，但 Global held-out centered skill 为 −0.163%。R1 为 −0.278%。所有新增方案均未满足预设采纳条件。P3 的 Global held-out 时间变化误差仍有基线的 99.362%，跨阶段连续动力学尚未得到验证。
- 未来版本必须列出改变的条款、对照、验收证据和负责人决定。实验未确认时保留本版参考机制。跨网络项须在后续耦合合同中独立定义，功能网络内部项保持可单独调用。
