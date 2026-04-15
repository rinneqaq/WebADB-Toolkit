# -*- coding: utf-8 -*-
import os
import sys
import threading
import subprocess
import shlex
import queue
from datetime import datetime
import time
import stat
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
import posixpath
import shutil
import concurrent.futures

# 导入自定义模块
from config import Config, BG_COLOR, CARD_COLOR, TEXT_MAIN, TEXT_SUB, PRIMARY_COLOR, HOVER_COLOR, DANGER_COLOR, \
                   SCRIPT_DIR, ADB_PATH, SCRCPY_PATH, SCRCPY_DIR
from adb_core import run_adb, run_adb_async, run_adb_shell_batch, quote_cmd_arg
from excel_handler import ExcelHandler
from ui_components import ProgressWindow

# ================= 自动依赖检测与安装 =================
def ensure_dependencies():
    missing = []
    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")
    
    try:
        from PIL import Image, ImageTk
    except ImportError:
        missing.append("Pillow")
        
    try:
        import pandas as pd
    except ImportError:
        missing.append("pandas")
        
    try:
        import openpyxl
    except ImportError:
        missing.append("openpyxl")

    if missing:
        root = tk.Tk()
        root.withdraw()
        deps = ", ".join(missing)
        msg = messagebox.askyesno(
            "缺少必要的依赖库", 
            f"为了呈现现代化界面和处理 Excel 文件，需要安装以下库：\n{deps}\n\n是否允许程序自动为您执行 pip install 进行安装？"
        )
        if msg:
            try:
                for pkg in missing:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"])
                messagebox.showinfo("安装成功", "依赖库安装完成，点击确定启动程序！")
            except Exception as e:
                messagebox.showerror("安装失败", f"自动安装失败，请手动在终端运行：\npip install {deps}\n\n错误信息: {e}")
                sys.exit()
        else:
            sys.exit()

