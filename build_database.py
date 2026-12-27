from pathlib import Path
import pandas as pd
import sqlite3

# 1. 读取数据
DATA = Path(__file__).resolve().parent / "data"
raw = pd.read_csv(DATA / "iot_pandas_independent_practice.csv")
clean = raw.copy()

# 2. 数据类型转换
clean["timestamp"] = pd.to_datetime(clean["timestamp"], errors="coerce")

cols = ["temperature", "humidity", "battery_voltage"]

for col in cols:
    clean[col] = pd.to_numeric(clean[col], errors="coerce")

# 3. 删除重复采集记录
clean = clean.drop_duplicates(subset=["sensor_id", "timestamp"]).copy()

# 4. 使用中位数填补数值缺失
for col in cols:
    clean[col] = clean[col].fillna(clean[col].median())

# 5. IQR 异常检测与标记
for col in cols:
    q1 = clean[col].quantile(0.25)
    q3 = clean[col].quantile(0.75)

    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    clean[f"{col}_outlier"] = (clean[col] < lower) | (clean[col] > upper)

# 6. 按时间排序
clean = clean.sort_values("timestamp")

# 7. 查看清洗结果
print(clean)
print(clean.shape)


# 8. 创建持久化数据库
conn = sqlite3.connect(DATA / "sensors.db")


# 9.创建数据表
devices = clean[["sensor_id", "location"]].drop_duplicates()
sensor_readings = clean.drop(columns=["location"])

devices.to_sql(name="devices", con=conn, if_exists="replace", index=False)
sensor_readings.to_sql(
    name="sensor_readings", con=conn, if_exists="replace", index=False
)

conn.close()
