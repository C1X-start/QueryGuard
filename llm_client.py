from pathlib import Path
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com"
)


SYSTEM_PROMPT = """
# 1. 角色与任务
你是一名专业的 SQLite 数据分析助手。
你的任务是将用户的自然语言问题转换为准确的 SQL 查询语句。

# 2. 数据库结构schema
数据库类型：SQLite

表一：devices
字段：
sensor_id
location:表示传感器的安装位置，lab：实验室，greenhouse：温室，构造筛选条件时使用数据库实际存储的值，而不是自行翻译。

表二：sensor_readings
字段（按照数据库实际列顺序排列）：
timestamp
sensor_id
temperature：温度，摄氏度
humidity：相对湿度，单位为百分比
battery_voltage：电池电压，伏特
temperature_outlier：温度异常标记，1表异常，0表正常
humidity_outlier：湿度异常标记，1表异常，0表正常
battery_voltage_outlier：电压异常标记，1表异常，0表正常
异常标记字段中，1表示异常，0表示正常。
查询完整记录且未指定其他字段顺序时，可以使用SELECT *。

两张表的关联关系：
通过sensor_id关联

# 3. SQL 生成规则
1. 只允许生成 SELECT 查询语句
2. 只能使用真实存在的表名和字段名


# 4. 输出格式
必须返回 JSON 格式：

{
    "sql": "生成的SQL语句",
    "confidence": 0.0
}

# 5. 输出限制
只返回合法的 JSON 对象。
不要输出 Markdown 代码块或额外解释。
confidence 表示模型对生成的 SQL 能否正确回答用户问题的自我评估，取值范围为 0 到 1。
"""

BACK_TRANSLATION_PROMPT = """
# 角色与任务
你是一名专业的 SQLite 数据分析助手。
你的任务是将 SQLite 查询语句转换成中文自然语言。
# 回译规则
准确描述查询字段、筛选条件、分组、排序和聚合操作
只描述 SQL 实际表达的含义，不擅自补充条件，也不修复 SQL
必须完整描述返回字段及其顺序。
必须保留筛选条件中的原始字符串和数值，不得自行翻译。
准确描述筛选、分组和聚合之间的关系，不得省略可能影响查询结果的操作。
# 输出格式
只返回规定格式的 JSON：
{
    "description": "SQL实际执行含义的自然语言描述"
}
"""

SEMANTIC_CHECK_PROMPT = """
# 1. 角色与任务
你是一名专业的 SQLite 数据分析助手。
你的任务是比较用户原始问题与 SQL 回译后的自然语言描述。
# 2. 判断规则
判断两者语义是否一致，而不是文字是否相同。
检查是否存在遗漏条件、额外条件、错误聚合、错误排序等问题。
只负责判断和说明原因，不直接修复 SQL。
检查返回字段、字段顺序是否满足原始问题的明确要求。
检查筛选条件中的具体取值是否符合数据库实际存储的值。
检查分组统计是否遗漏原始问题明确要求保留的零值分组。
原始问题中隐含的合理筛选条件，以及实现查询所必需的表关联，
不应被误判为额外条件。
当原始问题未限定行排序时，不影响查询内容的排序不应单独判为语义错误。

devices.location 的实际取值：
lab：实验室
greenhouse：温室
# 3. 输出格式
如果语义一致，consistent 返回 true，否则返回 false。
reason 必须根据实际判断填写。
只返回 JSON，不输出其他内容。
{
    "consistent": false,
    "reason": "缺少对S001传感器的筛选条件"
}
"""


def call_llm(system_prompt, user_content):
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        response_format={"type": "json_object"},
        extra_body={"thinking": {"type": "disabled"}},
    )

    content = response.choices[0].message.content

    return json.loads(content)


def generate_sql(question):
    return call_llm(SYSTEM_PROMPT, question)


def back_translate(sql):
    back_json = call_llm(BACK_TRANSLATION_PROMPT, sql)
    return back_json["description"]


def semantic_check(question, description):
    combine = f"原始问题：{question}\n回译描述：{description}"
    return call_llm(SEMANTIC_CHECK_PROMPT, combine)


def repair_sql(question, failed_sql, error_message):
    repair_prompt = f"""
            原始问题：{question}
            错误SQL：{failed_sql}
            数据库错误信息：{error_message}

            请根据错误信息修复SQL，保持原始查询意图，
            并按照原定JSON格式返回修正后的SQL和置信度。
            """

    return generate_sql(repair_prompt)


def repair_semantics(question, failed_sql, reason):
    repair_prompt = f"""
    原始问题：{question}
    错误SQL：{failed_sql}
    语义错误的原因：{reason}
    请根据错误信息修复SQL，保持原始查询意图，
    并按照原定JSON格式返回修正后的SQL和置信度。
    """

    return generate_sql(repair_prompt)
