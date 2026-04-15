# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify, Response, send_file
import os
import threading
import time
import queue
import json
import posixpath
from datetime import datetime
import hashlib
import subprocess
import sys
import socket

# 导入现有逻辑
from config import Config, ADB_PATH, SCRIPT_DIR, SCRCPY_PATH, SCRCPY_DIR
from adb_core import run_adb, run_adb_shell_batch, quote_cmd_arg
from excel_handler import ExcelHandler

app = Flask(__name__)

def get_machine_hash():
    """更健壮地收集硬件特征码并生成哈希，解决新版 Windows 无法使用 WMIC 的问题"""
    try:
        import uuid
        def run_cmd(cmd):
            try:
                # 使用 CREATE_NO_WINDOW 避免弹出黑框
                out = subprocess.check_output(cmd, creationflags=0x08000000, shell=True).decode('utf-8', errors='ignore')
                return out.strip()
            except: return ""

        # 1. 尝试使用 PowerShell 获取 ID (Windows 10/11 推荐)
        content = ""
        try:
            ps_cmd = 'powershell -Command "Get-CimInstance Win32_Processor | Select-Object -ExpandProperty ProcessorId; Get-CimInstance Win32_DiskDrive | Select-Object -ExpandProperty SerialNumber; Get-CimInstance Win32_ComputerSystemProduct | Select-Object -ExpandProperty UUID"'
            content = run_cmd(ps_cmd)
        except: pass

        # 2. 如果 PowerShell 失败，尝试原始 WMIC (兼容旧系统)
        if not content or len(content.splitlines()) < 2:
            def get_wmic(item):
                res = run_cmd(f"wmic {item}").splitlines()
                return res[-1].strip() if len(res) > 1 else ""
            cpu = get_wmic("cpu get processorid")
            disk = get_wmic("diskdrive get serialnumber")
            board = get_wmic("csproduct get uuid")
            content = f"{cpu}{disk}{board}"

        # 3. 强力加盐：引入物理网卡 MAC 地址
        mac_id = str(uuid.getnode())
        
        # 4. 混合数据并哈希
        raw = f"{content}|{mac_id}"
        
        # 极致兜底：如果还是抓不到有效信息，混合当前 Windows 用户名
        if len(content.strip()) < 5:
            import os
            raw += f"|{os.getlogin()}"
            
        return hashlib.sha256(raw.encode('utf-8')).hexdigest()
    except Exception as e:
        print(f"Machine Hash Error: {e}")
        # 即使报错也保证基本运行
        return hashlib.md5(socket.gethostname().encode()).hexdigest()

MACHINE_ID = get_machine_hash()
print(f"[*] Machine ID: {MACHINE_ID}")

@app.route('/api/dialog/file', methods=['GET'])
def dialog_file():
    from tkinter import Tk, filedialog
    try:
        root = Tk()
        root.attributes("-topmost", True)
        root.withdraw()
        path = filedialog.askopenfilename()
        root.destroy()
        return jsonify({"path": path or ''})
    except: return jsonify({"path": ''})

@app.route('/api/dialog/files', methods=['GET'])
def dialog_files():
    from tkinter import Tk, filedialog
    try:
        root = Tk()
        root.attributes("-topmost", True)
        root.withdraw()
        paths = filedialog.askopenfilenames(filetypes=[("APK", "*.apk")])
        root.destroy()
        return jsonify({"paths": list(paths) if paths else []})
    except: return jsonify({"paths": []})

@app.route('/api/dialog/folder', methods=['GET'])
def dialog_folder():
    from tkinter import Tk, filedialog
    try:
        root = Tk()
        root.attributes("-topmost", True)
        root.withdraw()
        path = filedialog.askdirectory()
        root.destroy()
        return jsonify({"path": path or ''})
    except: return jsonify({"path": ''})

# ================= 核心 API =================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/devices', methods=['GET'])
def get_devices():
    output = run_adb(['devices'])
    devs = []
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith('*') or line.startswith('List'): continue
        parts = line.split('\t')
        if len(parts) >= 2 and parts[1] == 'device':
            devs.append(parts[0])
    return jsonify({"devices": devs})

