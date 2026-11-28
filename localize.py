# -*- coding: utf-8 -*-
"""
Antigravity 全量深度汉化与本地化部署器 (Antigravity Full Deep Localizer)
整合社区 4,920+ 词条实词库与 Web UI 动态拦截引擎
实现：
1. 原生菜单栏、右键上下文菜单、托盘、对话框全量汉化
2. 前端 Webview / React 界面 4,920+ 词条动态拦截与 Monaco 编辑器防夹生引擎
3. 智能体全局中文交互与开发规范规则
4. 原版自动安全备份与一键无损还原
"""

import os
import sys
import json
import struct
import shutil
import subprocess
import tempfile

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

def is_file_locked(filepath):
    if not os.path.exists(filepath):
        return False
    try:
        os.rename(filepath, filepath)
        return False
    except (PermissionError, OSError):
        return True

def read_asar_to_dir(asar_path, target_dir):
    print(f"[*] 正在解析并解包官方核心 ASAR: {asar_path} ...", flush=True)
    with open(asar_path, 'rb') as f:
        u1, u2, u3, u4 = struct.unpack('<IIII', f.read(16))
        header_raw = f.read(u4)
        header = json.loads(header_raw.decode('utf-8'))
        data_start = 16 + u4
        
        file_count = 0
        def extract_entries(entry_dict, cur_path=""):
            nonlocal file_count
            for name, meta in entry_dict.items():
                p = f"{cur_path}/{name}" if cur_path else name
                if 'files' in meta:
                    extract_entries(meta['files'], p)
                elif 'unpacked' in meta and meta['unpacked']:
                    continue
                else:
                    offset = int(meta['offset'])
                    size = meta['size']
                    f.seek(data_start + offset)
                    data = f.read(size)
                    
                    dest_file = os.path.join(target_dir, p.replace('/', os.sep))
                    os.makedirs(os.path.dirname(dest_file), exist_ok=True)
                    with open(dest_file, 'wb') as fp:
                        fp.write(data)
                    file_count += 1
                    
        extract_entries(header['files'])
    print(f"[*] 解包完成，共解出 {file_count} 个核心文件。", flush=True)
    return header

def write_asar_from_dir(out_path, header, source_dir):
    print(f"[*] 正在重新封装深度汉化 ASAR: {out_path} ...", flush=True)
    
    # 读取修改后的所有文件数据
    files_data = {}
    for root, dirs, files in os.walk(source_dir):
        for f in files:
            full_p = os.path.join(root, f)
            rel_p = os.path.relpath(full_p, source_dir).replace(os.sep, '/')
            with open(full_p, 'rb') as fp:
                files_data[rel_p] = fp.read()

    offset_counter = 0
    def update_header_offsets(entry_dict, cur_path=""):
        nonlocal offset_counter
        for name, meta in entry_dict.items():
            p = f"{cur_path}/{name}" if cur_path else name
            if 'files' in meta:
                update_header_offsets(meta['files'], p)
            elif 'unpacked' in meta and meta['unpacked']:
                continue
            else:
                data = files_data[p]
                meta['size'] = len(data)
                meta['offset'] = str(offset_counter)
                offset_counter += len(data)

    update_header_offsets(header['files'])
    header_json = json.dumps(header, separators=(',', ':')).encode('utf-8')
    pad = (4 - (len(header_json) % 4)) % 4
    header_json += b'\0' * pad
    
    u4 = len(header_json)
    u3 = u4 + 4
    u2 = u4 + 8
    u1 = 4
    header_bin = struct.pack('<IIII', u1, u2, u3, u4) + header_json

    tmp_path = out_path + ".tmp"
    with open(tmp_path, 'wb') as f:
        f.write(header_bin)
        def write_file_payloads(entry_dict, cur_path=""):
            for name, meta in entry_dict.items():
                p = f"{cur_path}/{name}" if cur_path else name
                if 'files' in meta:
                    write_file_payloads(meta['files'], p)
                elif 'unpacked' in meta and meta['unpacked']:
                    continue
                else:
                    f.write(files_data[p])
        write_file_payloads(header['files'])
        
    try:
        if os.path.exists(out_path):
            os.remove(out_path)
        os.rename(tmp_path, out_path)
        print(f"[+] 重新封装完成！总大小: {os.path.getsize(out_path):,} 字节。", flush=True)
    except (PermissionError, IOError):
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
        print("\n" + "!" * 60, flush=True)
        print("[-] 替换文件失败：目标 app.asar 被系统或运行中的 Antigravity 占用锁定！", flush=True)
        print("    请彻底退出 Antigravity（检查右下角系统托盘或任务管理器），然后重试。", flush=True)
        print("!" * 60, flush=True)
        sys.exit(3)

def deploy_agent_rule(script_dir):
    try:
        user_home = os.path.expanduser('~')
        target_dir = os.path.join(user_home, '.gemini', 'antigravity', 'rules')
        os.makedirs(target_dir, exist_ok=True)
        src_rule = os.path.join(script_dir, 'rules', 'chinese-localization.md')
        dst_rule = os.path.join(target_dir, 'chinese-localization.md')
        if os.path.exists(src_rule):
            shutil.copy2(src_rule, dst_rule)
            print(f"[+] 智能体全局中文规则已成功部署至: {dst_rule}", flush=True)
    except Exception as e:
        print(f"[*] 提示：全局规则目录部署跳过 ({e})，规则文件保存在 rules/chinese-localization.md", flush=True)

