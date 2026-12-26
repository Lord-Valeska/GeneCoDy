# G09F6X 启动阻断验收

2026-12-26 · [原回传提交](https://github.com/Lord-Valeska/GeneCoDy/commit/49a4996797e13afb546ba2c8ceb0cf6abbb61c4c) · [回传包](./GeneCoDy_G09F6X_return_v1.zip) · [R1 执行包](./GeneCoDy_G09F6X_R1_Execution_v1.zip)

**G09F6X_INCOMPLETE。三组在读取训练 RNA 之前停止，尚无可用于模型判断的真实训练或评价分数。** 候选合同保持不变。

## 验收证据

原回传包共 94,274 字节。外部 SHA-256、内部文件清单和 ZIP 完整性均通过。回传的 27 个执行包文件与原发包逐字节相同。用原版 pack.py 从回传记录重建报告，37 个归档条目全部一致。

| 组 | 分配的物理 GPU | CPU 退出码 | 训练进程退出码 | 真实 Adam 更新 | 冻结评价 |
|---|---:|---:|---:|---:|---|
| X1 | 5 | 0 | 1 | 0 | 未启动 |
| X2 | 6 | 0 | 1 | 0 | 未启动 |
| X3 | 7 | 0 | 1 | 0 | 未启动 |

控制器记录总耗时 14.073 秒。三份 failure.json 均为 worker.py 第 18 行调用 fit.py 第 80 行的 check_handoff，报 unexpected startup contents。该调用早于训练进程的 GPU 检查、真实数据加载、模型初始化和优化器创建。CPU 合成训练不计入真实更新。没有访问 held-out 表达，也没有可以续训的真实检查点。

## 原因和修复

原版 parallel.py 第 48 行在每组输出目录创建 private.log，训练入口要求此时目录严格只有 start_epoch 和 cpu_pass.json。旧单元测试直接构造这两个文件，未覆盖控制器的日志重定向。日志本身按设计未进入公开回传包。

本地用真实控制器、原三份 CPU 凭据和原训练入口复现，模拟设备和服务器环境并在 GPU 检查入口截停。旧版 3/3 因同一额外文件失败，R1 的 3/3 均通过原检查。R1 将日志改存 results/private_logs/early0_X1.log 等独立路径，新增三进程交接回归测试。初态、动力学、损失、采样、数据划分、评价、启动白名单和所有数值门均沿用原版。三组合成 CPU 测试通过。尚未在服务器上执行 R1。

原版回传 SHA-256 为 `edd7e4f5ae81fb4f9e9396cacffcbe42a3e1303f8550b9bfa87689f433768eec`。R1 使用独立工作目录和独立回传文件名，保留原始记录。