ensure_dependencies()
import customtkinter as ctk
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# 现代化主题配置
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class ADBToolkitPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Toolkit Pro - Modular Edition")
        self.geometry("1280x850")
        self.minsize(1050, 700)
        self.configure(fg_color=BG_COLOR)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.frames = {}
        self.current_frame = None
        
        self.primary_buttons = []
        self.primary_labels = []
        
        self.create_sidebar()
        self.create_main_container()
        
        self.init_device_frame()
        self.init_screen_frame()
        self.init_app_frame()
        self.init_file_frame()
        self.init_log_frame()
        self.init_scrcpy_frame()
        self.init_shortcuts_frame()
        self.init_excel_frame()
        
        self.select_frame("device")
        self.check_adb()

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=CARD_COLOR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(9, weight=1)
        
        title_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        title_frame.pack(fill="x", pady=(30, 20), padx=20)
        ctk.CTkLabel(title_frame, text="⚙️", font=("Segoe UI Emoji", 28)).pack(side="left")
        ctk.CTkLabel(title_frame, text="Toolkit Pro", font=("Microsoft YaHei UI", 18, "bold"), text_color=TEXT_MAIN).pack(side="left", padx=(10, 0))

        self.nav_btns = {}
        nav_items = [
            ("device", "📱  设备与连接"),
            ("screen", "🖥️  屏幕与交互"),
            ("app",    "📦  应用管理"),
            ("file",   "📁  文件传输"),
            ("log",    "📋  日志分析"),
            ("scrcpy", "🚀  高清投屏"),
            ("shortcuts", "⚡  快捷操作"),
            ("excel",  "📊  Excel 同步")
        ]
        
        for name, text in nav_items:
            btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", text_color=TEXT_SUB,
                                hover_color="#F1F5F9", anchor="w", font=("Microsoft YaHei UI", 14),
                                height=45, corner_radius=8, command=lambda n=name: self.select_frame(n))
            btn.pack(fill="x", padx=15, pady=4)
            self.nav_btns[name] = btn

        self.status_frame = ctk.CTkFrame(self.sidebar, fg_color="#F8FAFC", corner_radius=10)
        self.status_frame.pack(fill="x", padx=15, pady=20, side="bottom")
        self.device_status_lbl = ctk.CTkLabel(self.status_frame, text="● 未连接", font=("Microsoft YaHei UI", 12, "bold"), text_color=DANGER_COLOR)
        self.device_status_lbl.pack(pady=10)

        self.theme_btn = ctk.CTkButton(self.sidebar, text="🎨 主题配色", 
                                       fg_color="transparent", text_color=TEXT_SUB, hover_color="#F1F5F9", 
                                       font=("Microsoft YaHei UI", 14), height=45, corner_radius=8,
                                       command=self.show_theme_picker)
        self.theme_btn.pack(side="bottom", fill="x", padx=15, pady=(0, 0))

    def create_main_container(self):
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color=BG_COLOR)
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)
        
        self.header = ctk.CTkFrame(self.main_container, height=70, corner_radius=0, fg_color=CARD_COLOR)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.pack_propagate(False)
        self.page_title = ctk.CTkLabel(self.header, text="标题", font=("Microsoft YaHei UI", 20, "bold"), text_color=TEXT_MAIN)
        self.page_title.pack(side="left", padx=30, pady=20)

    def select_frame(self, name):
        try:
            r, g, b = int(PRIMARY_COLOR[1:3], 16), int(PRIMARY_COLOR[3:5], 16), int(PRIMARY_COLOR[5:7], 16)
            light_bg = f"#{int(r*0.15 + 255*0.85):02x}{int(g*0.15 + 255*0.85):02x}{int(b*0.15 + 255*0.85):02x}"
        except:
            light_bg = "#E0E7FF"
            
        for btn_name, btn in self.nav_btns.items():
            if btn_name == name:
                btn.configure(fg_color=light_bg, text_color=PRIMARY_COLOR, font=("Microsoft YaHei UI", 14, "bold"))
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SUB, font=("Microsoft YaHei UI", 14))
                
        if self.current_frame is not None:
            self.current_frame.grid_remove()
            
        self.current_frame = self.frames[name]
        self.current_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        
        titles = {
            "device": "设备与连接管理", "screen": "屏幕捕捉与交互控制", "app": "应用安装、启动与卸载", 
            "file": "可视化双向文件传输", "log": "Logcat 实时分析", "scrcpy": "Scrcpy 高清投屏设置",
            "shortcuts": "常用 ADB 快捷指令合集", "excel": "Excel 数据智能同步与填充"
        }
        self.page_title.configure(text=titles.get(name, ""))
        
        if name == "file":
            if hasattr(self, 'current_remote_path'):
                self.after(100, lambda: self.load_remote_files(self.current_remote_path))
            if hasattr(self, 'current_local_path'):
                self.after(100, lambda: self.load_local_files(self.current_local_path))

    def create_card(self, parent, title):
        card = ctk.CTkFrame(parent, fg_color=CARD_COLOR, corner_radius=12)
        card.pack(fill="x", pady=(0, 20))
        
        if title:
            header = ctk.CTkFrame(card, fg_color="transparent", height=45)
            header.pack(fill="x")
            header.pack_propagate(False)
            ctk.CTkLabel(header, text=title, font=("Microsoft YaHei UI", 15, "bold"), text_color=TEXT_MAIN).pack(side="left", padx=20)
            ctk.CTkFrame(card, height=1, fg_color="#F1F5F9").pack(fill="x", padx=15)
            
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        return content

    def update_status(self, text, is_success=True):
        color = "#10B981" if is_success else TEXT_SUB
        msg = ctk.CTkLabel(self.header, text=text, text_color=color, font=("Microsoft YaHei UI", 12))
        msg.pack(side="right", padx=30)
        self.after(3000, msg.destroy)

    # ================= Excel 模块页面 =================
    def init_excel_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["excel"] = frame
        
        file_card = self.create_card(frame, "配置目标文件")
        desc = ctk.CTkLabel(file_card, text="本模块会自动扫描目标文件所在目录下的所有 .xlsx 参考文件（按时间最新优先）。\n合并规则：将同 App 下匹配的所有域名填充进目标文件。", text_color=TEXT_SUB, justify="left")
        desc.pack(anchor="w", pady=(0, 15))
        
        row1 = ctk.CTkFrame(file_card, fg_color="transparent")
        row1.pack(fill="x")
        self.excel_path_var = tk.StringVar()
        entry = ctk.CTkEntry(row1, textvariable=self.excel_path_var, placeholder_text="请选择需要填充的目标 Excel 文件...")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(row1, text="📁 浏览", command=self.browse_excel_target, width=80, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0").pack(side="left", padx=(0, 10))
        
        self.btn_run_excel = ctk.CTkButton(row1, text="▶ 开始智能同步", command=self.start_excel_sync, font=("Microsoft YaHei UI", 13, "bold"), fg_color=PRIMARY_COLOR, hover_color=HOVER_COLOR)
        self.btn_run_excel.pack(side="left")
        self.primary_buttons.append(self.btn_run_excel)

        log_card = self.create_card(frame, "执行日志与分析")
        self.excel_log = ctk.CTkTextbox(log_card, fg_color="#F8FAFC", text_color=TEXT_MAIN, font=("Consolas", 12), border_width=1, border_color="#E2E8F0")
        self.excel_log.pack(fill="both", expand=True)

    def browse_excel_target(self):
        if path := filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")]):
            self.excel_path_var.set(path)

    def log_excel(self, msg):
        self.after(0, lambda: [self.excel_log.insert("end", msg + "\n"), self.excel_log.see("end")])

    def start_excel_sync(self):
        target_file = self.excel_path_var.get().strip()
        if not target_file or not os.path.exists(target_file):
            return messagebox.showerror("错误", "请选择有效的目标 Excel 文件！")
            
        self.btn_run_excel.configure(state="disabled", text="处理中...")
        self.excel_log.delete("1.0", "end")
        
        def run():
            handler = ExcelHandler(self.log_excel)
            handler.sync(target_file, lambda count: self.after(0, lambda: self.on_excel_sync_done(count)))
            
        threading.Thread(target=run, daemon=True).start()

    def on_excel_sync_done(self, count):
        self.btn_run_excel.configure(state="normal", text="▶ 开始智能同步")
        if count >= 0:
            messagebox.showinfo("完成", f"Excel 数据同步与填充完成！\n总条数: {count}")

    # ================= 原有模块页面构建 =================
    def init_device_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["device"] = frame
        
        top_row = ctk.CTkFrame(frame, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 20))
        
        btn_refresh = ctk.CTkButton(top_row, text="🔄 刷新设备列表", command=self.refresh_devices, fg_color=PRIMARY_COLOR, hover_color=HOVER_COLOR, corner_radius=8, font=("Microsoft YaHei UI", 13, "bold"))
        btn_refresh.pack(side="left", padx=(0, 10))
        self.primary_buttons.append(btn_refresh)
        
        ctk.CTkButton(top_row, text="重启系统", command=lambda: self.reboot_cmd("reboot"), fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0").pack(side="left", padx=5)
        ctk.CTkButton(top_row, text="重启至 Recovery", command=lambda: self.reboot_cmd("recovery"), fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0").pack(side="left", padx=5)
        ctk.CTkButton(top_row, text="重启至 Fastboot", command=lambda: self.reboot_cmd("bootloader"), fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0").pack(side="left", padx=5)
        
        list_card = self.create_card(frame, "已连接设备")
        self.device_listbox = tk.Listbox(list_card, height=4, bg=CARD_COLOR, fg=TEXT_MAIN, selectbackground="#DBEAFE", selectforeground=PRIMARY_COLOR, font=("Consolas", 12), borderwidth=0, highlightthickness=0)
        self.device_listbox.pack(fill="x", pady=5)
        
        log_card = self.create_card(frame, "执行日志")
        self.device_output = ctk.CTkTextbox(log_card, fg_color="#F8FAFC", text_color=TEXT_SUB, font=("Consolas", 11), border_width=1, border_color="#E2E8F0", height=200)
        self.device_output.pack(fill="both", expand=True)

    def init_screen_frame(self):
        frame = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        self.frames["screen"] = frame
        
        save_card = self.create_card(frame, "保存路径配置")
        row1 = ctk.CTkFrame(save_card, fg_color="transparent")
        row1.pack(fill="x")
        self.save_path = ctk.CTkEntry(row1, placeholder_text="截图和录屏的保存目录...", border_color="#D1D5DB")
        self.save_path.insert(0, SCRIPT_DIR)
        self.save_path.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(row1, text="📁 浏览", width=80, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.browse_save_path).pack(side="left", padx=5)
        ctk.CTkButton(row1, text="📂 打开", width=80, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.open_save_dir).pack(side="left")
        
        action_row = ctk.CTkFrame(frame, fg_color="transparent")
        action_row.pack(fill="x")
        left_wrapper = ctk.CTkFrame(action_row, fg_color="transparent")
        left_wrapper.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right_wrapper = ctk.CTkFrame(action_row, fg_color="transparent")
        right_wrapper.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        shot_card = self.create_card(left_wrapper, "设备截屏")
        ctk.CTkButton(shot_card, text="📸 截取当前屏幕", height=40, font=("Microsoft YaHei UI", 14, "bold"), command=self.take_screenshot).pack(fill="x", pady=(10, 20))
        self.screenshot_lbl = ctk.CTkLabel(shot_card, text="准备就绪", text_color=TEXT_SUB)
        self.screenshot_lbl.pack()
        
        rec_card = self.create_card(right_wrapper, "屏幕录制")
        rec_row = ctk.CTkFrame(rec_card, fg_color="transparent")
        rec_row.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(rec_row, text="时长(秒):").pack(side="left", padx=(0, 10))
        self.record_time = ctk.CTkEntry(rec_row, width=80)
        self.record_time.insert(0, "30")
        self.record_time.pack(side="left")
        ctk.CTkButton(rec_card, text="🎬 开始录制", height=40, font=("Microsoft YaHei UI", 14, "bold"), fg_color="#059669", hover_color="#047857", command=self.start_recording).pack(fill="x")
        
        txt_card = self.create_card(frame, "远程输入")
        row2 = ctk.CTkFrame(txt_card, fg_color="transparent")
        row2.pack(fill="x")
        self.text_input = ctk.CTkEntry(row2, placeholder_text="输入要发送到手机的文本...")
        self.text_input.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(row2, text="📤 发送", width=100, command=self.send_text).pack(side="left")

    def init_app_frame(self):
        frame = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        self.frames["app"] = frame
        
        inst_card = self.create_card(frame, "安装 APK")
        row1 = ctk.CTkFrame(inst_card, fg_color="transparent")
        row1.pack(fill="x")
        self.apk_path = ctk.CTkEntry(row1, placeholder_text="请选择 APK 文件路径...")
        self.apk_path.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(row1, text="📁 浏览", width=70, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.browse_apk).pack(side="left", padx=5)
        ctk.CTkButton(row1, text="📥 安装", width=80, command=self.install_apk).pack(side="left", padx=5)
        ctk.CTkButton(row1, text="📥📥 批量安装", width=90, fg_color="#059669", hover_color="#047857", command=self.batch_install_apk).pack(side="left")
        
        mid_row = ctk.CTkFrame(frame, fg_color="transparent")
        mid_row.pack(fill="x")
        app_left_wrapper = ctk.CTkFrame(mid_row, fg_color="transparent")
        app_left_wrapper.pack(side="left", fill="both", expand=True, padx=(0, 10))
        app_right_wrapper = ctk.CTkFrame(mid_row, fg_color="transparent")
        app_right_wrapper.pack(side="left", fill="both", expand=True, padx=(10, 0))

        launch_card = self.create_card(app_left_wrapper, "应用启动与图标获取")
        row_pkg = ctk.CTkFrame(launch_card, fg_color="transparent")
        row_pkg.pack(fill="x", pady=(0, 10))
        self.launch_pkg = ctk.CTkEntry(row_pkg, placeholder_text="应用包名，例如: com.tencent.mm")
        self.launch_pkg.pack(side="left", fill="x", expand=True, pady=(0, 15), padx=(0, 5))
        ctk.CTkButton(row_pkg, text="📋 粘贴", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.paste_pkg_clipboard).pack(side="right", pady=(0, 15))
        
        btn_row_pkg = ctk.CTkFrame(launch_card, fg_color="transparent")
        btn_row_pkg.pack(fill="x")
        ctk.CTkButton(btn_row_pkg, text="🚀 启动应用", command=self.launch_app).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(btn_row_pkg, text="🖼 获取图标", fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.get_app_icon).pack(side="left", fill="x", expand=True, padx=(5, 0))

        icon_row = ctk.CTkFrame(launch_card, fg_color="transparent")
        icon_row.pack(fill="x", pady=(20, 0))
        self.icon_canvas = tk.Canvas(icon_row, width=64, height=64, bg="#F8FAFC", highlightthickness=1, highlightbackground="#E2E8F0")
        self.icon_canvas.pack(side="left", padx=(0, 15))
        self.icon_canvas.create_text(32, 32, text="图标", fill="#94A3B8")
        self.app_info_label = ctk.CTkLabel(icon_row, text="等待提取...", text_color=TEXT_SUB, justify="left")
        self.app_info_label.pack(side="left")

        manual_uninst_card = self.create_card(app_right_wrapper, "手动批量卸载")
        uninst_btn_row = ctk.CTkFrame(manual_uninst_card, fg_color="transparent")
        uninst_btn_row.pack(fill="x", pady=(0, 10))
        ctk.CTkButton(uninst_btn_row, text="🗑 卸载", width=60, fg_color=DANGER_COLOR, hover_color="#B91C1C", command=self.uninstall_app).pack(side="left", padx=(0, 5))
        ctk.CTkButton(uninst_btn_row, text="📄 导入", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.import_package_list).pack(side="left", padx=(0, 5))
        ctk.CTkButton(uninst_btn_row, text="🧹 清空", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=lambda: self.uninstall_pkg.delete('1.0', 'end')).pack(side="left")
        
        self.uninstall_pkg = ctk.CTkTextbox(manual_uninst_card, height=100, fg_color="#F8FAFC", text_color=TEXT_MAIN, font=("Consolas", 12), border_width=1, border_color="#E2E8F0")
        self.uninstall_pkg.pack(fill="x", expand=True)

        list_card = self.create_card(frame, "第三方应用列表")
        list_btn_row = ctk.CTkFrame(list_card, fg_color="transparent")
        list_btn_row.pack(fill="x", pady=(0, 10))
        
        btn_get_list = ctk.CTkButton(list_btn_row, text="📋 重新获取列表", fg_color=PRIMARY_COLOR, hover_color=HOVER_COLOR, command=self.list_packages)
        btn_get_list.pack(side="left", padx=(0, 10))
        self.primary_buttons.append(btn_get_list)
        
        ctk.CTkButton(list_btn_row, text="🧹 清除选中应用数据", fg_color="#F59E0B", hover_color="#D97706", command=self.clear_app_data).pack(side="left", padx=(0, 10))
        ctk.CTkButton(list_btn_row, text="🗑 卸载选中", fg_color=DANGER_COLOR, hover_color="#B91C1C", command=self.batch_uninstall_selected).pack(side="right")
        
        self.pkg_listbox = tk.Listbox(list_card, height=10, bg="#F8FAFC", fg=TEXT_MAIN, selectbackground="#DBEAFE", selectforeground=PRIMARY_COLOR, font=("Consolas", 11), borderwidth=1, relief="solid", highlightthickness=0, selectmode='extended')
        self.pkg_listbox.pack(fill="both", expand=True)
        self.pkg_listbox.bind('<Double-Button-1>', self.on_pkg_double_click)

    def init_file_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["file"] = frame
        self.current_remote_path = "/sdcard/"
        self.current_local_path = os.path.abspath(SCRIPT_DIR)
        self.selected_remote_items = []
        self.selected_local_items = []
        self.file_clipboard = {"side": None, "paths": []}

        panes_container = ctk.CTkFrame(frame, fg_color="transparent")
        panes_container.pack(fill="both", expand=True, pady=(0, 15))
        panes_container.grid_columnconfigure(0, weight=1, uniform="pane")
        panes_container.grid_columnconfigure(1, weight=1, uniform="pane")
        panes_container.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Modern.Treeview", background=CARD_COLOR, foreground=TEXT_MAIN, fieldbackground=CARD_COLOR, rowheight=30, borderwidth=0, font=("Microsoft YaHei UI", 11))
        style.configure("Modern.Treeview.Heading", background="#F8FAFC", foreground=TEXT_SUB, font=("Microsoft YaHei UI", 12, "bold"), borderwidth=0, relief="flat")
        style.map("Modern.Treeview", background=[('selected', '#DBEAFE')], foreground=[('selected', PRIMARY_COLOR)])

        left_wrapper = ctk.CTkFrame(panes_container, fg_color="transparent")
        left_wrapper.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        right_wrapper = ctk.CTkFrame(panes_container, fg_color="transparent")
        right_wrapper.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        left_pane = self.create_card(left_wrapper, "📱 手机文件系统 (Remote)")
        remote_toolbar = ctk.CTkFrame(left_pane, fg_color="transparent")
        remote_toolbar.pack(fill="x", pady=(0, 10))
        ctk.CTkButton(remote_toolbar, text="⬆ 返回", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.nav_remote_up).pack(side="left", padx=(0, 5))
        ctk.CTkButton(remote_toolbar, text="🔄 刷新", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.refresh_remote_files).pack(side="left", padx=(0, 10))
        
        self.remote_path_var = tk.StringVar(value=self.current_remote_path)
        remote_entry = ctk.CTkEntry(remote_toolbar, textvariable=self.remote_path_var, font=("Consolas", 12))
        remote_entry.pack(side="left", fill="x", expand=True)
        remote_entry.bind("<Return>", lambda e: self.load_remote_files(self.remote_path_var.get()))

        remote_tree_wrap = ctk.CTkFrame(left_pane, corner_radius=6, border_width=1, border_color="#E2E8F0")
        remote_tree_wrap.pack(fill="both", expand=True)
        scroll_r = ttk.Scrollbar(remote_tree_wrap)
        scroll_r.pack(side="right", fill="y", pady=2, padx=(0, 2))
        self.remote_tree = ttk.Treeview(remote_tree_wrap, columns=("Name", "Size", "Date"), show="headings", style="Modern.Treeview", yscrollcommand=scroll_r.set)
        scroll_r.config(command=self.remote_tree.yview)
        
        self.remote_tree.heading("Name", text="名称", anchor="w")
        self.remote_tree.heading("Size", text="大小", anchor="e")
        self.remote_tree.heading("Date", text="修改时间", anchor="center")
        self.remote_tree.column("Name", width=200, anchor="w")
        self.remote_tree.column("Size", width=80, anchor="e")
        self.remote_tree.column("Date", width=120, anchor="center")
        self.remote_tree.pack(fill="both", expand=True, padx=2, pady=2)
        
        self.remote_tree.bind("<Double-1>", self.on_remote_double_click)
        self.remote_tree.bind("<<TreeviewSelect>>", self.on_remote_select)
        self.remote_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, 'remote'))
        self.remote_tree.bind("<ButtonPress-1>", lambda e: self.on_drag_start(e, 'remote'))
        self.remote_tree.bind("<B1-Motion>", lambda e: self.on_drag_motion(e, 'remote'))
        self.remote_tree.bind("<ButtonRelease-1>", lambda e: self.on_drag_release(e, 'remote'))

        right_pane = self.create_card(right_wrapper, "💻 电脑文件系统 (Local)")
        local_toolbar = ctk.CTkFrame(right_pane, fg_color="transparent")
        local_toolbar.pack(fill="x", pady=(0, 10))
        ctk.CTkButton(local_toolbar, text="⬆ 返回", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.nav_local_up).pack(side="left", padx=(0, 5))
        ctk.CTkButton(local_toolbar, text="🔄 刷新", width=60, fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.refresh_local_files).pack(side="left", padx=(0, 10))
        
        self.local_path_var = tk.StringVar(value=self.current_local_path)
        local_entry = ctk.CTkEntry(local_toolbar, textvariable=self.local_path_var, font=("Consolas", 12))
        local_entry.pack(side="left", fill="x", expand=True)
        local_entry.bind("<Return>", lambda e: self.load_local_files(self.local_path_var.get()))

        local_tree_wrap = ctk.CTkFrame(right_pane, corner_radius=6, border_width=1, border_color="#E2E8F0")
        local_tree_wrap.pack(fill="both", expand=True)
        scroll_l = ttk.Scrollbar(local_tree_wrap)
        scroll_l.pack(side="right", fill="y", pady=2, padx=(0, 2))
        self.local_tree = ttk.Treeview(local_tree_wrap, columns=("Name", "Size", "Date"), show="headings", style="Modern.Treeview", yscrollcommand=scroll_l.set)
        scroll_l.config(command=self.local_tree.yview)
        
        self.local_tree.heading("Name", text="名称", anchor="w")
        self.local_tree.heading("Size", text="大小", anchor="e")
        self.local_tree.heading("Date", text="修改时间", anchor="center")
        self.local_tree.column("Name", width=200, anchor="w")
        self.local_tree.column("Size", width=80, anchor="e")
        self.local_tree.column("Date", width=120, anchor="center")
        self.local_tree.pack(fill="both", expand=True, padx=2, pady=2)

        self.local_tree.bind("<Double-1>", self.on_local_double_click)
        self.local_tree.bind("<<TreeviewSelect>>", self.on_local_select)
        self.local_tree.bind("<Button-3>", lambda e: self.show_context_menu(e, 'local'))
        self.local_tree.bind("<ButtonPress-1>", lambda e: self.on_drag_start(e, 'local'))
        self.local_tree.bind("<B1-Motion>", lambda e: self.on_drag_motion(e, 'local'))
        self.local_tree.bind("<ButtonRelease-1>", lambda e: self.on_drag_release(e, 'local'))

        action_bar = ctk.CTkFrame(frame, fg_color=CARD_COLOR, corner_radius=12)
        action_bar.pack(fill="x")
        btn_wrapper = ctk.CTkFrame(action_bar, fg_color="transparent")
        btn_wrapper.pack(pady=15, padx=20)
        
        self.btn_pull = ctk.CTkButton(btn_wrapper, text="提取至电脑 (Pull) ➔", font=("Microsoft YaHei UI", 14, "bold"), height=45, fg_color="#059669", hover_color="#047857", command=self.do_pull)
        self.btn_pull.pack(side="left", padx=20)
        self.btn_push = ctk.CTkButton(btn_wrapper, text="⬅ 推送至手机 (Push)", font=("Microsoft YaHei UI", 14, "bold"), height=45, fg_color=PRIMARY_COLOR, hover_color=HOVER_COLOR, command=self.do_push)
        self.btn_push.pack(side="left", padx=20)
        self.primary_buttons.append(self.btn_push)

    def on_drag_start(self, event, side):
        tree = self.local_tree if side == 'local' else self.remote_tree
        row = tree.identify_row(event.y)
        if row and row not in tree.selection(): tree.selection_set(row)
        self._drag_start_x, self._drag_start_y = event.x, event.y
        self.is_dragging = False

    def on_drag_motion(self, event, side):
        tree = self.local_tree if side == 'local' else self.remote_tree
        if not tree.selection(): return
        if abs(event.x - self._drag_start_x) > 5 or abs(event.y - self._drag_start_y) > 5:
            self.is_dragging = True
            tree.config(cursor="hand2")

    def on_drag_release(self, event, side):
        tree = self.local_tree if side == 'local' else self.remote_tree
        tree.config(cursor="")
        if getattr(self, 'is_dragging', False):
            self.is_dragging = False
            widget_under_cursor = self.winfo_containing(event.x_root, event.y_root)
            if side == 'remote' and widget_under_cursor == self.local_tree: self.do_pull()
            elif side == 'local' and widget_under_cursor == self.remote_tree: self.do_push()

    def show_context_menu(self, event, side):
        tree = self.local_tree if side == 'local' else self.remote_tree
        row = tree.identify_row(event.y)
        if row and row not in tree.selection(): tree.selection_set(row)
            
        menu = tk.Menu(self, tearoff=0, bg=CARD_COLOR, fg=TEXT_MAIN, activebackground=PRIMARY_COLOR, activeforeground="white", font=("Microsoft YaHei UI", 10), borderwidth=1, relief="solid")
        has_sel = bool(tree.selection())
        
        if has_sel:
            menu.add_command(label="📂 打开/进入", command=lambda: self.on_local_double_click(None) if side == 'local' else self.on_remote_double_click(None))
            menu.add_command(label="⬅ 发送至对面", command=self.do_push if side == 'local' else self.do_pull)
            menu.add_separator()
            menu.add_command(label="📄 复制", command=lambda: self.do_copy(side))
            
        state = "normal" if self.file_clipboard["paths"] and self.file_clipboard["side"] != side else "disabled"
        menu.add_command(label="📋 粘贴发送", state=state, command=lambda: self.do_paste(side))
        
        if has_sel:
            menu.add_separator()
            menu.add_command(label="🗑 删除", foreground=DANGER_COLOR, activeforeground="white", activebackground=DANGER_COLOR, command=lambda: self.do_delete(side))
        menu.tk_popup(event.x_root, event.y_root)

    def do_copy(self, side):
        items = self.selected_local_items if side == 'local' else self.selected_remote_items
        if not items: return
        base = self.current_local_path if side == 'local' else self.current_remote_path
        paths = [posixpath.join(base, item) if side == 'remote' else os.path.join(base, item) for item in items]
        self.file_clipboard = {"side": side, "paths": paths}
        self.update_status(f"已复制 {len(paths)} 个项目")

    def do_paste(self, target_side):
        if not self.file_clipboard["paths"]: return
        source_side, paths = self.file_clipboard["side"], self.file_clipboard["paths"]
        self.update_status("正在粘贴...")
        def work():
            for p in paths:
                if source_side == 'local': run_adb(['push', p, self.current_remote_path])
                else: run_adb(['pull', p, self.current_local_path])
            self.after(0, lambda: [self.update_status("粘贴完成"), self.refresh_remote_files() if target_side == 'remote' else self.refresh_local_files()])
        threading.Thread(target=work, daemon=True).start()

    def do_delete(self, side):
        items = self.selected_local_items if side == 'local' else self.selected_remote_items
        if not items or not messagebox.askyesno("确认", f"确定删除这 {len(items)} 个项目吗？"): return
            
        self.update_status("正在删除...")
        if side == 'remote':
            def work():
                cmds = [f"rm -rf {quote_cmd_arg(posixpath.join(self.current_remote_path, i))}" for i in items]
                run_adb_shell_batch(cmds)
                self.after(0, lambda: [self.update_status("删除完毕"), self.refresh_remote_files()])
            threading.Thread(target=work, daemon=True).start()
        else:
            def work_local():
                for i in items:
                    target = os.path.join(self.current_local_path, i)
                    try: 
                        if os.path.isdir(target): shutil.rmtree(target)
                        else: os.remove(target)
                    except: pass
                self.after(0, lambda: [self.update_status("删除完毕"), self.refresh_local_files()])
            threading.Thread(target=work_local, daemon=True).start()

    def load_remote_files(self, path):
        if not path.endswith('/'): path += '/'
        self.current_remote_path, self.remote_path_var = path, tk.StringVar(value=path) # 修正变量重置
        self.remote_tree.delete(*self.remote_tree.get_children())
        run_adb_async(['shell', 'ls', '-la', quote_cmd_arg(path)], self.render_remote_files)

    def render_remote_files(self, output):
        self.remote_tree.delete(*self.remote_tree.get_children())
        if "Permission denied" in output: return self.update_status("权限被拒绝", False)
        dirs, files = [], []
        for line in output.splitlines():
            line = line.strip()
            if not line or line.startswith('total'): continue
            parts = line.split()
            if len(parts) >= 6 and parts[0][0] in '-dlcsb':
                perms = parts[0]
                idx = -1
                for i, p in enumerate(parts):
                    if ':' in p and i > 3: idx = i; break
                if idx != -1: 
                    name, size, date = " ".join(parts[idx+1:]), parts[idx-2], parts[idx-1] + " " + parts[idx]
                else: 
                    name, size, date = parts[-1], "", ""
                if name in ('.', '..'): continue
                if perms.startswith('l') and ' -> ' in name: name = name.split(' -> ')[0]
                is_dir = perms.startswith('d') or perms.startswith('l')
                if is_dir: dirs.append((f"📁 {name}", "", date, name, "dir"))
                else:
                    try: s = int(size); sz = f"{s/1024:.1f} KB" if s < 1024*1024 else f"{s/(1024*1024):.1f} MB"
                    except: sz = size
                    files.append((f"📄 {name}", sz, date, name, "file"))
        for d in sorted(dirs): self.remote_tree.insert("", "end", values=d[:3], tags=d[3:])
        for f in sorted(files): self.remote_tree.insert("", "end", values=f[:3], tags=f[3:])

    def on_remote_select(self, event):
        self.selected_remote_items = [self.remote_tree.item(i, "tags")[0] for i in self.remote_tree.selection() if self.remote_tree.item(i, "tags")]

    def on_remote_double_click(self, event):
        if sel := self.remote_tree.selection():
            tags = self.remote_tree.item(sel[0], "tags")
            if tags and tags[1] == "dir": self.load_remote_files(posixpath.join(self.current_remote_path, tags[0]))

    def nav_remote_up(self):
        p = self.current_remote_path.rstrip('/')
        self.load_remote_files(posixpath.dirname(p) if p else '/')

    def refresh_remote_files(self): self.load_remote_files(self.current_remote_path)

    def load_local_files(self, path):
        try:
            path = os.path.abspath(path)
            if not os.path.isdir(path): return
            self.current_local_path = path
            self.local_path_var.set(path)
            self.local_tree.delete(*self.local_tree.get_children())
            dirs, files = [], []
            for n in os.listdir(path):
                st = os.stat(os.path.join(path, n))
                dt = datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M')
                if stat.S_ISDIR(st.st_mode): dirs.append((f"📁 {n}", "", dt, n, "dir"))
                else:
                    s = st.st_size
                    sz = f"{s/1024:.1f} KB" if s < 1024*1024 else f"{s/(1024*1024):.1f} MB"
                    files.append((f"📄 {n}", sz, dt, n, "file"))
            for d in sorted(dirs): self.local_tree.insert("", "end", values=d[:3], tags=d[3:])
            for f in sorted(files): self.local_tree.insert("", "end", values=f[:3], tags=f[3:])
        except Exception as e: self.update_status(f"读取失败: {e}", False)

    def on_local_select(self, event): 
        self.selected_local_items = [self.local_tree.item(i, "tags")[0] for i in self.local_tree.selection() if self.local_tree.item(i, "tags")]

    def on_local_double_click(self, event):
        if sel := self.local_tree.selection():
            tags = self.local_tree.item(sel[0], "tags")
            if tags and tags[1] == "dir": self.load_local_files(os.path.join(self.current_local_path, tags[0]))

    def nav_local_up(self): self.load_local_files(os.path.dirname(self.current_local_path))
    def refresh_local_files(self): self.load_local_files(self.current_local_path)
    def do_push(self):
        if not self.selected_local_items: return
        self.update_status("推送中...")
        def work():
            for i in self.selected_local_items: run_adb(['push', os.path.join(self.current_local_path, i), self.current_remote_path])
            self.after(0, lambda: [self.update_status("推送完成"), self.refresh_remote_files()])
        threading.Thread(target=work, daemon=True).start()
    def do_pull(self):
        if not self.selected_remote_items: return
        self.update_status("提取中...")
        def work():
            for i in self.selected_remote_items: run_adb(['pull', posixpath.join(self.current_remote_path, i), self.current_local_path])
            self.after(0, lambda: [self.update_status("提取完成"), self.refresh_local_files()])
        threading.Thread(target=work, daemon=True).start()

    def init_log_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["log"] = frame
        card = self.create_card(frame, "Logcat 控制台")
        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, 15))
        ctk.CTkButton(btn_row, text="▶ 开始抓取", fg_color="#059669", hover_color="#047857", command=self.start_logcat).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="⏹ 停止", fg_color=DANGER_COLOR, hover_color="#B91C1C", command=self.stop_logcat).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="🧹 清空", command=self.clear_logcat).pack(side="left", padx=10)
        self.logcat_output = ctk.CTkTextbox(card, fg_color="#F8FAFC", font=("Consolas", 12))
        self.logcat_output.pack(fill="both", expand=True)
        self.logcat_running, self.logcat_queue = False, queue.Queue()

    def start_logcat(self):
        if self.logcat_running: return
        self.logcat_running = True
        def work():
            self.logcat_process = subprocess.Popen([ADB_PATH, 'logcat', '-v', 'time'], stdout=subprocess.PIPE, text=True, errors='replace', creationflags=subprocess.CREATE_NO_WINDOW)
            while self.logcat_running:
                line = self.logcat_process.stdout.readline()
                if not line: break
                self.logcat_queue.put(line)
        threading.Thread(target=work, daemon=True).start()
        self.process_logcat_queue()

    def process_logcat_queue(self):
        if not self.logcat_running and self.logcat_queue.empty(): return
        for _ in range(100):
            try: self.logcat_output.insert('end', self.logcat_queue.get_nowait())
            except queue.Empty: break
        self.logcat_output.see('end')
        self.after(100, self.process_logcat_queue)

    def stop_logcat(self): 
        self.logcat_running = False
        if hasattr(self, 'logcat_process'): self.logcat_process.kill()

    def clear_logcat(self): self.logcat_output.delete('1.0', 'end')

    def init_scrcpy_frame(self):
        frame = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        self.frames["scrcpy"] = frame
        card = self.create_card(frame, "投屏参数配置")
        self.scrcpy_resolution = ctk.CTkEntry(card, placeholder_text="分辨率 (如 1024)")
        self.scrcpy_resolution.pack(pady=10)
        self.scrcpy_nosound = ctk.BooleanVar()
        ctk.CTkCheckBox(card, text="无音频", variable=self.scrcpy_nosound).pack(pady=10)
        ctk.CTkButton(card, text="🎬 启动投屏", height=50, command=self.start_scrcpy).pack(fill="x", pady=20)

    def start_scrcpy(self):
        cmd = [SCRCPY_PATH]
        if res := self.scrcpy_resolution.get().strip(): cmd.extend(['--max-size', res])
        if self.scrcpy_nosound.get(): cmd.append('--no-audio')
        threading.Thread(target=lambda: subprocess.Popen(cmd, cwd=SCRCPY_DIR), daemon=True).start()

    def init_shortcuts_frame(self):
        frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.frames["shortcuts"] = frame
        top_card = self.create_card(frame, "快捷指令执行")
        self.shortcut_log = ctk.CTkTextbox(top_card, height=100)
        self.shortcut_log.pack(fill="x")
        scroll = ctk.CTkScrollableFrame(frame)
        scroll.pack(fill="both", expand=True)
        cmds = [("版本信息", "shell getprop ro.build.version.release"), ("设备型号", "shell getprop ro.product.model"), ("电池状态", "shell dumpsys battery"), ("重启", "reboot")]
        for n, c in cmds: ctk.CTkButton(scroll, text=n, command=lambda cmd=c, name=n: run_adb_async(shlex.split(cmd), lambda r: self.shortcut_log.insert('end', f"{name}: {r}\n"))).pack(pady=5, fill="x")

    def show_theme_picker(self):
        picker = ctk.CTkToplevel(self)
        picker.geometry("300x200")
        for c in ["#2563EB", "#10B981", "#F43F5E", "#F59E0B"]:
            ctk.CTkButton(picker, text=c, fg_color=c, command=lambda color=c: self.apply_theme_color(color, picker)).pack(pady=5)

    def apply_theme_color(self, color, picker):
        picker.destroy()
        Config.set_primary(color)
        messagebox.showinfo("提示", "配色已更新")

    def check_adb(self): self.refresh_devices()

    def refresh_devices(self):
        def callback(r):
            self.device_listbox.delete(0, 'end')
            devs = [l.split('\t')[0] for l in r.strip().split('\n')[1:] if '\t' in l]
            for d in devs: self.device_listbox.insert('end', d)
            self.device_status_lbl.configure(text=f"● {len(devs)}个连接", text_color="#10B981" if devs else DANGER_COLOR)
        run_adb_async(['devices'], callback)

    def reboot_cmd(self, mode):
        if messagebox.askyesno("确认", f"重启至 {mode}?"): run_adb_async(['reboot', mode] if mode != 'reboot' else ['reboot'], lambda r: self.update_status("指令已发送"))

    def browse_save_path(self):
        if p := filedialog.askdirectory(): self.save_path.delete(0, 'end'); self.save_path.insert(0, p)

    def open_save_dir(self): os.startfile(self.save_path.get() or SCRIPT_DIR)

    def take_screenshot(self):
        fname = f"shot_{int(time.time())}.png"
        def work():
            run_adb(['shell', 'screencap', '-p', f"/sdcard/{fname}"])
            run_adb(['pull', f"/sdcard/{fname}", os.path.join(self.save_path.get(), fname)])
            run_adb(['shell', 'rm', f"/sdcard/{fname}"])
            self.update_status("截图成功")
        threading.Thread(target=work, daemon=True).start()

    def start_recording(self):
        fname = f"rec_{int(time.time())}.mp4"
        def work():
            run_adb(['shell', 'screenrecord', '--time-limit=30', f"/sdcard/{fname}"])
            run_adb(['pull', f"/sdcard/{fname}", os.path.join(self.save_path.get(), fname)])
            run_adb(['shell', 'rm', f"/sdcard/{fname}"])
            self.update_status("录屏成功")
        threading.Thread(target=work, daemon=True).start()

    def send_text(self):
        if t := self.text_input.get(): run_adb_async(['shell', 'input', 'text', quote_cmd_arg(t)], lambda r: self.update_status("已发送"))

    def browse_apk(self):
        if p := filedialog.askopenfilename(filetypes=[("APK", "*.apk")]): self.apk_path.delete(0, 'end'); self.apk_path.insert(0, p)

    def install_apk(self):
        if p := self.apk_path.get(): run_adb_async(['install', '-r', p], lambda r: messagebox.showinfo("结果", r))

    def batch_install_apk(self):
        if paths := filedialog.askopenfilenames(filetypes=[("APK", "*.apk")]):
            prog = ProgressWindow(self, "批量安装", len(paths))
            def work():
                for p in paths:
                    if prog.is_cancelled(): break
                    res = run_adb(['install', '-r', p])
                    prog.update_progress(os.path.basename(p), 'Success' in res, res)
                prog.finish()
            threading.Thread(target=work, daemon=True).start()

    def launch_app(self):
        if p := self.launch_pkg.get(): run_adb_async(['shell', 'monkey', '-p', p, '1'], lambda r: self.update_status("已启动"))

    def get_app_icon(self): pass # 简化版暂不实现复杂图标提取

    def paste_pkg_clipboard(self):
        try: self.launch_pkg.insert(0, self.clipboard_get())
        except: pass

    def import_package_list(self):
        if p := filedialog.askopenfilename():
            with open(p, 'r') as f: self.uninstall_pkg.insert('1.0', f.read())

    def uninstall_app(self):
        if p := self.uninstall_pkg.get('1.0', 'end').strip(): run_adb_async(['uninstall', p], lambda r: self.update_status("卸载完成"))

    def list_packages(self):
        def callback(r):
            self.pkg_listbox.delete(0, 'end')
            for l in r.splitlines():
                if l.startswith('package:'): self.pkg_listbox.insert('end', l.split(':')[1])
        run_adb_async(['shell', 'pm', 'list', 'packages', '-3'], callback)

    def clear_app_data(self):
        if sel := self.pkg_listbox.curselection():
            pkg = self.pkg_listbox.get(sel[0])
            run_adb_async(['shell', 'pm', 'clear', pkg], lambda r: self.update_status("数据已清空"))

    def batch_uninstall_selected(self):
        if sel := self.pkg_listbox.curselection():
            pkgs = [self.pkg_listbox.get(i) for i in sel]
            prog = ProgressWindow(self, "批量卸载", len(pkgs))
            def work():
                for p in pkgs:
                    if prog.is_cancelled(): break
                    res = run_adb(['uninstall', p])
                    prog.update_progress(p, 'Success' in res, res)
                prog.finish(self.list_packages)
            threading.Thread(target=work, daemon=True).start()

    def on_pkg_double_click(self, event):
        if sel := self.pkg_listbox.curselection():
            self.launch_pkg.delete(0, 'end')
            self.launch_pkg.insert(0, self.pkg_listbox.get(sel[0]))

if __name__ == '__main__':
    ADBToolkitPro().mainloop()