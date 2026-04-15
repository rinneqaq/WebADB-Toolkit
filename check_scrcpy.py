import os
import sys
import zipfile
import urllib.request
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRCPY_DIR = os.path.join(SCRIPT_DIR, "scrcpy-win64-v3.3.3")
SCRCPY_EXE = os.path.join(SCRCPY_DIR, "scrcpy.exe")
SCRCPY_VERSION = "v3.3.3"
SCRCPY_DOWNLOAD_URL = f"https://github.com/Genymobile/scrcpy/releases/download/{SCRCPY_VERSION}/scrcpy-win64-{SCRCPY_VERSION}.zip"
TEMP_ZIP = os.path.join(SCRIPT_DIR, "scrcpy_temp.zip")

def check_scrcpy_exists():
    if os.path.exists(SCRCPY_EXE):
        print(f"scrcpy 已存在: {SCRCPY_DIR}")
        return True
    return False

def download_scrcpy():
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

if __name__ == "__main__":
    success = ensure_scrcpy()
    sys.exit(0 if success else 1)