@app.route('/api/device/action', methods=['POST'])
def device_action():
    action = request.json.get('action')
    arg = request.json.get('arg', '')
    if action == 'reboot':
        cmd = ['reboot'] if not arg else ['reboot', arg]
        return jsonify({"output": run_adb(cmd)})
    elif action == 'text':
        return jsonify({"output": run_adb(['shell', 'input', 'text', quote_cmd_arg(arg)])})
    return jsonify({"error": "Unknown action"}), 400

@app.route('/api/shell', methods=['POST'])
def execute_shell():
    data = request.json
    cmd = data.get('cmd', '')
    if not cmd: return jsonify({"error": "No command"}), 400
    output = run_adb(['shell'] + cmd.split())
    return jsonify({"output": output})

@app.route('/api/raw_cmd', methods=['POST'])
def raw_cmd():
    import shlex
    cmd_str = request.json.get('cmd', '')
    if not cmd_str: return jsonify({"error": "Empty command"}), 400
    try:
        args = shlex.split(cmd_str)
        if args and args[0] == 'adb': args = args[1:]
        output = run_adb(args)
        return jsonify({"output": output})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/files/remote', methods=['GET'])
def list_remote_files():
    path = request.args.get('path', '/sdcard/')
    output = run_adb(['shell', 'ls', '-la', quote_cmd_arg(path)])
    
    files = []
    if "Permission denied" in output:
        return jsonify({"error": "Permission denied", "files": []})

    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith('total'): continue
        parts = line.split()
        if len(parts) >= 6:
            perms = parts[0]
            # 简单解析逻辑
            name = parts[-1]
            if name in ('.', '..'): continue
            is_dir = perms.startswith('d') or perms.startswith('l')
            size = parts[4] if not is_dir else ""
            files.append({
                "name": name,
                "is_dir": is_dir,
                "size": size,
                "perms": perms
            })
    return jsonify({"path": path, "files": sorted(files, key=lambda x: (not x['is_dir'], x['name']))})

@app.route('/api/files/local', methods=['GET'])
def list_local_files():
    path = request.args.get('path', SCRIPT_DIR)
    path = os.path.abspath(path)
    if not os.path.isdir(path): return jsonify({"error": "Not a directory"}), 400
    
    files = []
    for n in os.listdir(path):
        full_p = os.path.join(path, n)
        is_dir = os.path.isdir(full_p)
        size = os.path.getsize(full_p) if not is_dir else 0
        files.append({
            "name": n,
            "is_dir": is_dir,
            "size": size
        })
    return jsonify({"path": path, "files": sorted(files, key=lambda x: (not x['is_dir'], x['name']))})

@app.route('/api/files/action', methods=['POST'])
def file_action():
    data = request.json
    action, items, side = data.get('action'), data.get('items', []), data.get('side')
    local_path, remote_path = data.get('local_path', SCRIPT_DIR), data.get('remote_path', '/sdcard/')
    
    if action == 'delete':
        if side == 'remote':
            cmds = [f"rm -rf {quote_cmd_arg(posixpath.join(remote_path, item))}" for item in items]
            run_adb_shell_batch(cmds)
        else:
            import posixpath as psp, shutil
            for item in items:
                target = os.path.join(local_path, item)
                try: 
                    shutil.rmtree(target) if os.path.isdir(target) else os.remove(target)
                except: pass
        return jsonify({"success": True})
    
    elif action == 'push':
        for item in items: run_adb(['push', os.path.join(local_path, item), remote_path])
        return jsonify({"success": True})
        
    elif action == 'pull':
        for item in items: run_adb(['pull', posixpath.join(remote_path, item), local_path])
        return jsonify({"success": True})

    return jsonify({"error": "Unknown action"}), 400

@app.route('/api/apps/list', methods=['GET'])
def list_apps():
    output = run_adb(['shell', 'pm', 'list', 'packages', '-3'])
    pkgs = sorted([l.replace('package:', '').strip() for l in output.splitlines() if l.startswith('package:')])
    return jsonify({"packages": pkgs})

