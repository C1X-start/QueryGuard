from llm_client import back_translate, semantic_check, repair_semantics
from sql_executor import execute_sql
from repair_pipeline import execute_with_repair


def execute_with_semantics(question, previous_result):

    b_result = previous_result.copy()
    # 2. 从 B 组结果中提取 final_sql
    final_sql = b_result["final_sql"]
    # 3. 调用 back_translate() 获取回译描述
    back_result = back_translate(final_sql)
    # 4. 调用 semantic_check() 判断语义一致性
    semantic_result = semantic_check(question, back_result)
    # 5. 如果语义一致，直接返回 B 组结果
    b_result["semantic_repair_count"] = 0
    b_result["consistent"] = semantic_result["consistent"]
    b_result["reason"] = semantic_result["reason"]

    if semantic_result["consistent"]:
        return b_result
    else:
        failed_sql = final_sql
        reason = semantic_result["reason"]
        c_repaired = repair_semantics(question, failed_sql, reason)
        c_final_sql = c_repaired["sql"]
        c_confidence = c_repaired["confidence"]
        c_result = execute_sql(c_final_sql)
        b_result["final_sql"] = c_final_sql
        b_result["query_result"] = c_result
        b_result["confidence"] = c_confidence
        b_result["semantic_repair_count"] = 1
        return b_result


if __name__ == "__main__":
    question = "查询S001传感器的平均温度"

    correct_sql = """
    SELECT AVG(temperature)
    FROM sensor_readings
    WHERE sensor_id = 'S001';
    """

    wrong_sql = """
    SELECT AVG(temperature)
    FROM sensor_readings;
    """

    print("测试1：正确SQL")
    executed = execute_with_repair(question, correct_sql, 0.95)
    print(execute_with_semantics(question, executed))

    print("-" * 50)

    print("测试2：语义错误SQL")
    executed = execute_with_repair(question, wrong_sql, 0.95)
    print(execute_with_semantics(question, executed))
