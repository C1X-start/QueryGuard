from pathlib import Path
import json
import sqlite3
from repair_pipeline import execute_with_repair
from evaluator import compare_results
from semantic_pipeline import execute_with_semantics

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "results" / "baseline_dev_evaluated_02.json", "r", encoding="utf-8") as file:
    records = json.load(file)

a_correct = 0
b_correct = 0
c_correct = 0
total_repairs = 0
total_semantic_repairs = 0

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
        continue

    try:
        c_result = execute_with_semantics(question, b_result)
        if compare_results(gold_result, c_result["query_result"]):
            c_correct += 1

        total_semantic_repairs += c_result["semantic_repair_count"]
        print("-" * 50)
        print("原始问题：", question)
        print("标准SQL：", gold_sql)
        print("初始SQL：", generated_sql)
        print("B组SQL：", b_result["final_sql"])
        print("C组SQL：", c_result["final_sql"])

        print("标准结果：", gold_result)
        print("C组结果：", c_result["query_result"])

        print("修复前语义一致性：", c_result["consistent"])
        print("判断理由：", c_result["reason"])
        print("是否正确：", compare_results(gold_result, c_result["query_result"]))

    except sqlite3.Error as e:
        print(e)
        print("sql执行失败")

total = len(records)

print(f"总题数：{total}")
print(f"A组准确率：{a_correct / total:.2%}")
print(f"B组准确率：{b_correct / total:.2%}")
print(f"C组准确率：{c_correct / total:.2%}")
print(f"执行错误修复次数：{total_repairs}")
print(f"语义修复次数：{total_semantic_repairs}")
