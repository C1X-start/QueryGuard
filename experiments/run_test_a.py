from pathlib import Path
from uuid import uuid4
import json
import sqlite3
from llm_client import generate_sql
from sql_executor import execute_sql
from evaluator import compare_results

ROOT = Path(__file__).resolve().parents[1]


def main():
    OUTPUT = ROOT / "runs" / uuid4().hex
    OUTPUT.mkdir(parents=True)
    print(f"Output: {OUTPUT}")
    # 读取题库
    with open(ROOT / "data" / "test_questions.json", "r", encoding="utf-8") as file:
        result = json.load(file)

    total = len(result)
    execution_cnt = 0
    correct_cnt = 0
    records = []
    # 使用 for 循环遍历题目和答案
    for test in result:
        gold_sql = test["gold_sql"]
        gold_result = execute_sql(gold_sql)
        ordered = test.get("ordered", False)
        # 3. 从当前题目中提取 question
        question = test["question"]
        print(question)
        # 4. 调用大模型生成 SQL 和置信度
        llm_result = generate_sql(question)
        sql = llm_result["sql"]
        confidence = llm_result["confidence"]
        print(sql, confidence, sep="\n")
        record = {
            "question": question,
            "gold_sql": gold_sql,
            "generated_sql": sql,
            "confidence": confidence,
            "gold_result": gold_result,
            "query_result": None,
            "execution_success": False,
            "correct": False,
            "error": None,
            "ordered": ordered,
        }
        try:
            # 5. 执行生成的 SQL，并捕获数据库异常
            query_result = execute_sql(sql)
            record["query_result"] = query_result
            record["execution_success"] = True
            execution_cnt += 1
            print(query_result)
            if compare_results(gold_result, query_result, ordered):
                correct_cnt += 1
                record["correct"] = compare_results(gold_result, query_result, ordered)
                print("查询结果一致")

            else:
                print("查询结果不一致")

        except sqlite3.Error as e:
            record["error"] = str(e)
            print("sql执行失败")
            print(e)
        records.append(record)
        print("-" * 50)

    with open(OUTPUT / "baseline_test_evaluated_01.json", "x", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=4)
    print(
        f"总题数：{total}",
        f"执行成功数：{execution_cnt}",
        f"结果正确数：{correct_cnt}",
        f"SQL执行成功率：{execution_cnt/total:.2%}",
        f"执行结果准确率：{correct_cnt/total:.2%}",
        f"执行成功但结果不匹配：{execution_cnt-correct_cnt}",
    )


if __name__ == "__main__":
    main()
