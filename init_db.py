import pymysql
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SQL_FILE = os.path.join(SCRIPT_DIR, 'database', 'adb_toolkit.sql')

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_PORT = 3306
DB_NAME = 'adb_toolkit'

try:
    print(f"正在连接到本地MySQL ({DB_HOST}:{DB_PORT})...")
    conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT
    )
    cursor = conn.cursor()
    print("连接成功! 正在创建数据库和表结构...")
    
    if os.path.exists(SQL_FILE):
        with open(SQL_FILE, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        statements = [s.strip() for s in sql_content.split(';') if s.strip()]
        for statement in statements:
            if statement:
                cursor.execute(statement)
        print(f"已从SQL文件导入数据库结构: {SQL_FILE}")
    else:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        cursor.execute(f"USE {DB_NAME};")
        
        table_sql = """
            CREATE TABLE IF NOT EXISTS app_action_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                action_type VARCHAR(50),
                total_count INT,
                success_count INT,
                fail_count INT,
                target_apps TEXT,
                failed_apps TEXT,
                action_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                device_model VARCHAR(150) DEFAULT '未知设备'
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
        """
        cursor.execute(table_sql)
        print("已创建默认表结构")
    
    conn.commit()
    print(f"数据库 `{DB_NAME}` 和表 `app_action_logs` 已就绪。")
    conn.close()
except Exception as e:
    print(f"错误: {e}")
    sys.exit(1)
