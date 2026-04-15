import customtkinter as ctk
from config import BG_COLOR, CARD_COLOR, PRIMARY_COLOR, TEXT_SUB, TEXT_MAIN, DANGER_COLOR, HOVER_COLOR

class ProgressWindow(ctk.CTkToplevel):
    def __init__(self, parent, title, total):
        super().__init__(parent)
        self.title(title)
        self.geometry("600x450")
        self.configure(fg_color=BG_COLOR)
        self.transient(parent)
        
        # 修复切回桌面后假死的问题：强制置顶和获取焦点
        self.attributes("-topmost", True)
        self.grab_set()
        self.focus_force()
        
        self.total = total
        self.current = 0
        self.success_count = 0
        self.fail_count = 0
        self.failed_items = []
        self.cancelled = False
        
        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
    def create_widgets(self):
        self.card = ctk.CTkFrame(self, fg_color=CARD_COLOR, corner_radius=15)
        self.card.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.status_label = ctk.CTkLabel(self.card, text="准备中...", font=("Microsoft YaHei UI", 16, "bold"), text_color=PRIMARY_COLOR)
        self.status_label.pack(anchor="w", padx=20, pady=(20, 10))
        
        self.progress_bar = ctk.CTkProgressBar(self.card, progress_color=PRIMARY_COLOR, height=12)
        self.progress_bar.pack(fill="x", padx=20, pady=10)
        self.progress_bar.set(0)
        
        stats_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=5)
        
        self.percent_label = ctk.CTkLabel(stats_frame, text="0%", font=("Microsoft YaHei UI", 14, "bold"))
        self.percent_label.pack(side="left")
        
        self.current_label = ctk.CTkLabel(stats_frame, text=f"进度: 0/{self.total}", text_color=TEXT_SUB)
        self.current_label.pack(side="right")
        
        self.log_text = ctk.CTkTextbox(self.card, fg_color="#F8FAFC", text_color=TEXT_MAIN, font=("Consolas", 12), border_width=1, border_color="#E2E8F0")
        self.log_text.pack(fill="both", expand=True, padx=20, pady=15)
        self.log_text.tag_config('error', foreground=DANGER_COLOR)
        
        self.cancel_btn = ctk.CTkButton(self.card, text="取消任务", fg_color="#F1F5F9", text_color=TEXT_MAIN, hover_color="#E2E8F0", command=self.on_cancel, corner_radius=8)
        self.cancel_btn.pack(side="right", padx=20, pady=(0, 20))
        
    def update_progress(self, item_name, success, detail=""):
        self.current += 1
        if success:
            self.success_count += 1
            self.log_text.insert('end', f"✓ {item_name}\n")
        else:
            self.fail_count += 1
            self.failed_items.append(item_name)
            self.log_text.insert('end', f"✗ {item_name}\n    错误: {detail[:100]}\n", 'error')
        
        self.log_text.see('end')
        percent = self.current / self.total
        self.progress_bar.set(percent)
        self.percent_label.configure(text=f"{int(percent*100)}%")
        self.status_label.configure(text=f"正在处理: {item_name}")
        self.current_label.configure(text=f"进度: {self.current}/{self.total} (成功:{self.success_count} 失败:{self.fail_count})")
        
    def finish(self, callback=None):
        # 任务完成后取消置顶
        self.attributes("-topmost", False)
        self.cancel_btn.configure(text="完成关闭", fg_color=PRIMARY_COLOR, text_color="white", hover_color=HOVER_COLOR, command=self.destroy)
        self.status_label.configure(text="所有任务执行完毕！", text_color="#10B981")
        if self.failed_items:
            self.log_text.insert('end', f"\n{'='*40}\n失败列表 ({len(self.failed_items)}个):\n", 'error')
            for item in self.failed_items:
                self.log_text.insert('end', f"  • {item}\n", 'error')
            self.log_text.see('end')
        if callback: callback()
            
    def on_cancel(self):
        self.cancelled = True
        self.destroy()
        
    def is_cancelled(self): return self.cancelled
