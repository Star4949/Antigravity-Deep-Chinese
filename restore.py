# -*- coding: utf-8 -*-
"""
Antigravity 深度汉化一键还原工具 (Antigravity Restore Tool)
功能：
1. 检测备份的官方原版 app.asar.bak
2. 无损恢复原版 app.asar
"""

import os
import sys
import shutil

def get_default_install_dir():
    local_app_data = os.environ.get('LOCALAPPDATA', '')
    candidates = [
        os.path.join(local_app_data, 'Programs', 'antigravity', 'resources'),
        r'C:\Program Files\Antigravity\resources',
        r'C:\Program Files (x86)\Antigravity\resources'
    ]
    for c in candidates:
        if os.path.exists(os.path.join(c, 'app.asar')):
            return c
    return None

def main():
    print("=" * 60)
    print("        Antigravity 官方英文原版一键还原工具")
    print("=" * 60)
    
    target_res_dir = None
    if len(sys.argv) > 1:
        target_res_dir = sys.argv[1]
    else:
        target_res_dir = get_default_install_dir()
        
    if not target_res_dir or not os.path.exists(target_res_dir):
        print("[-] 错误：未能找到 Antigravity 安装目录。")
        sys.exit(1)

    asar_path = os.path.join(target_res_dir, 'app.asar')
    bak_path = asar_path + '.bak'

    if not os.path.exists(bak_path):
        print(f"[-] 错误：未找到原版备份文件: {bak_path}")
        print("    如果当前未曾执行过汉化，则无需还原。")
        sys.exit(1)

    print(f"[*] 发现官方备份: {bak_path}")
    print("[*] 正在还原官方原版 app.asar ...")
    shutil.copy2(bak_path, asar_path)
    print("[+] 还原成功！Antigravity 已恢复为官方纯净英文原版。")
    print("=" * 60)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n[-] 运行异常: {e}")
        sys.exit(1)
    finally:
        if sys.stdin and sys.stdin.isatty():
            try:
                input("\n按回车键[Enter]退出...")
            except Exception:
                pass
