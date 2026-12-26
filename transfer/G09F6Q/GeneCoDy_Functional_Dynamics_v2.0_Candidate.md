# GeneCoDy · Functional Dynamics v2.0 候选合同

2026-12-26 · 机制候选 **T3 双层节点网络 + S3 自适应多时间尺度** · 版本 v2.0-candidate.6

**适用范围**　本合同规定功能网络内部的连续动力学、历史编码、训练和评价。保留的模型模块共 95,982 个可训练标量。冻结的是设计，训练时所有参数均参与优化。正式发布前，main 的 v1.0 合同继续有效。本文件不批准跨网络耦合、结构网络改动或任何生产权重替换。

## 1. 决策与边界

| 项目 | 决定 | 依据与后续 |
|---|---|---|
| 输入 | 沿用官方 2,000 基因功能图、M3 和秩时钟 | 训练和推断使用同一基因顺序、量纲和真实时间间隔 |
| 节点 | 每个基因有一个九维动态状态，表达量和八个有符号隐属性共同演化 | 三点历史初始化，整段连续积分，不设置每条轨迹的自由隐变量 |
| 向量场 | T3 共享节点网络 54→256→256，保留 R3 直接速度项 | 8 维隐属性和表达量共同决定有向消息。无基因身份嵌入 |
| 隐属性速度 | S3 以固定多尺度为基础，按当前节点表示调节八个倍率 | 按每个节点的 256 维表示调节，速度头无偏置 |
| 主指标 | Global held-out MSESS 和 Global 训练 MSESS | 分别报告跨保留区间的状态预测和整条路径拟合。保留区间内部的 centered skill 单列 |
| 训练 | Local 与 Global 最终为 25% / 75%，Local 中心化退火，Global 中心化固定 50% | 关闭多尺度损失。短区间只做评价 |
| Global 起始历史 | 固定单起点，early0 训练与 Global 主评价均用 [0,5,7] | G09F6Q 轮换起点提高了跨起点平均表现，但固定起点的 Global held-out MSESS 下降 1.742 个百分点 |
| 定稿 | 机制和起点策略已选定，保留时段的最终评价尚未执行 | 评价时不重新选结构、权重或 checkpoint。正式发布须研究负责人另行批准 |

**G09F6U 决定（2026-12-26）**　保留 T3 的固定 Global 训练和 32 宽三点历史编码器。U1、U2、U3 未同时保持 Global 预测与改善重启表现。保留原第 2–6 节，不引入随机路径替换、重叠段一致性项或 128 宽编码器。此次仅更新决策依据，机制版本保持 candidate.6。

本版采用 G09F6T 的 T3 作为开发候选。相对 S3 只扩大共享节点动力学网络和四个读出头的输入维度。延续原有 2,000 个基因、每基因 9 维状态、图消息、时钟、训练及评价定义。固定起点的两项 Global 主指标超过 S3 和 R3。Local 验证及 B1 换起点表现下降，因此结论限于固定历史的连续预测。保留 S3 为近历史及换起点对照。T2 未完成，无法分别确定深度和宽度的贡献。详见 [G09F6T 验收](../G09F6T/G09F6T_Review_CN.md)。

## 2. 输入及时间轴

