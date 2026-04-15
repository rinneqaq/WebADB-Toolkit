import os

class Config:
    BG_COLOR = "#F3F5F9"
    CARD_COLOR = "#FFFFFF"
    TEXT_MAIN = "#1F2937"
    TEXT_SUB = "#6B7280"
    PRIMARY_COLOR = "#2563EB"
    HOVER_COLOR = "#1D4ED8"
    DANGER_COLOR = "#DC2626"
    
    @classmethod
    def set_primary(cls, color):
        cls.PRIMARY_COLOR = color
        try:
            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            cls.HOVER_COLOR = f"#{max(0, r-30):02x}{max(0, g-30):02x}{max(0, b-30):02x}"
        except:
            cls.HOVER_COLOR = color

# 全局变量射，以便兼容旧代码引用
BG_COLOR = Config.BG_COLOR
CARD_COLOR = Config.CARD_COLOR
TEXT_MAIN = Config.TEXT_MAIN
TEXT_SUB = Config.TEXT_SUB
PRIMARY_COLOR = Config.PRIMARY_COLOR
HOVER_COLOR = Config.HOVER_COLOR
DANGER_COLOR = Config.DANGER_COLOR

# 路径配置
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRCPY_DIR = os.path.join(SCRIPT_DIR, "scrcpy-win64-v3.3.3")
ADB_PATH = os.path.join(SCRCPY_DIR, "adb.exe")
SCRCPY_PATH = os.path.join(SCRCPY_DIR, "scrcpy.exe")
