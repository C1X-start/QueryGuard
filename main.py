import sqlite3
from llm_client import generate_sql
from repair_pipeline import execute_with_repair
from semantic_pipeline import execute_with_semantics


def main():
    question = input("请输入你的问题:")
    generated = generate_sql(question)
    print("初始 SQL:", generated["sql"])
    try:
        executed = execute_with_repair(question, generated["sql"], generated["confidence"])
        result = execute_with_semantics(question, executed)
    except sqlite3.Error as error:
        print("SQL 执行失败:", error)
        return

    print("执行修复次数:", result["repair_count"])
    print("语义修复次数:", result["semantic_repair_count"])
    print("最终 SQL:", result["final_sql"])
    print("模型自报置信度:", result["confidence"])
    print("查询结果:", result["query_result"])


if __name__ == "__main__":
    main()