以 [main 基线](https://github.com/Lord-Valeska/GeneCoDy/tree/f62e2c87eeee6e051d21537c336b4f1a77d76d8c) 的官方数据轴和图为准。任一版本、哈希、顺序、计数或划分不匹配时停止。下列 early0 数量用于复现本次开发实验，其他保留时段须提前冻结各自的划分和目标清单。

- 每个窗口含 30 个等权细胞。每个细胞先以其全部 27,565 个基因的计数总和为分母，再选定 2,000 维，取窗口均值并乘 $10^6$。$X$ 全程使用线性 CPM。不得按选中基因重新归一化。
- 190 个序列位置的时钟为 $s_k=(\rho_k-\rho_0)/(\rho_{189}-\rho_0)$，其中 $\rho_k$ 是窗口中心秩坐标。局部轨迹不重标时间。模型刻画群体沿伪时间的变化，时间单位不能直接解释为小时。
- 节点静态向量 $m_i$ 依次含 TF 标志、相对中点、以 kb 计的长度的 log1p、24 维染色体独热和 2 维生物类型独热，共 29 维。177 个节点为 TF。
- 采用 233,632 条有向弧，含已有 265 个自环。边特征按 canonical_ppi、HI-Union、HuRI、Lit-BM、STRING_raw、TFLink、TRRUST_present、TRRUST_sign 排列，第五项除以 1000。使用原方向、原自环及原证据。无需另建边状态。
- early0 有 1,020 行六点训练样本，观测窗口为 0–26 与 59–189，共 158 个窗口、553 个细胞。三个验证样本的九个预测窗口是 37–39、42–44、47–49，包含 66 个与训练不相交的细胞。验证历史允许部分重叠。训练结束前不读取验证表达量。时钟可穿越未观测区间，不得填入观测或伪标签。

## 3. 同一节点上的状态与历史编码

节点 $i$ 的状态 $Z_i=(X_i,Y_i)$，其中 $Y_i\in\mathbb R^8$，存储时先拼接全部 $X$，再按基因顺序展平 $Y$。定义 $C=10^6$，$K=C/27565$，$r(x)=x/(x+K)$，$\ell(x)=\log(1+x/K)$，$\psi(x)=x^2/(x^2+K^2)$。

取三次历史观测 $x_0,x_1,x_2$，间隔 $a=s_1-s_0>0$、$b=s_2-s_1>0$、$d=a+b$。定义 $D_{ij}(f)=0.1[f(x_j)-f(x_i)]/(s_j-s_i)$。以下符号中的方括号表示拼接。每个基因的九维历史特征为

$$
\phi=[r(x_0),\ell(x_0),D_{01}(r),D_{02}(r),D_{12}(r)-D_{01}(r),
D_{01}(\ell),D_{02}(\ell),\log(a/0.1),\log(b/0.1)].
$$

记 $d_i$ 为含原自环的入度与 1 的最大值。$L$ 表示可训练仿射映射。初始编码器为

$$
p_i=\tanh L_{38\to32}([\phi_i,m_i]),\qquad
\bar p_i=d_i^{-1}\sum_{j\to i}\psi(x_{0j})p_j,
$$

$$
X_i(s_0)=x_{0i},\qquad
Y_i(s_0)=\tanh L_{32\to8}\big(\tanh L_{64\to32}([p_i,\bar p_i])\big).
$$

**Global 单起点规则。** 每个数据划分预先固定一组三点训练历史。early0 的每次 Global 更新和主预测均用 [0,5,7]，在窗口 0 以 X[0] 和三点编码所得的八个隐属性初始化，连续积分到 189。窗口 7 之后才计预测分。起点不轮换，不按评价结果选起点，也不平均多条预测。其他划分须在训练前明确合法的三点历史及对应的末次观测基线，三个窗口必须属于训练集并早于全部 Global 目标。Local 仍按抽到的六点行使用各自的前三点。B1 和跨起点敏感性分析仅用于独立报告。

每条路径只在第一个时刻初始化一次。第二、三个历史点不重置任何状态。第三个历史点及之前的路径是条件重构区间。其后才是预测。Local 和 Global 共用编码器和向量场，区别在于可用历史与积分跨度。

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

仅向量消息 $M_i$ 按入度平均，速率按弧求和。两组导数使用同一个 256 维节点表示。共享的两层节点网络为

$$
H(q)=\tanh\!\left(L^{(2)}_{256\to256}\left(\tanh L^{(1)}_{54\to256}(q)\right)\right).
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

$L_X$ 输出两个速率修正，$L_Y$ 输出八个驱动。$\lambda$ 为跨基因共享的八个可训练原始阻尼参数。实际与参考分支共用 $H$ 和 $L_X$。两层均为带偏置仿射变换后接 tanh。$L_X$、$L_Y$ 分别是 256→2 和 256→8 的带偏置仿射变换。$W_v$ 为无偏置的 $1\times256$ 线性映射，输出有符号速率，参考分支与实际分支在每次求导时使用相同的表达和静态信息。直接项仅由当前状态和图决定，不需要 RNA velocity 数据。先计算原生内禀、自环和非自环项，再用 expm1 累加两项修正，最后加 $u X_i g_i$。

$W_\alpha\in\mathbb R^{8\times256}$ 是无偏置、跨基因共享的线性映射。每个 RK4 阶段以当前 $h_i$ 重算八个速度倍率，逐通道范围为 $[a_k/2,2a_k]$。速度同时乘在驱动和阻尼上，不缩放表达导数或时钟。给定冻结驱动与倍率，被动半衰期为 $\log(2)/(\alpha_{ik}\operatorname{softplus}(\lambda_k))$，以秩时钟为单位。它不代表真实时间中的生物半衰期。门的梯度经隐属性积分影响后续表达。

新增项在 $X_i=0$ 或 $u=0$ 时为零。在 $X_i=0$ 且总量合法时，表达导数非负。在总量达到 $C$ 时，所有表达导数非正。连续场具有对应的边界方向约束。离散积分每个阶段仍需检查，不得裁剪状态来掩盖越界。

## 5. T3 训练定义

训练行是严格递增的六个窗口，前三个为历史，后三个为目标。令 $e=\hat X-X$，$\mathcal C_T$ 为沿目标时间轴对每个基因分别减均值的算子。所有误差在原始 CPM 上用 FP64 汇总。

$$
R_T=\frac{\sum e^2}{\sum(X-c)^2},\qquad
Q_T=\frac{\sum(\mathcal C_Te)^2}{\sum(\mathcal C_TX)^2}.
$$

Local 的 $c$ 是该行第三次历史观测。每行独立求比值，四行等权平均。early0 的 Global 固定使用 [0,5,7]，$c=X[7]$。对全部训练行的 131 个互异目标时点等权，从起点连续积分至 189。所有分母须为正。

$$
L_i=l_i\,\frac14\sum_{r=1}^{4}\left[(1-w_i)R_r+w_i Q_r\right]
+(1-l_i)\left[0.5R_G+0.5Q_G\right].
$$

| 第 $i$ 次 Adam 更新 | $l_i$ | $1-l_i$ | $w_i$ |
|---|---:|---:|---:|
| 1–1200 | 1 | 0 | 0.5 |
| 1201–1600 | $0.25+0.75v_i$ | $0.75(1-v_i)$ | $0.5v_i$ |
| 1601–2000 | 0.25 | 0.75 | 0 |

过渡阶段 $v_i=(1+\cos(\pi(i-1200)/400))/2$。最后阶段的 Local 原始、Global 原始、Global 中心化权重分别为 0.25、0.375、0.375。短区间中心化损失权重始终为零。

- 每次更新取四条不同的 M3 行。每 20 次更新共取 B0、B1、B2、跨间隔行各 10、26、24、20 条。各区域无放回洗牌，队列耗尽后重排。总计 8,000 条 Local，后 800 次各加一次 Global。各路径独立计算完整梯度并在同一参数点累加，统一按范数 1 裁剪一次。
- 从头训练，Adam 的 betas 为 (0.9,0.999)，epsilon 为 $10^{-8}$，无权重衰减，foreach 和 fused 关闭。前 1,200 次学习率 0.001，此后为 $10^{-5}+0.00099(1+\cos(\pi(i-1200)/800))/2$。
- 首先使用 P3 的初始化次序。原生模块、历史与隐变量模块、共享更新层、Local 采样的随机流分别为 31200、61200、61201、61202，属于一次训练。隐属性边映射、表达速率输出头及阻尼原始参数初值为零。初始表达导数必须与原生场一致。P3 完整初始参数摘要为 `7b21fd2c58a2283fccef53bf3fbd3c6a32bb279416d12b038ca62875d9c16805`。

- 从上述初始参数扩展为 R3。固定随机流 61204，在 32→8 的编码器末层、54→26 的共享层和 26→8 的驱动层保留原四维对应的行列，将原元数据与消息列顺移四位。新权重按 R3 顺序以增益 0.1 的 Xavier 均匀初始化，新偏置、16→64 隐属性边投影、原始阻尼及直接速度头初始值均为零。R3 完整初始参数摘要为 `cfe10e6655473eb04337562d354b2bd83059539b0beaadd0a9ff55e0ce0349bd`。只复现初始化，不加载训练权重。

- 校验 R3 后追加速度门，208 个权重初始化为零，起始倍率等于固定 S2。S3 初始参数摘要为 `0a905350f490f3c13d45c25c6d736fff29e48d6cd492951495be06ae5179fa96`。门作为独立参数组参加反向一致性审计，第二次更新须有非零梯度。两次冻结评价均在两网格的 131 个训练预测状态上报告各通道倍率均值、时间标准差的跨基因均方根和合并的被动半衰期分位数。

- 校验 S3 初始摘要后，按锁定的 T3 实现扩展。随机流 61205 在创建 S3 的零速度门前设定。第一层用 256×54 的 Xavier 均匀权重（增益 0.1），偏置置零，再用 S3 初始共享层覆盖前 26 行及相应偏置。第二层用可训练单位矩阵，偏置置零。两个 tanh 保留，初始隐属性导数不要求和 S3 相同。四个读出头的前 26 列保留 S3 初始值，新增列初始为零，原偏置不变。扩展后速度门有 2,048 个权重。所有参数从第一步参与优化。T3 完整初始摘要为 `2b348bd9195ab0037e6128e4ca631610446130508a1c0ec86a4c83764c5a40d2`。
- 第 1、2 次更新均检查隐属性边投影、表达速率修正和直接速度头梯度非零。第 2 次还检查历史编码器、隐属性驱动组、节点网络、速度门以及两层各自新增行、直接速度头新增列的梯度范数非零。初始表达导数仍需通过原生一致性门。

## 6. 数值门与验收

使用 rank 时钟的相邻点执行经典 RK4，每个间隔一步，125→126 用十步，精细网格各翻倍。窗口 0→189 共 198 步。FP32 状态，关闭 TF32 和混合精度，严格确定性归约。激活检查点只重算中间量，禁止截断反向传播。

| 检查 | 固定要求 |
|---|---|
| 初始场与短程反传 | 表达初值逐元素一致，原生速率容差 atol $2\times10^{-5}$、rtol $10^{-5}$。三步直接和检查点反传逐组及总体差范数不超过 $\max(10^{-8},10^{-4}\lVert g_{\rm ref}\rVert)$ |
| 过程 | 所有阶段状态和梯度有限，$X_i\ge0,\sum X_i\le C$。Adam 状态有限，记录更新前后哈希和调用事件 |
| 15 次双网格审计 | X、Y 各自最大相对状态差不超过 0.001，目标差不超过 $2\times10^{-6}+10^{-4}\lvert L_f\rvert$，各组及总体梯度差范数不超过 $\max(10^{-8},0.02\lVert g_f\rVert)$ |
| 终点例外 | 仅最后一次已完成更新后的未使用诊断梯度失败时，可独立完成冻结前向评价，必须保留梯度失败判定。其他实质失败均停止 |

训练全部完成后才允许读取验证表达。评价预先固定第 1,200 和 2,000 步，2,000 为终点。两个网格各自报告，禁止挑选最优快照。比较相同目标和历史，数值方向要求两网格同号且差值绝对值均超过双方网格变化绝对值之和。该要求只判断求解误差。

| early0 面板 | 评价语义 |
|---|---|
| held_global9 | **预测主指标**为固定起点、无重置的九个验证预测时点的 MSESS。对照为保持 X[7] 不变 |
| held_local | 从三组较近历史出发，逐行中心化后汇总九个预测位置 |
| global131 / local | **拟合主指标**为同一条连续路径上 131 个训练目标的 MSESS。另报 3,060 个 Local 预测位置 |
| all55 / disjoint46 | [59,61,70] 重新初始化，评价 71–125 与 80–125。后者与历史无共同细胞，均属于训练区间 |
| short92 | 同一条全局路径内 92 个九点组，组内逐基因去均值后合并能量，只作描述 |

报告 $100(1-R)$ 的 MSESS、$100(1-Q)$ 的 centered skill、RMSE 与时间 $R^2$。Local 面板合并分子和分母后再相除。连续面板另报告均值和时间变化对 MSESS 的贡献，以及相对预测自身逐基因线性投影的非线性收益。不同历史的 persistence 分母不同，不直接以 MSESS 高低比较 Local 和 Global。

### 两项主指标和累计变化

两项 Global MSESS 在相同终点分别相对基线比较，不将训练和验证样本合并，不用单一加权分数掩盖取舍。两项都在双网格上提高才称为共同改善。一项改善、另一项退步时保留两项结果供评审。任一单项数值未分辨则明确标注。辅助指标包括累计变化、centered skill、去趋势得分、Local held-out MSESS 及不同预测跨度。区间内 centered skill 不再单独否决候选。数值门仍须通过。

对同一目标集合，令 $P=\sum(X-c)^2$，$V=\sum(\mathcal C_T X)^2$，$E=\sum e^2$，$M=\sum(\mathcal C_T e)^2$。当 $P>V>0$ 时，定义

$$
S_{\rm shift}=100\left(1-\frac{E-M}{P-V}\right),\qquad
\mathrm{MSESS}=\frac{P-V}{P}S_{\rm shift}+\frac{V}{P}S_{\rm centered}.
$$

第一项按各基因从最后已知状态到目标区间均值的位移评分。第二项衡量区间内部的变化。Local 先对每行分别分解，再合并能量。分母为零时不得解释对应得分。保持模型从窗口 0 连续积分。真实 X[7] 仅作历史条件和评价基线，不把预测状态重置为它。

若保存了预测的窗口 7 状态，另报窗口 7 后的积分增量得分 $100(1-\sum\|[\hat X(t)-\hat X(7)]-[X(t)-X(7)]\|^2/P)$ 以及窗口 7 重构平方误差。该辅助项允许分辨重构偏移与后续积分偏差，不能证明未观测时刻的真实路径或唯一导数。R3 旧包没有该项，禁止填补。

### 百分比的判读

在相同面板并列列出技能分数和剩余误差。对分数 $S$，距满分的差为 $100-S$ 个百分点，数值上也就是该指标对应的基线平方误差还剩百分之多少。完美预测为 100%，与基线持平为 0%，比基线差允许得负分。不得截断负值，或称作逐点预测准确率。

| 量 | 100% 满分的含义 | 剩余误差 |
|---|---|---|
| MSESS | 原始表达量预测完全正确 | $100R_T$%，分母是保持最后一次历史观测不变的平方误差 |
| centered skill | 每个基因的时间变化完全正确，允许固定偏移 | $100Q_T$%，分母是实际时间变化的平方和 |
| 时间 $R^2$ 乘 100 | 原始表达量预测完全正确 | $100\sum e^2/\sum(\mathcal C_T X)^2$%，参照的是事后拟合的逐基因均值 |

连续面板另报告去趋势得分。用相同目标时点上的常数和秩时钟张成线性空间，令 $\Pi$ 表示逐基因最小二乘投影。去趋势得分为 $100[1-\|(I-\Pi)e\|^2/\|(I-\Pi)X\|^2]$，分母为零时不定义。该分数衡量偏离直线的变化拟合程度，其中也包含采样波动。Pearson Delta 仍按相关系数报告。各分数使用各自定义的误差分母。比较两个模型时，另以 $100(1-\mathrm{SSE}_{新}/\mathrm{SSE}_{旧})$ 表示同一目标上的相对误差降幅。

## 7. 依据与版本管理

### G09F6U 复核

- [完整验收](../G09F6U/G09F6U_Review_CN.md) · [三组结果及前版合同](https://github.com/Lord-Valeska/GeneCoDy/tree/80ba4dbd873c4b69b6d736f7d91ccbcb2cce28cd/transfer) · 前版合同 SHA-256 `a9e8c8aaba7d44f31fcde4b3e1b76d5628e7e2b452d07a62d28c76f54616e505`。
- 预定第 2,000 步，U 组三种方案中最好的 Global 训练为 U2 的 50.963%，最好的 Global held-out 为 U3 的 21.690%。两项均低于 T3。U 组最好的 Local held-out 和 B1 无重叠重启分别为 U3 的 8.760% 和 U2 的 12.857%，均未达到 T3。增加一致性约束后，U2 在五个训练范围重启区间均优于 U1，但两项 held-out 都下降。宽编码器对后段有利，未稳定改善不同起点。
- Local 训练总分的提升集中在跨 125→126 的六窗口样本。段内合并得分 T3 为 17.507%，U 组最高 11.541%。候选决策继续优先考虑整条轨迹和保留区间。尚未证明可从任意历史稳定恢复同一轨迹。

### G09F6T 选型

- 本版以 [G09F6T 执行包](https://github.com/Lord-Valeska/GeneCoDy/raw/d4b960e563c7373e8f28c7e95a05a556b46cea62/transfer/G09F6T/GeneCoDy_G09F6T_Execution_v1.zip) 的 T3 为实现依据，SHA-256 为 `1ddd18b973cb91a373ced8f8a6a1d9eda719eaa71456cbaae26961e34d2805e4`。[T3 返回包](https://github.com/Lord-Valeska/GeneCoDy/raw/d4b960e563c7373e8f28c7e95a05a556b46cea62/transfer/G09F6T/GeneCoDy_G09F6T_T3_return_v1.zip) 的 SHA-256 为 `9443dcf5a6ed45c7945988812f1cb06cc879495795aaa1fc7a3577209e9ea485`。本次只更新开发合同，不替换正式模型或检查点。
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
