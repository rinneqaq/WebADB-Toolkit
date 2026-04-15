import subprocess
import threading
import os
from config import ADB_PATH

def quote_cmd_arg(arg):
    """安全地转义 adb shell 参数，防止命令注入"""
    if not arg:
        return "''"
    return "'" + arg.replace("'", "'\\''") + "'"

def run_adb(args, callback=None):
    cmd = [ADB_PATH] + args
    try:
        result = subprocess.run(cmd, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        output = ""
        for enc in ['utf-8', 'gbk', 'utf-16']:
            try:
                output = result.stdout.decode(enc) + result.stderr.decode(enc)
                break
            except: continue
        if not output: output = result.stdout.decode('utf-8', errors='replace') + result.stderr.decode('utf-8', errors='replace')
        if callback: callback(output)
        return output
    except Exception as e:
        if callback: callback(str(e))
        return str(e)

def run_adb_shell_batch(cmds, callback=None):
    """批量执行 shell 命令，减少进程启动开销"""
    full_cmd = " ; ".join(cmds)
    return run_adb(['shell', full_cmd], callback)

def run_adb_async(args, callback):
    threading.Thread(target=run_adb, args=(args, callback), daemon=True).start()