@app.route('/api/apps/action', methods=['POST'])
def app_action():
    action, pkg = request.json.get('action'), request.json.get('pkg')
    if action == 'uninstall': return jsonify({"output": run_adb(['uninstall', pkg])})
    elif action == 'clear': return jsonify({"output": run_adb(['shell', 'pm', 'clear', pkg])})
    elif action == 'launch': return jsonify({"output": run_adb(['shell', 'monkey', '-p', pkg, '1'])})
    elif action == 'install': return jsonify({"output": run_adb(['install', '-r', request.json.get('path')])})
    return jsonify({"error": "Unknown action"}), 400

@app.route('/api/apps/batch_install', methods=['POST'])
def batch_install():
    # Supports passing a list of APK paths
    apks = request.json.get('apks', [])
    if not apks: return jsonify({"error": "No APKs specified"}), 400
    
    results = []
    for apk in apks:
        out = run_adb(['install', '-r', apk])
        results.append(f"Installing {os.path.basename(apk)}:\n{out}")
    return jsonify({"output": "\n".join(results)})

@app.route('/api/scrcpy', methods=['POST'])
def start_scrcpy():
    import subprocess
    cmd = [SCRCPY_PATH]
    if request.json.get('no_audio'): cmd.append('--no-audio')
    threading.Thread(target=lambda: subprocess.Popen(cmd, cwd=SCRCPY_DIR), daemon=True).start()
    return jsonify({"success": True})

@app.route('/api/excel/sync', methods=['POST'])
def excel_sync():
    data = request.json
    target_file = data.get('path')
    if not target_file or not os.path.exists(target_file):
        return jsonify({"error": "Invalid file path"}), 400
    
    logs = []
    def log_capture(msg): logs.append(msg)
    
    handler = ExcelHandler(log_capture)
    # 同步执行以便直接返回结果（也可以改为异步）
    handler.sync(target_file, lambda count: None)
    
    return jsonify({"success": True, "logs": logs})

@app.route('/api/screenshot', methods=['POST'])
def take_screenshot():
    data = request.json or {}
    save_dir = data.get('save_dir')
    fname = f"shot_{int(time.time())}.png"
    target_p = os.path.join(save_dir, fname) if save_dir else os.path.join(SCRIPT_DIR, fname)
    run_adb(['shell', 'screencap', '-p', f"/sdcard/{fname}"])
    run_adb(['pull', f"/sdcard/{fname}", target_p])
    run_adb(['shell', 'rm', f"/sdcard/{fname}"])
    return jsonify({"success": True, "filename": target_p})

ACTIVE_RECORDINGS = {}

@app.route('/api/screenrecord/start', methods=['POST'])
def start_screenrecord():
    import subprocess
    uid = str(int(time.time()))
    fname = f"rec_{uid}.mp4"
    proc = subprocess.Popen([ADB_PATH, 'shell', 'screenrecord', f"/sdcard/{fname}"], creationflags=subprocess.CREATE_NO_WINDOW)
    ACTIVE_RECORDINGS['current'] = {'proc': proc, 'fname': fname}
    return jsonify({"success": True})

@app.route('/api/screenrecord/stop', methods=['POST'])
def stop_screenrecord():
    data = request.json or {}
    save_dir = data.get('save_dir')
    rec = ACTIVE_RECORDINGS.get('current')
    if not rec:
        return jsonify({"error": "No active recording"}), 400
    
    import subprocess
    proc = rec['proc']
    fname = rec['fname']
    # Android screenrecord expects SIGINT, but terminate() on windows works mostly? Wait, kill might corrupt it...
    # adb shell pkill -2 screenrecord is safer for Android device side termination.
    run_adb(['shell', 'pkill', '-2', 'screenrecord'])
    try:
        proc.wait(timeout=3)
    except:
        proc.terminate()
    
    time.sleep(1.5) # Wait for MP4 header finalizing
    target_p = os.path.join(save_dir, fname) if save_dir else os.path.join(SCRIPT_DIR, fname)
    run_adb(['pull', f"/sdcard/{fname}", target_p])
    run_adb(['shell', 'rm', f"/sdcard/{fname}"])
    
    ACTIVE_RECORDINGS['current'] = None
    return jsonify({"success": True, "filename": target_p})

# ================= 原生画廊系统 (Native Media Gallery) =================

