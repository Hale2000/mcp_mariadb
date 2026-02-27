import mariadb
import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

conn = mariadb.connect(
    host=config["host"],
    port=config["port"],
    user=config["user"],
    password=config["password"]
)

cursor = conn.cursor()
cursor.execute(f"ALTER DATABASE `{config['database']}` CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci")
conn.commit()
conn.close()

conn = mariadb.connect(
    host=config["host"],
    port=config["port"],
    user=config["user"],
    password=config["password"],
    database=config["database"]
)

cursor = conn.cursor()
cursor.execute("SET NAMES utf8mb4")
cursor.execute("SET CHARACTER SET utf8mb4")

cursor.execute("DROP TABLE IF EXISTS students")
conn.commit()

create_sql = "CREATE TABLE students (id INT PRIMARY KEY AUTO_INCREMENT, student_id VARCHAR(20) UNIQUE NOT NULL, name VARCHAR(100) NOT NULL, age INT, gender VARCHAR(10), major VARCHAR(100), grade VARCHAR(20), enrollment_date DATE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
cursor.execute(create_sql)
conn.commit()

sample_data = [
    ("2024001", "张三", 20, "男", "计算机科学与技术", "大一", "2024-09-01"),
    ("2024002", "李四", 21, "女", "软件工程", "大二", "2023-09-01"),
    ("2024003", "王五", 19, "男", "人工智能", "大一", "2024-09-01"),
]
insert_sql = "INSERT INTO students (student_id, name, age, gender, major, grade, enrollment_date) VALUES (%s, %s, %s, %s, %s, %s, %s)"
cursor.executemany(insert_sql, sample_data)
conn.commit()

cursor_dict = conn.cursor(dictionary=True)
cursor_dict.execute("SELECT * FROM students")
students = cursor_dict.fetchall()
for s in students:
    print(f"ID: {s['id']}, 姓名: {s['name']}, 专业: {s['major']}")

conn.close()
print("完成！")
