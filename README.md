# QueryGuard

面向物联网数据的免训练 Text-to-SQL 执行与语义纠错框架

## 1. 项目背景

大语言模型能够将自然语言转换为 SQL，但生成的 SQL
可能存在两类错误：

- 执行错误：字段不存在、表名错误、SQL 语法错误等。
- 语义错误：SQL 可以正常执行，但查询逻辑与用户意图不一致。

本项目探索在不训练或微调大模型的情况下，通过执行反馈、
SQL 回译和语义一致性检查，提高 Text-to-SQL 的可靠性。

## 2. 技术方案

- Schema Grounding：提供数据库结构及字段取值信息。
- Execution-guided Repair：利用数据库异常信息修复 SQL。
- SQL Back-translation：将 SQL 回译为自然语言。
- Semantic Consistency Check：判断原始问题与回译描述是否一致。
- Semantic Repair：根据语义错误原因重新生成 SQL。
- Execution-based Evaluation：比较标准 SQL 与生成 SQL 的执行结果。

## 3. 系统流程

```mermaid
flowchart TD
    A[自然语言问题] --> B[LLM 生成 SQL]
    B --> C[SQLite 执行]
    C --> D{执行成功?}
    D -->|否| E[执行错误修复并重新执行]
    D -->|是| F[SQL 回译]
    E -->|修复成功| F
    E -->|修复失败| X[返回错误]
    F --> G[语义一致性检查]
    G -->|一致| H[返回查询结果]
    G -->|不一致| I[语义修复并重新执行]
    I -->|执行成功| H
    I -->|执行失败| X
```

## 4. 实验设计

设置三组对照实验，使用相同的初始 SQL。

| Group | Method |
|---|---|
| A | Baseline |
| B | Baseline + Execution Repair |
| C | Execution Repair + Semantic Repair |

### 正式测试集

构建并核验 40 道物联网数据库查询题目，
覆盖条件筛选、聚合、分组、排序、多表连接与复合查询。

| Method | Correct | Execution Accuracy |
|---|---:|---:|
| A | 40/40 | 100% |
| B | 40/40 | 100% |
| C | 40/40 | 100% |

### 人工故障注入实验

| Method | Correct | Accuracy |
|---|---:|---:|
| A | 0/6 | 0% |
| B | 2/6 | 33.33% |
| C | 6/6 | 100% |

实验表明，在所构造的故障样本中，
语义修复模块能够补充执行错误修复模块的能力。

### 置信度分析

- Mean Self-reported Confidence: 97.35%
- Execution Accuracy: 100%
- Brier Score: 0.001025

由于正式测试集中没有错误样本，
暂不能充分评价模型的置信度校准能力。

## 5. 技术栈

- Python
- SQLite
- Pandas
- DeepSeek API
- Prompt Engineering
- Git

## 6. 项目局限

- 测试数据规模较小，仅涉及单一物联网数据库。
- 人工注入错误不能完全代表真实模型的错误分布。
- 正式测试存在准确率天花板效应，尚未证明纠错模块
  能够提升自然生成 SQL 的准确率。
- 尚未开展跨数据库实验及推理成本分析。

## 7. 后续研究方向

- 扩大测试集与数据库覆盖范围。
- 分析语义修复的误判与过度纠错问题。
- 研究大模型置信度校准与不确定性估计。
- 探索准确率与推理成本之间的平衡。
## 8. 项目结构

| 路径 | 用途 |
|---|---|
| main.py、llm_client.py | 单题入口、DeepSeek 请求与提示词 |
| sql_executor.py、repair_pipeline.py、semantic_pipeline.py、evaluator.py | SQLite 只读执行、执行修复、语义修复、结果比较 |
| data/ | 原始 CSV、sensors.db、两版开发题库及正式题库 |
| experiments/ | 开发集、正式测试与故障注入入口 |
| results/ | 原始开发集与正式基线 JSON、正式对照及故障注入 JSONL |
| scripts/fill_gold_sql.py | 补全空缺的参考 SQL，输出到新目录 |
| archive/ | query_database.py 和 sql_practice.py 早期练习 |
| runs/ | 每次生成文件时创建独立子目录，Git 忽略 |

## 9. 安装和离线检查

在项目根目录执行。以下使用 Windows PowerShell 和 Python 3.14。SQLite 随 Python 提供，pandas 用于建库。仓库已包含数据库。手动运行 build_database.py 会替换 data/sensors.db 中的表。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

以下检查无需密钥。数据库应返回 24 条读数的计数。

```powershell
python -c "from sql_executor import execute_sql; print(execute_sql('SELECT COUNT(*) FROM sensor_readings'))"
python -c "from evaluator import compare_results; assert compare_results([(1,), (2,)], [(2,), (1,)])"
```

## 10. 模型配置和实验入口

在根目录创建 UTF-8 编码的 .env 文件，填入自己的 DeepSeek 密钥。也可设置同名环境变量。请将密钥保存在本地。

```dotenv
DEEPSEEK_API_KEY=your_key_here
```

以下入口可能产生 API 费用。当前模型配置为 deepseek-flash。按需选择一条命令，使用模块方式运行子目录脚本。

```powershell
# 单题交互，输入自然语言问题后按回车
python main.py
# 用两条预设 SQL 演示语义检查与修复，同样会调用模型
python semantic_pipeline.py

# 开发集 v2 基线
python -m experiments.run_dev
# 分别读取开发集历史基线 01 和 02，在终端显示对照结果
python -m experiments.run_ab
python -m experiments.run_abc
# 正式测试基线
python -m experiments.run_test_a
# 基于已保存的正式基线分别运行三组对照和故障注入
python -m experiments.run_test_abc
python -m experiments.run_fault_test
```

例如，运行 `python main.py` 后输入“查询 S001 传感器的平均温度”。程序先执行生成的 SQL，遇到 SQLite 错误时最多修复一次。执行成功后，模型将 SQL 回译成自然语言，与原问题核对。若语义不一致，程序最多修复一次并重新查询。终端显示初始 SQL、两类修复次数、最终 SQL、模型自报置信度和查询结果。即使初始 SQL 正确，回译和语义检查也会调用模型。

对照脚本固定读取 results/ 中的历史基线，方便控制初始 SQL。新基线在整批结束时写入 runs/ 下打印的独立目录，中断时可能没有完整记录。模型输出可能随服务版本变化。

离线补全题库可执行 `python -m scripts.fill_gold_sql`，在 runs/ 下查看副本。