from flask import send_file
import urllib.parse
import sys

@app.route('/api/gallery/list', methods=['POST'])
def gallery_list():
    path = request.json.get('path')
    if not path or not os.path.isdir(path):
        return jsonify({"error": "Invalid directory", "files": []})
        
    items = []
    allowed_exts = {'.png': 'image', '.jpg': 'image', '.jpeg': 'image', '.mp4': 'video'}
    try:
        for f in os.listdir(path):
            abs_p = os.path.join(path, f)
            if os.path.isfile(abs_p):
                ext = os.path.splitext(f)[1].lower()
                if ext in allowed_exts:
                    items.append({
                        "name": f,
                        "type": allowed_exts[ext],
                        "path": abs_p.replace('\\\\', '/'),
                        "size": f"{os.path.getsize(abs_p) / (1024*1024):.2f} MB",
                        "mtime": os.path.getmtime(abs_p)
                    })
        items.sort(key=lambda x: x['mtime'], reverse=True)
    except Exception as e:
        return jsonify({"error": str(e), "files": []})
    return jsonify({"success": True, "files": items})

@app.route('/api/gallery/serve')
def gallery_serve():
    path = request.args.get('path')
    if not path or not os.path.exists(path):
        return "File not found", 404
    return send_file(path)

@app.route('/api/gallery/delete', methods=['POST'])
def gallery_delete():
    paths = request.json.get('paths', [])
    deleted = 0
    for p in paths:
        try:
            if os.path.exists(p):
                os.remove(p)
                deleted += 1
        except: pass
    return jsonify({"success": True, "deleted": deleted})

@app.route('/api/gallery/copy', methods=['POST'])
def gallery_copy():
    paths = request.json.get('paths', [])
    if not paths: return jsonify({"error": "No paths provided"})
    
    # 依靠 PowerShell 的 Windows Clipboard 机制进行物理文件句柄复制
    # 将数组转化成 PowerShell 认识的字符串 "'path1','path2'"
    joined_paths = ",".join([f"'{p}'" for p in paths])
    import subprocess
    cmd = ['powershell', '-command', f"Set-Clipboard -Path {joined_paths}"]
    try:
        subprocess.run(cmd, creationflags=subprocess.CREATE_NO_WINDOW)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)})

# ================= Logcat 流 (SSE) =================

