import pymysql
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_PORT = 3306
DB_NAME = 'adb_toolkit'
SQL_FILE = os.path.join(SCRIPT_DIR, 'database', 'adb_toolkit.sql')

def check_database_exists():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        cursor = conn.cursor()
        cursor.execute(f"SHOW DATABASES LIKE '{DB_NAME}'")
        result = cursor.fetchone()
        conn.close()
        return result is not None
    except Exception as e:
        print(f"检查数据库时出错: {e}")
        return False

def init_database():
    if not os.path.exists(SQL_FILE):
        print(f"错误: SQL文件不存在 - {SQL_FILE}")
        return False

    try:
        print(f"正在连接到本地MySQL ({DB_HOST}:{DB_PORT})...")
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        cursor = conn.cursor()

        print("读取SQL文件...")
        with open(SQL_FILE, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        statements = [s.strip() for s in sql_content.split(';') if s.strip()]

        print("正在创建数据库和表结构...")
        for statement in statements:
            if statement:
                cursor.execute(statement)

        conn.commit()
        conn.close()
        print(f"数据库 '{DB_NAME}' 创建成功并导入了表结构!")
        return True

    except Exception as e:
        print(f"初始化数据库时出错: {e}")
        return False

def ensure_database():
    print("=" * 50)
    print("检查数据库状态...")
    print("=" * 50)

    if check_database_exists():
        print(f"数据库 '{DB_NAME}' 已存在，跳过创建。")
        return True
    else:
        print(f"数据库 '{DB_NAME}' 不存在，正在创建...")
        return init_database()

if __name__ == "__main__":
    success = ensure_database()
    sys.exit(0 if success else 1)
