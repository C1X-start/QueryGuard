import sqlite3
from llm_client import repair_sql
from sql_executor import execute_sql


def execute_with_repair(question, sql, confidence):
    record = {
        "final_sql": None,
        "confidence": None,
        "query_result": None,
        "repair_count": 0,
    }
    try:
        query_result = execute_sql(sql)
        record["final_sql"] = sql
        record["confidence"] = confidence
        record["query_result"] = query_result
        return record

    except sqlite3.Error as e:
        # 将错误信息转换成字符串
        error_message = str(e)

        # 调用 repair_sql() 修复 SQL
        result2 = repair_sql(question, sql, error_message)
        # 提取修复后的 SQL 和置信度
        r_sql = result2["sql"]
        r_confidence = result2["confidence"]
        # 再次执行 SQL
        r_result = execute_sql(r_sql)
        record["final_sql"] = r_sql
        record["confidence"] = r_confidence
        record["query_result"] = r_result
        record["repair_count"] = 1
        # 返回修复后的结果
        return record


if __name__ == "__main__":
    question = "查询所有传感器的平均温度"

    # 测试一：正确 SQL
    result1 = execute_with_repair(
        question, "SELECT AVG(temperature) FROM sensor_readings;", 0.95
    )
    print(result1)

    # 测试二：错误 SQL
    result2 = execute_with_repair(
        question, "SELECT AVG(temp) FROM sensor_readings;", 0.95
    )
    print(result2)