@app.route('/api/logcat/stream')
def logcat_stream():
    def generate():
        import subprocess
        process = subprocess.Popen([ADB_PATH, 'logcat', '-v', 'time'], 
                                   stdout=subprocess.PIPE, text=True, errors='replace', 
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            while True:
                line = process.stdout.readline()
                if not line: break
                yield f"data: {json.dumps({'line': line})}\n\n"
        finally:
            process.terminate()
            
    return Response(generate(), mimetype='text/event-stream')

# ================= 异步任务管理队列 (Task Queue) =================
import uuid
import threading
from concurrent.futures import ThreadPoolExecutor

# 全局任务字典结构:
# task_id -> { 'type': str, 'total': int, 'success': int, 'fail': int, 'failed_items': list, 'target': list, 'status': 'running' | 'completed' | 'cancelled', 'current_item': str }
ACTIVE_TASKS = {}
task_executor = ThreadPoolExecutor(max_workers=5)

def _run_batch_task(task_id, action, pkgs_or_paths):
    task = ACTIVE_TASKS[task_id]
    for i, item in enumerate(pkgs_or_paths):
        if task['status'] == 'cancelled':
            remaining = pkgs_or_paths[i:]
            task['fail'] += len(remaining)
            task['failed_items'].extend([f"{r} [人为终止跳过]" for r in remaining])
            break
            
        task['current_item'] = item
        # Execute the ADB command based on action type
        cmd = []
        if action == 'uninstall':
            cmd = ['uninstall', item]
        elif action == 'clear':
            cmd = ['shell', 'pm', 'clear', item]
        elif action == 'install':
            cmd = ['install', '-r', item]
            
        out = run_adb(cmd)
        if 'Error' in out or 'Failure' in out or ('Success' not in out and action == 'install'):
            task['fail'] += 1
            task['failed_items'].append(item)
        else:
            task['success'] += 1
            
    # Mark done if not cancelled earlier
    if task['status'] != 'cancelled':
        task['status'] = 'completed'
        
    # Log to history table directly from backend!
    if not task.get('skip_log'):
        try:
            elapsed = int(time.time() - task.get('start_time', time.time()))
            m, s = divmod(elapsed, 60)
            time_str = f" (用时 {m}分{s}秒)" if m > 0 else f" (用时 {s}秒)"
    
            conn = get_db_connection()
            if conn:
                with conn.cursor() as cursor:
                    action_name = {
                        'install': '后台批量安装',
                        'uninstall': '后台批量卸载',
                        'clear': '后台批量清理'
                    }.get(action, '未知任务')
                    
                    if task['status'] == 'cancelled':
                        action_name += ' (中途终止)'
                    action_name += time_str
                    
                    device_model = run_adb(['shell', 'getprop', 'ro.product.model']).strip()
                    if not device_model or 'Error' in device_model or 'no devices' in device_model.lower():
                        device_model = '未知设备'

                    status_map = {'install': 1, 'uninstall': 2, 'clear': 3}
                    act_status = status_map.get(action, 0)
        
                    sql = """
                        INSERT INTO app_action_logs 
                        (action_type, total_count, success_count, fail_count, target_apps, failed_apps, device_model, action_status, machine_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    cursor.execute(sql, (
                        action_name, task['total'], task['success'], task['fail'],
                        json.dumps(task['target'], ensure_ascii=False),
                        json.dumps(task['failed_items'], ensure_ascii=False),
                        device_model,
                        act_status,
                        MACHINE_ID
                    ))
                conn.commit()
                conn.close()
        except Exception as e:
            print("Failed to save task to Database:", e)

# ================= OS 原生文件选择器 (Tkinter Dialog) =================
import tkinter as tk
from tkinter import filedialog

@app.route('/api/dialog/<mode>', methods=['GET'])
def api_dialog(mode):
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    res = None
    if mode == 'dir':
        res = filedialog.askdirectory()
    elif mode == 'file':
        res = filedialog.askopenfilename()
    elif mode == 'files':
        res = filedialog.askopenfilenames()
    root.destroy()
    
    if mode == 'files':
        return jsonify({"paths": res if res else []})
    else:
        return jsonify({"path": res if res else ""})

@app.route('/api/tasks/start', methods=['POST'])
def start_task():
    data = request.json
    action = data.get('action') # 'install', 'uninstall', 'clear'
    items = data.get('items', [])
    if not items or not action:
        return jsonify({"error": "Missing parameters"}), 400
        
    task_id = str(uuid.uuid4())
    ACTIVE_TASKS[task_id] = {
        'id': task_id,
        'type': action,
        'total': len(items),
        'success': 0,
        'fail': 0,
        'failed_items': [],
        'target': items,
        'status': 'running',
        'current_item': '',
        'start_time': time.time(),
        'skip_log': data.get('skip_log', False)
    }
    task_executor.submit(_run_batch_task, task_id, action, items)
    return jsonify({"success": True, "task_id": task_id})

@app.route('/api/tasks/status', methods=['GET'])
def get_task_status():
    st = []
    for tid, t in ACTIVE_TASKS.items():
        if t['status'] == 'running':
            st.append(t)
    return jsonify({"active_tasks": st})

@app.route('/api/tasks/cancel', methods=['POST'])
def cancel_task():
    task_id = request.json.get('task_id')
    if task_id in ACTIVE_TASKS:
        ACTIVE_TASKS[task_id]['status'] = 'cancelled'
        return jsonify({"success": True})
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/report', methods=['GET'])
def get_task_report():
    task_id = request.args.get('task_id')
    if task_id in ACTIVE_TASKS:
        t = ACTIVE_TASKS[task_id]
        if t['status'] != 'running': del ACTIVE_TASKS[task_id]
        return jsonify(t)
    return jsonify({"error": "Not found"}), 404

# ================= 云端历史记录 (TDSQL) =================
import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'port': 3306,
    'database': 'adb_toolkit',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        print(f"DB Error: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if conn:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE 'app_action_logs'")
            table_exists = cursor.fetchone() is not None
            
            if not table_exists:
                print("表 app_action_logs 不存在，正在创建...")
                create_table_sql = """
                    CREATE TABLE app_action_logs (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        action_type VARCHAR(50),
                        total_count INT,
                        success_count INT,
                        fail_count INT,
                        target_apps TEXT,
                        failed_apps TEXT,
                        action_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                        device_model VARCHAR(150) DEFAULT '未知设备',
                        action_status INT DEFAULT 0,
                        machine_id VARCHAR(128) DEFAULT ''
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
                cursor.execute(create_table_sql)
                conn.commit()
                print("表 app_action_logs 创建成功")
            else:
                try:
                    cursor.execute("SELECT action_status FROM app_action_logs LIMIT 1")
                except:
                    conn.ping(reconnect=True)
                    cursor.execute("ALTER TABLE app_action_logs ADD COLUMN action_status INT DEFAULT 0")
                    conn.commit()
                try:
                    cursor.execute("SELECT machine_id FROM app_action_logs LIMIT 1")
                except:
                    conn.ping(reconnect=True)
                    cursor.execute("ALTER TABLE app_action_logs ADD COLUMN machine_id VARCHAR(128) DEFAULT ''")
                    conn.commit()
        conn.close()

init_db()

@app.route('/api/logs/history', methods=['GET', 'POST'])
def history_logs():
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Cannot connect to cloud database"}), 500
        
    try:
        with conn.cursor() as cursor:
            if request.method == 'POST':
                data = request.json
                
                device_model = run_adb(['shell', 'getprop', 'ro.product.model']).strip()
                if not device_model or 'Error' in device_model or 'no devices' in device_model.lower():
                    device_model = '未知设备'
                    
                sql = """
                    INSERT INTO app_action_logs 
                    (action_type, total_count, success_count, fail_count, target_apps, failed_apps, device_model, action_status, machine_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    data.get('action_type', 'Unknown'),
                    data.get('total_count', 0),
                    data.get('success_count', 0),
                    data.get('fail_count', 0),
                    json.dumps(data.get('target_apps', []), ensure_ascii=False),
                    json.dumps(data.get('failed_apps', []), ensure_ascii=False),
                    device_model,
                    data.get('action_status', 0),
                    MACHINE_ID
                ))
                conn.commit()
                return jsonify({"success": True})
            else: # GET
                page = int(request.args.get('page', 1))
                limit = int(request.args.get('limit', 10))
                filter_type = request.args.get('type', 'all')
                offset = (page - 1) * limit
                
                where_clauses = ["machine_id = %s"]
                params = [MACHINE_ID]

                if filter_type == 'install':
                    where_clauses.append("action_status = %s")
                    params.append(1)
                elif filter_type == 'uninstall':
                    where_clauses.append("action_status = %s")
                    params.append(2)
                elif filter_type == 'clear':
                    where_clauses.append("action_status = %s")
                    params.append(3)
                
                where_clause = "WHERE " + " AND ".join(where_clauses)
                    
                count_sql = f"SELECT COUNT(*) as total FROM app_action_logs {where_clause}"
                cursor.execute(count_sql, tuple(params))
                total_count = cursor.fetchone().get('total', 0)
                
                query_sql = f"SELECT * FROM app_action_logs {where_clause} ORDER BY action_time DESC LIMIT %s OFFSET %s"
                params.extend([limit, offset])
                
                cursor.execute(query_sql, tuple(params))
                records = cursor.fetchall()
                for r in records:
                    r['action_time'] = r['action_time'].strftime('%Y-%m-%d %H:%M:%S') if r['action_time'] else None
                    if isinstance(r['target_apps'], str): 
                        try: r['target_apps'] = json.loads(r['target_apps'])
                        except: pass
                    if isinstance(r['failed_apps'], str): 
                        try: r['failed_apps'] = json.loads(r['failed_apps'])
                        except: pass
                return jsonify({"logs": records, "total": total_count, "page": page, "limit": limit})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    # 自动安装 flask 如果不存在
    try:
        import flask
    except ImportError:
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "flask"])
        
    print(f"🚀 ADB Toolkit Web Server 启动在: http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
