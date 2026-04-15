# -*- coding: utf-8 -*-
import subprocess
import sys
import time
import webbrowser
import os
import socket

REQUIRED_PACKAGES = {
    "flask": "flask",
    "pymysql": "pymysql",
    "pandas": "pandas",
    "openpyxl": "openpyxl"
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRCPY_DIR = os.path.join(SCRIPT_DIR, "scrcpy-win64-v3.3.3")
SCRCPY_EXE = os.path.join(SCRCPY_DIR, "scrcpy.exe")
SCRCPY_VERSION = "v3.3.3"
SCRCPY_DOWNLOAD_URL = f"https://github.com/Genymobile/scrcpy/releases/download/{SCRCPY_VERSION}/scrcpy-win64-{SCRCPY_VERSION}.zip"
TEMP_ZIP = os.path.join(SCRIPT_DIR, "scrcpy_temp.zip")

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_PORT = 3306
DB_NAME = 'adb_toolkit'
SQL_FILE = os.path.join(SCRIPT_DIR, 'database', 'adb_toolkit.sql')

def check_and_install_dependencies():
    """检测并自动安装缺失的依赖"""
    print("正在检查系统环境与依赖...")
    for module_name, package_name in REQUIRED_PACKAGES.items():
        try:
            __import__(module_name)
        except ImportError:
            print(f"正在自动安装缺失的依赖: {package_name}，请稍候...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package_name], 
                                     creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                print(f"{package_name} 安装成功")
            except Exception as e:
                print(f"{package_name} 安装失败: {e}")
                print("请尝试手动运行: pip install " + package_name)
                sys.exit(1)

def check_database_exists():
    """检查数据库是否存在"""
    try:
        import pymysql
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
    """初始化数据库"""
    import pymysql
    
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
    """确保数据库存在"""
    print("=" * 50)
    print("检查数据库状态...")
    print("=" * 50)

    if check_database_exists():
        print(f"数据库 '{DB_NAME}' 已存在，跳过创建。")
        return True
    else:
        print(f"数据库 '{DB_NAME}' 不存在，正在创建...")
        return init_database()

def check_scrcpy_exists():
    """检查scrcpy是否存在"""
    if os.path.exists(SCRCPY_EXE):
        print(f"scrcpy 已存在: {SCRCPY_DIR}")
        return True
    return False

def download_scrcpy():
    """下载scrcpy"""
    import zipfile
    import urllib.request
    
    print("=" * 50)
    print("正在下载 scrcpy...")
    print("=" * 50)
    print(f"下载地址: {SCRCPY_DOWNLOAD_URL}")
    
    try:
        print("下载中，请稍候...")
        urllib.request.urlretrieve(SCRCPY_DOWNLOAD_URL, TEMP_ZIP)
        print(f"下载完成: {TEMP_ZIP}")
        return True
    except Exception as e:
        print(f"下载失败: {e}")
        print("请手动下载 scrcpy 并解压到项目目录")
        print(f"下载地址: {SCRCPY_DOWNLOAD_URL}")
        return False

def extract_scrcpy():
    """解压scrcpy"""
    import zipfile
    
    print("=" * 50)
    print("正在解压 scrcpy...")
    print("=" * 50)
    
    try:
        with zipfile.ZipFile(TEMP_ZIP, 'r') as zip_ref:
            zip_ref.extractall(SCRIPT_DIR)
        print(f"解压完成: {SCRCPY_DIR}")
        
        if os.path.exists(TEMP_ZIP):
            os.remove(TEMP_ZIP)
            print("已清理临时文件")
        
        return True
    except Exception as e:
        print(f"解压失败: {e}")
        return False

def ensure_scrcpy():
    """确保scrcpy存在"""
    print("=" * 50)
    print("检查 scrcpy 状态...")
    print("=" * 50)
    
    if check_scrcpy_exists():
        return True
    
    print("scrcpy 不存在，正在下载...")
    
    if not download_scrcpy():
        return False
    
    if not extract_scrcpy():
        return False
    
    if check_scrcpy_exists():
        print("scrcpy 安装成功!")
        return True
    else:
        print("scrcpy 安装失败，请手动安装")
        return False

def wait_for_port(port, host='127.0.0.1', timeout=10):
    """等待指定端口被监听"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            if result == 0:
                return True
        time.sleep(0.5)
    return False

def main():
    print("=" * 50)
    print("ADB Toolkit Web Pro 启动器")
    print("=" * 50)
    print()
    
    check_and_install_dependencies()
    
    print()
    if not ensure_database():
        print("数据库初始化失败，请检查MySQL服务是否启动")
        input("按下回车键退出...")
        sys.exit(1)
    
    print()
    if not ensure_scrcpy():
        print("scrcpy 初始化失败，请手动下载安装")
        input("按下回车键退出...")
        sys.exit(1)
    
    print()
    print("正在启动 ADB Toolkit Web 服务...")
    app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")
    
    try:
        server_process = subprocess.Popen([sys.executable, app_path])
        
        print("等待服务初始化...")
        if wait_for_port(5000):
            print("服务已就绪，正在为您打开浏览器...")
            webbrowser.open("http://127.0.0.1:5000")
        else:
            print("服务启动超时，请手动访问 http://127.0.0.1:5000")
            
        print()
        print("=" * 50)
        print("提示：请不要关闭此窗口，服务正在后台运行。")
        print("如需停止服务，请直接关闭此窗口或按下 Ctrl+C。")
        print("=" * 50)
        print()
        
        server_process.wait()
        
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        if 'server_process' in locals():
            server_process.terminate()
    except Exception as e:
        print(f"启动失败: {e}")
        input("按下回车键退出...")

if __name__ == "__main__":
    main()
