from pathlib import Path
import sqlite3


def execute_sql(sql):
    # 1. 以只读模式连接数据库 ro =Read Only
    conn = sqlite3.connect((Path(__file__).resolve().parent / "data" / "sensors.db").as_uri() + "?mode=ro", uri=True)
    try:
        # 2. 创建游标
        cursor = conn.cursor()
        # 3. 执行传入的 SQL
        cursor.execute(sql)
        # 4. 获取查询结果
        result = cursor.fetchall()
        # 6. 返回查询结果
        return result
    finally:
        # 5. 关闭数据库连接
        conn.close()
