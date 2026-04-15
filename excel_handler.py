import os
import shutil
import pandas as pd
from datetime import datetime

class ExcelHandler:
    COL_APP_NAME = "app名称"
    COL_APP_PACKAGE = "app包名"
    COL_MAIN_DOMAIN = "主控域名"
    COL_REMARK = "备注"

    def __init__(self, log_func):
        self.log_func = log_func

    def log(self, msg):
        self.log_func(msg)

    def preprocess_target_df(self, df):
        # 向量化处理：去除空行并保留每组 App 的第一行（作为元数据行）
        df = df.dropna(how="all").copy()
        if self.COL_APP_NAME not in df.columns or self.COL_APP_PACKAGE not in df.columns:
            return df
        # 标记 App 边界（名称或包名非空）
        is_app_start = df[self.COL_APP_NAME].notna() | df[self.COL_APP_PACKAGE].notna()
        return df[is_app_start].copy()

    def load_reference_data(self, reference_dir, target_filename):
        all_refs = []
        for file in os.listdir(reference_dir):
            if not file.endswith(".xlsx") or file == target_filename: continue
            try:
                ref_df = pd.read_excel(os.path.join(reference_dir, file), engine="openpyxl").dropna(how="all")
                if all(col in ref_df.columns for col in [self.COL_APP_NAME, self.COL_APP_PACKAGE, self.COL_MAIN_DOMAIN]):
                    all_refs.append(ref_df[[self.COL_APP_NAME, self.COL_APP_PACKAGE, self.COL_MAIN_DOMAIN]])
            except: continue
        
        if not all_refs: return pd.DataFrame()
        # 合并所有参考，去重，保留最新
        master_ref = pd.concat(all_refs).drop_duplicates()
        master_ref[self.COL_APP_NAME] = master_ref[self.COL_APP_NAME].astype(str).str.strip()
        master_ref[self.COL_APP_PACKAGE] = master_ref[self.COL_APP_PACKAGE].astype(str).str.strip()
        return master_ref

    def sync(self, target_file, completion_callback):
        try:
            self.log(f"🚀 启动向量化同步：{os.path.basename(target_file)}")
            master_ref = self.load_reference_data(os.path.dirname(target_file), os.path.basename(target_file))
            if master_ref.empty:
                self.log("⚠️ 无参考数据")
                return completion_callback(-1)

            target_df = pd.read_excel(target_file, engine="openpyxl").dropna(how="all")
            # 备份并清理
            shutil.copy2(target_file, f"{os.path.splitext(target_file)[0]}_bak.xlsx")
            
            # 核心向量化逻辑：使用 Merge 替代循环
            # 1. 提取 target 中的基础 App 信息
            memo = target_df[[self.COL_APP_NAME, self.COL_APP_PACKAGE]].copy()
            memo = memo[memo[self.COL_APP_NAME].notna() | memo[self.COL_APP_PACKAGE].notna()]
            
            # 2. 关联 Master Ref
            merged = pd.merge(memo, master_ref, on=[self.COL_APP_NAME, self.COL_APP_PACKAGE], how="left")
            
            # 3. 结果写回
            merged.to_excel(target_file, index=False, engine="openpyxl")
            self.log(f"✅ 同步完成，处理了 {len(merged)} 条包数据")
            completion_callback(len(merged))
        except Exception as e:
            self.log(f"❌ 错误: {e}")
            completion_callback(-1)
