# ADB Toolkit Web Pro

一个基于 Flask 的 Android 设备管理 Web 工具，提供设备管理、文件传输、应用管理、实时日志等功能。

## 功能特性

- **设备与连接** - 设备连接状态监控、重启、投屏 (scrcpy)
- **文件传输** - 本地与设备之间的文件双向传输
- **应用管理** - 批量安装/卸载/清理应用
- **实时日志** - logcat 日志流实时查看
- **Excel 同步** - 批量同步设备信息到 Excel
- **媒体画廊** - 截图、录屏管理与预览
- **历史与审计** - 操作历史记录与统计

## 环境要求

- Python 3.8+
- MySQL 5.7+ / 8.0+
- Windows 操作系统

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/adb-toolkit-web.git
cd adb-toolkit-web
```

### 2. 修改数据库配置

在首次运行前，需要修改数据库连接配置。打开以下文件并修改相关配置：

**`app.py`** (第 576-584 行):
```python
DB_CONFIG = {
    'host': 'localhost',      # MySQL 地址
    'user': 'root',           # MySQL 用户名
    'password': '123456',     # MySQL 密码
    'port': 3306,             # MySQL 端口
    'database': 'adb_toolkit',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}
```

**`launcher.py`** (第 21-28 行):
```python
DB_HOST = 'localhost'      # MySQL 地址
DB_USER = 'root'           # MySQL 用户名
DB_PASSWORD = '123456'     # MySQL 密码
DB_PORT = 3306             # MySQL 端口
DB_NAME = 'adb_toolkit'
```

**`init_db.py`** (第 6-11 行):
```python
DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = '123456'
DB_PORT = 3306
DB_NAME = 'adb_toolkit'
```

### 3. 启动程序

双击运行 `启动程序.bat`，程序会自动：

1. 检测并安装 Python 依赖 (flask, pymysql, pandas, openpyxl)
2. 检测 MySQL 数据库，不存在则自动创建并导入表结构
3. 检测 scrcpy 工具，不存在则自动从 GitHub 下载
4. 启动 Web 服务并打开浏览器

或者手动启动：

```bash
python launcher.py
```

### 4. 访问界面

启动成功后，浏览器会自动打开 http://127.0.0.1:5000

## 项目结构

```
adb-toolkit-web/
├── database/
│   └── adb_toolkit.sql      # 数据库结构文件
├── static/
│   ├── script.js            # 前端脚本
│   └── style.css            # 样式文件
├── templates/
│   └── index.html           # 主页面模板
├── scrcpy-win64-v3.3.3/     # scrcpy 工具目录 (自动下载)
├── app.py                   # Flask 主应用
├── launcher.py              # 启动器 (含自动检测)
├── init_db.py               # 数据库初始化脚本
├── check_db.py              # 数据库检测脚本
├── check_scrcpy.py          # scrcpy 检测脚本
├── adb_core.py              # ADB 核心功能
├── config.py                # 配置文件
├── excel_handler.py         # Excel 处理模块
├── ui_components.py         # UI 组件
└── 启动程序.bat              # Windows 启动脚本
```

## 数据库表结构

项目使用 `adb_toolkit` 数据库，包含 `app_action_logs` 表用于记录操作历史：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| action_type | VARCHAR(50) | 操作类型 |
| total_count | INT | 总数 |
| success_count | INT | 成功数 |
| fail_count | INT | 失败数 |
| target_apps | TEXT | 目标应用列表 |
| failed_apps | TEXT | 失败应用列表 |
| action_time | DATETIME | 操作时间 |
| device_model | VARCHAR(150) | 设备型号 |
| action_status | INT | 操作状态 |
| machine_id | VARCHAR(128) | 机器标识 |

## 常见问题

### Q: 启动时提示数据库连接失败？

确保 MySQL 服务已启动，并检查数据库配置是否正确。

### Q: scrcpy 下载失败？

由于网络原因，GitHub 下载可能失败。请手动下载 scrcpy 并解压到项目目录：
- 下载地址: https://github.com/Genymobile/scrcpy/releases
- 解压后将文件夹重命名为 `scrcpy-win64-v3.3.3`

### Q: 设备无法连接？

1. 确保已开启 USB 调试模式
2. 确保已安装设备驱动
3. 尝试在命令行执行 `adb devices` 检查连接状态

## 依赖库

- Flask - Web 框架
- PyMySQL - MySQL 连接
- Pandas - 数据处理
- OpenPyXL - Excel 处理


