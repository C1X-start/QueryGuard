import sqlite3
from llm_client import generate_sql
from sql_executor import execute_sql


def main():
    # 1. 使用 input() 获取用户问题
    question = input("请输入你的问题:")
    # 2. 调用 generate_sql() 获取返回字典
    llm_result = generate_sql(question)
    # 3. 从字典中提取 sql 和 confidence
    sql = llm_result["sql"]
    confidence = llm_result["confidence"]
    # 打印 SQL、置信度
    print(sql, confidence, sep="\n")
    try:
        # 4. 调用 execute_sql() 获取数据库查询结果
        query_result = execute_sql(sql)
        # 5. 打印查询结果
        print(query_result)
    except sqlite3.Error as error:
        print("SQL执行失败")
        print(error)


if __name__ == "__main__":
    main()
