from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]

conn = sqlite3.connect((ROOT / "data" / "sensors.db").as_uri() + "?mode=ro", uri=True)
cursor = conn.cursor()

sql = """
SELECT devices.location ,AVG(sensor_readings.battery_voltage) 
FROM sensor_readings 
JOIN devices 
ON sensor_readings.sensor_id = devices.sensor_id   
GROUP BY  devices.location
ORDER BY AVG(sensor_readings.battery_voltage) ASC ,devices.location ASC ;

"""

cursor.execute(sql)
print(cursor.fetchall())

conn.close()
# "统计每个安装位置的平均电池电压，依次返回安装位置和平均电压，按平均电压升序排列，相同时按安装位置升序",


# SELECT [DISTINCT] 字段或聚合函数
# FROM 表名
# JOIN 另一张表
# ON 关联条件
# WHERE 行筛选条件
# GROUP BY 分组字段
# HAVING 分组筛选条件
# ORDER BY 排序字段
# LIMIT 返回数量;
