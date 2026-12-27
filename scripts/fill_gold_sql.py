from pathlib import Path
from uuid import uuid4
import json
from sql_executor import execute_sql

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "runs" / uuid4().hex
OUTPUT.mkdir(parents=True)
print(f"Output: {OUTPUT}")

answers = {
    "T04": "SELECT temperature, humidity FROM sensor_readings WHERE temperature > 25 AND humidity > 60;",
    "T06": "SELECT battery_voltage FROM sensor_readings WHERE battery_voltage_outlier = 1;",
    "T07": "SELECT sensor_id, temperature FROM sensor_readings WHERE timestamp = '2026-12-02 12:00:00';",
    "T08": "SELECT temperature, humidity FROM sensor_readings WHERE temperature_outlier = 0 AND humidity_outlier = 0;",
    "T09": "SELECT MAX(temperature) FROM sensor_readings WHERE sensor_id = 'S002';",
    "T10": "SELECT MIN(humidity) FROM sensor_readings WHERE sensor_id = 'S001';",
    "T11": "SELECT AVG(battery_voltage) FROM sensor_readings;",
    "T13": "SELECT COUNT(*) FROM sensor_readings WHERE temperature > 25;",
    "T15": "SELECT MAX(temperature) - MIN(temperature) FROM sensor_readings;",
    "T16": "SELECT COUNT(*) FROM sensor_readings WHERE sensor_id = 'S002' AND humidity_outlier = 1;",
    "T17": "SELECT sensor_id, MAX(temperature) FROM sensor_readings GROUP BY sensor_id;",
    "T18": "SELECT sensor_id, MIN(humidity) FROM sensor_readings GROUP BY sensor_id;",
    "T19": "SELECT sensor_id, AVG(battery_voltage) FROM sensor_readings GROUP BY sensor_id;",
    "T22": "SELECT sensor_id FROM sensor_readings GROUP BY sensor_id HAVING AVG(temperature) > 27;",
    "T24": "SELECT timestamp, COUNT(*) FROM sensor_readings GROUP BY timestamp;",
    "T25": "SELECT temperature FROM sensor_readings ORDER BY temperature ASC LIMIT 5;",
    "T26": "SELECT humidity FROM sensor_readings ORDER BY humidity DESC LIMIT 3;",
    "T27": "SELECT timestamp, temperature FROM sensor_readings WHERE sensor_id = 'S001' ORDER BY timestamp DESC LIMIT 3;",
    "T28": "SELECT battery_voltage FROM sensor_readings ORDER BY battery_voltage ASC LIMIT 5;",
    "T30": "SELECT timestamp, temperature FROM sensor_readings WHERE sensor_id = 'S002' ORDER BY timestamp ASC LIMIT 3;",
}
answers.update(
    {
        "T23": "SELECT sensor_id, MAX(temperature) - MIN(temperature) FROM sensor_readings GROUP BY sensor_id;",
        "T31": "SELECT MAX(r.temperature) FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id WHERE d.location = 'lab';",
        "T32": "SELECT AVG(r.humidity) FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id WHERE d.location = 'greenhouse';",
        "T33": "SELECT d.location, COUNT(r.sensor_id) FROM devices d LEFT JOIN sensor_readings r ON d.sensor_id = r.sensor_id GROUP BY d.location;",
        "T34": "SELECT d.location, MIN(r.battery_voltage) FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id GROUP BY d.location;",
        "T39": "SELECT d.location, AVG(r.battery_voltage) FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id GROUP BY d.location ORDER BY AVG(r.battery_voltage) ASC, d.location ASC;",
        "T40": "SELECT r.timestamp, r.sensor_id, r.temperature, r.humidity FROM sensor_readings r JOIN devices d ON r.sensor_id = d.sensor_id WHERE d.location = 'greenhouse' AND r.humidity > 60 AND r.temperature_outlier = 0;",
    }
)

# 读取题库
with open(ROOT / "data" / "test_questions.json", "r", encoding="utf-8") as file:
    questions = json.load(file)

# 填充并验证标准SQL
for test in questions:
    if test["id"] in answers and not test["gold_sql"].strip():
        sql = answers[test["id"]]
        result = execute_sql(sql)
        test["gold_sql"] = sql

        print(test["id"], test["question"])
        print(sql)
        print(result)
        print("-" * 50)

# 保存题库
with open(OUTPUT / "test_questions.json", "x", encoding="utf-8") as file:
    json.dump(questions, file, ensure_ascii=False, indent=4)

completed = sum(bool(test["gold_sql"].strip()) for test in questions)
print(f"已填写标准SQL：{completed}/{len(questions)}")
