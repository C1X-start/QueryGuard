from pathlib import Path
import json
import sqlite3
from repair_pipeline import execute_with_repair
from evaluator import compare_results

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "results" / "baseline_dev_evaluated_01.json", "r", encoding="utf-8") as file:
    records = json.load(file)

a_correct = 0
b_correct = 0
total_repairs = 0

for record in records:
    # 1. 读取 A 组原有的正确性判断，累计正确数量
    a_correct += record["correct"]
    # 2. 提取 question、generated_sql、confidence
    question = record["question"]
    generated_sql = record["generated_sql"]
    confidence = record["confidence"]
    # 3. 调用 execute_with_repair() 获取 B 组结果
    try:
        b_result = execute_with_repair(question, generated_sql, confidence)
        # 4. 将 B 组查询结果与 gold_result 比较

        gold_sql = record["gold_sql"]
        gold_result = record["gold_result"]

        if compare_results(gold_result, b_result["query_result"]):
            b_correct += 1

        total_repairs += b_result["repair_count"]
    except sqlite3.Error as e:
        print(e)
        print("sql执行失败")
# 6. 输出 A、B 两组准确率和总修复次数
print(a_correct, b_correct, total_repairs)
