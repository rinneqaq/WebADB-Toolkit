import subprocess
import os

def check_wmic_encoding(cmd):
    try:
        raw_bytes = subprocess.check_output(cmd, shell=True, creationflags=0x08000000)
        print(f"Command: {cmd}")
        print(f"Raw bytes (first 20): {raw_bytes[:20]}")
        try:
            utf8_text = raw_bytes.decode('utf-8')
            print(f"UTF-8 decode successful. Length: {len(utf8_text)}")
        except:
            print("UTF-8 decode failed")
        
        try:
            utf16_text = raw_bytes.decode('utf-16')
            print(f"UTF-16 decode successful. Length: {len(utf16_text)}")
            print(f"Content: {utf16_text.strip()[:50]}")
        except:
            print("UTF-16 decode failed")
    except Exception as e:
        print(f"Error: {e}")

check_wmic_encoding("wmic cpu get processorid")
