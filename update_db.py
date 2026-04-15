import pymysql
import sys

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_PORT = 3306
DB_NAME = 'adb_toolkit'

try:
    print("正在连接到本地MySQL...")
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
        database=DB_NAME
    )
    cursor = conn.cursor()
    cursor.execute("ALTER TABLE app_action_logs ADD COLUMN device_model VARCHAR(150) DEFAULT '未知设备';")
    conn.commit()
    print("添加 device_model 列成功")
    conn.close()
except Exception as e:
    print(f"错误: {e}")
