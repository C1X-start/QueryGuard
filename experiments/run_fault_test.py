from pathlib import Path
from uuid import uuid4
import json
import sqlite3
from sql_executor import execute_sql
from repair_pipeline import execute_with_repair
from semantic_pipeline import execute_with_semantics
from evaluator import compare_results

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "runs" / uuid4().hex
OUTPUT.mkdir(parents=True)
print(f"Output: {OUTPUT}")

with open(ROOT / "results" / "baseline_test_evaluated_01.json", encoding="utf-8") as file:
    records = json.load(file)

# 人工构造的故障，题号对应正式测试集
faults = [
    (
        9,
        "字段不存在",
        "SELECT MAX(temp) FROM sensor_readings WHERE sensor_id = 'S002';",
    ),
    (
        31,
        "表不存在",
        "SELECT MAX(r.temperature) FROM sensor_reading r JOIN devices d ON r.sensor_id = d.sensor_id WHERE d.location = 'lab';",
    ),
    (
        3,
        "遗漏筛选条件",
        "SELECT temperature FROM sensor_readings WHERE temperature > 27;",
    ),
    (14, "遗漏异常过滤", "SELECT AVG(temperature) FROM sensor_readings;"),
    (
        25,
        "排序方向错误",
        "SELECT temperature FROM sensor_readings ORDER BY temperature DESC LIMIT 5;",
    ),
    (
        38,
        "聚合字段错误",
        "SELECT d.location FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id GROUP BY d.location HAVING AVG(r.temperature) > 60;",
    ),
]

counts = {"A": 0, "B": 0, "C": 0}

with open(OUTPUT / "fault_test_01.jsonl", "x", encoding="utf-8") as file:

    for number, fault_type, sql in faults:
        record = records[number - 1]

        question = record["question"]
        gold = record["gold_result"]
        ordered = record["ordered"]

        report = {
            "case_number": number,
            "fault_type": fault_type,
            "question": question,
            "injected_sql": sql,
            "gold_result": gold,
            "ordered": ordered,
        }

        # A组：直接执行故障SQL
        try:
            a_result = execute_sql(sql)
            a_ok = compare_results(gold, a_result, ordered)
        except sqlite3.Error:
            a_ok = False

        counts["A"] += a_ok
        report["a_correct"] = a_ok

        # B、C组：执行修复与语义修复
        try:
            # 人工注入SQL没有真实模型置信度
            b = execute_with_repair(question, sql, None)
            b_ok = compare_results(gold, b["query_result"], ordered)
            counts["B"] += b_ok

            report["B"] = b
            report["b_correct"] = b_ok

            c = execute_with_semantics(question, b)
            c_ok = compare_results(gold, c["query_result"], ordered)
            counts["C"] += c_ok

            report["C"] = c
            report["c_correct"] = c_ok

            print(f"T{number:02d} {fault_type}")
            print(f"A:{a_ok} B:{b_ok} C:{c_ok}")

        except Exception as e:
            report["error"] = str(e)
            print(e)

        file.write(json.dumps(report, ensure_ascii=False) + "\n")
        file.flush()

print("故障注入实验结果：")
for group, count in counts.items():
    print(f"{group}组：{count}/{len(faults)}")
