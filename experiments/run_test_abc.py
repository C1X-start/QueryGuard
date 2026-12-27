from pathlib import Path
from uuid import uuid4
import json
from repair_pipeline import execute_with_repair
from semantic_pipeline import execute_with_semantics
from evaluator import compare_results

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "runs" / uuid4().hex
OUTPUT.mkdir(parents=True)
print(f"Output: {OUTPUT}")

with open(ROOT / "results" / "baseline_test_evaluated_01.json", encoding="utf-8") as file:
    records = json.load(file)

a_correct = 0
b_correct = 0
c_correct = 0

improved = 0
degraded = 0
total_semantic_repairs = 0

# x模式：文件已存在时拒绝覆盖
with open(OUTPUT / "abc_test_evaluated_01.jsonl", "x", encoding="utf-8") as file:

    for index, record in enumerate(records, 1):

        question = record["question"]
        sql = record["generated_sql"]
        confidence = record["confidence"]
        gold_result = record["gold_result"]
        ordered = record["ordered"]

        a_correct += record["correct"]

        report = {
            "case_number": index,
            "question": question,
            "A": record,
            "B": None,
            "C": None,
            "b_correct": False,
            "c_correct": False,
            "error": None,
        }

        try:
            b_result = execute_with_repair(question, sql, confidence)

            report["B"] = b_result

            b_ok = compare_results(gold_result, b_result["query_result"], ordered)

            report["b_correct"] = b_ok
            b_correct += b_ok

            c_result = execute_with_semantics(question, b_result)

            report["C"] = c_result

            c_ok = compare_results(gold_result, c_result["query_result"], ordered)

            report["c_correct"] = c_ok
            c_correct += c_ok

            total_semantic_repairs += c_result["semantic_repair_count"]

            if not b_ok and c_ok:
                improved += 1

            if b_ok and not c_ok:
                degraded += 1

            print(f"{index}/{len(records)} B:{b_ok} C:{c_ok}")

        except Exception as e:
            report["error"] = str(e)
            print(f"第{index}题出现异常：{e}")

        file.write(json.dumps(report, ensure_ascii=False) + "\n")
        file.flush()

total = len(records)

print("=" * 50)
print(f"A组准确率：{a_correct / total:.2%}")
print(f"B组准确率：{b_correct / total:.2%}")
print(f"C组准确率：{c_correct / total:.2%}")
print(f"语义修复次数：{total_semantic_repairs}")
print(f"由错变对：{improved}")
print(f"由对变错：{degraded}")