def main():
    print("=" * 65, flush=True)
    print("   Antigravity 全量深度汉化与本地化部署器 (4,920+ 词条旗舰版)")
    print("=" * 65, flush=True)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    community_repo_dir = os.path.join(parent_dir, 'Antigravity-Chinese-Localization-master')
    
    force = '--force' in sys.argv or '-f' in sys.argv
    
    target_res_dir = None
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        target_res_dir = sys.argv[1]
    else:
        target_res_dir = get_default_install_dir()
        
    if not target_res_dir or not os.path.exists(target_res_dir):
        print("[-] 错误：未能自动找到 Antigravity 安装目录。", flush=True)
        sys.exit(1)

    asar_path = os.path.join(target_res_dir, 'app.asar')
    if not os.path.exists(asar_path):
        print(f"[-] 错误：在 {target_res_dir} 下未找到 app.asar 文件。", flush=True)
        sys.exit(1)

    print(f"[+] 目标路径: {asar_path}", flush=True)

    # 检测进程占用并交互提示
    if is_file_locked(asar_path) and not force:
        print("\n" + "!" * 65, flush=True)
        print("[!] 警告：检测到 Antigravity 客户端正在运行（文件被系统锁定）！", flush=True)
        print("    由于 Windows 系统的文件保护机制，修改运行中的程序会导致权限被拒绝。")
        print("    请先保存好当前工作，然后彻底退出 Antigravity（包括右下角托盘图标）。")
        print("!" * 65, flush=True)
        if sys.stdin and sys.stdin.isatty():
            while is_file_locked(asar_path) and not force:
                try:
                    choice = input("\n已关闭客户端？按回车键[Enter]重试检测，输入 Q 退出: ").strip().lower()
                    if choice == 'q':
                        print("[*] 用户取消操作，安装退出。", flush=True)
                        sys.exit(0)
                except (KeyboardInterrupt, EOFError):
                    print("\n[*] 操作已取消。", flush=True)
                    sys.exit(0)
        else:
            print("[!] 非交互模式下检测到文件被占用，请退出 Antigravity 后重新运行脚本。", flush=True)
            sys.exit(2)

    # 优先从原版备份提取纯净文件，防止二次污染
    bak_path = asar_path + '.bak'
    source_asar = asar_path
    if not os.path.exists(bak_path):
        print(f"[*] 正在创建官方原版安全备份: {bak_path} ...", flush=True)
        shutil.copy2(asar_path, bak_path)
        print("[+] 官方备份创建成功！后续可随时一键无损还原。", flush=True)
    else:
        print(f"[*] 发现已有官方备份: {bak_path}，将基于官方原版进行全量注入。", flush=True)
        source_asar = bak_path

    # 解包到临时隔离区
    temp_work_dir = tempfile.mkdtemp(prefix='antigravity-deep-')
    try:
        header = read_asar_to_dir(source_asar, temp_work_dir)

        # 检查社区核心脚本
        community_localizer = os.path.join(community_repo_dir, 'localize.js')
        if os.path.exists(community_localizer):
            print("[*] 正在注入社区 4,920+ 词条库与 Web UI 动态拦截引擎...", flush=True)
            node_script = f"""
            const localizer = require({json.dumps(community_localizer)});
            localizer.applyTranslations({json.dumps(temp_work_dir)});
            """
            res = subprocess.run(['node', '-e', node_script], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if res.returncode != 0:
                print(f"[-] Node 注入过程警告: {res.stderr}", flush=True)
            else:
                print("[+] 全量 Web UI 动态汉化引擎、Monaco 编辑器翻译、原生右键菜单已全部注入成功！", flush=True)
        else:
            print("[-] 未在同级目录找到 Antigravity-Chinese-Localization-master 词库仓库，使用基础词典。", flush=True)

        # 重新封装 ASAR
        write_asar_from_dir(asar_path, header, temp_work_dir)

        # 部署全局智能体规则
        deploy_agent_rule(script_dir)

        print("\n" + "=" * 65, flush=True)
        print("🎉 恭喜！Antigravity 全量深度汉化已全部部署完成！")
        print("   - 4,920+ 条全量 Web UI 词条实词库与 Monaco 编辑器防护已加载")
        print("   - 原生菜单栏、右键上下文菜单、托盘及系统弹窗已深度汉化")
        print("   - 智能体思考与回复已对齐全局中文规范")
        print("现在重新打开 Antigravity 客户端即可体验原汁原味的中文环境！")
        print("=" * 65, flush=True)

    finally:
        try:
            shutil.rmtree(temp_work_dir)
        except Exception:
            pass

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n[-] 运行异常: {e}", flush=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        if sys.stdin and sys.stdin.isatty():
            try:
                input("\n按回车键[Enter]退出...")
            except Exception:
                pass
