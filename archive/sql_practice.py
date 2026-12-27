from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

import sqlite3

conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE sensors (
        sensor_id TEXT,
        temperature REAL,
        humidity REAL
    )
""")

cursor.executemany(
    "INSERT INTO sensors VALUES (?, ?, ?)",
    [("S001", 24.5, 45), ("S001", 26.3, 48), ("S002", 29.2, 67)],
)

cursor.execute("""
CREATE TABLE devices (
    sensor_id TEXT PRIMARY KEY,
    location TEXT
)
""")

cursor.executemany(
    "INSERT INTO devices VALUES (?, ?)", [("S001", "lab"), ("S002", "greenhouse")]
)


# 在这里编写 SQL 查询
sql = """
SELECT devices.location,sensors.temperature
FROM sensors
JOIN devices
ON sensors.sensor_id = devices.sensor_id
WHERE devices.location = 'lab';
"""

cursor.execute(sql)
print(cursor.fetchall())

conn.close()
