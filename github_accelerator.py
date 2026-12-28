#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub加速工具 v2
一键探测GitHub地址并修改hosts加速访问
关闭时自动恢复hosts（带进度条），恢复完成才退出
"""

import tkinter as tk
from tkinter import ttk
import socket
import os
import subprocess
import threading
import sys
import ctypes
import time

# ==================== 配置 ====================
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
BACKUP_PATH = os.path.join(os.environ.get('TEMP', r'C:\Windows\Temp'), 'hosts_gh_backup.txt')

GITHUB_DOMAINS = [
    "github.com",
    "github.global.ssl.fastly.net",
    "assets.githubusercontent.com",
    "gist.github.com",
    "api.github.com",
    "codeload.github.com",
    "pages.github.com",
    "raw.githubusercontent.com",
    "avatars.githubusercontent.com",
    "central.github.com",
    "cloud.github.com",
    "developer.github.com",
    "enterprise.github.com",
    "githubstatus.com",
    "lab.github.com",
    "securitylab.github.com",
    "follow.github.com",
    "archiveprogram.github.com",
    "education.github.com",
    "desktop.github.com",
    "copilot.github.com",
]

FALLBACK_IPS = {
    "github.com": ["20.247.166.64", "140.82.112.3", "140.82.113.3", "140.82.121.3"],
    "github.global.ssl.fastly.net": ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"],
    "assets.githubusercontent.com": ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"],
    "gist.github.com": ["20.205.243.168"],
    "api.github.com": ["20.205.243.168"],
    "codeload.github.com": ["20.205.243.168"],
    "pages.github.com": ["20.205.243.168"],
    "raw.githubusercontent.com": ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"],
    "avatars.githubusercontent.com": ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"],
    "githubstatus.com": ["140.82.112.3"],
    "central.github.com": ["140.82.112.3"],
    "cloud.github.com": ["140.82.112.3"],
    "developer.github.com": ["140.82.112.3"],
    "enterprise.github.com": ["140.82.112.3"],
    "lab.github.com": ["140.82.112.3"],
    "securitylab.github.com": ["140.82.112.3"],
    "follow.github.com": ["140.82.112.3"],
    "archiveprogram.github.com": ["140.82.112.3"],
    "education.github.com": ["140.82.112.3"],
    "desktop.github.com": ["140.82.112.3"],
    "copilot.github.com": ["140.82.112.3"],
}

GITHUB_HEADER = "# === GitHub加速工具 ==="
GITHUB_FOOTER = "# === GitHub加速工具结束 ==="


def is_admin():
    try:
        return os.getuid() == 0
    except AttributeError:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0


def read_hosts():
    try:
        with open(HOSTS_PATH, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception:
        return ""


def write_hosts(content):
    with open(HOSTS_PATH, 'w', encoding='utf-8') as f:
        f.write(content)


def strip_github_block(content):
    """从hosts内容中移除GitHub加速工具添加的区块，返回清理后的内容。
    标记行兼容标准标记和带说明的变体标记（如"按延迟扫描选取最快IP"）。"""
    lines = content.split('\n')
    filtered = []
    in_github_block = False
    for line in lines:
        stripped = line.strip()
        if 'GitHub加速工具' in line and '===' in line:
            # 标记行（开始/结束/带说明的变体），直接跳过
            if '结束' in stripped:
                in_github_block = False
            else:
                in_github_block = True
            continue
        if in_github_block:
            continue
        if any(d in line for d in GITHUB_DOMAINS) and not stripped.startswith('#'):
            continue
        filtered.append(line)
    return '\n'.join(filtered)


def detect_github_ips():
    """通过DNS解析探测GitHub各域名IP，失败则使用备用IP"""
    results = {}
    for domain in GITHUB_DOMAINS:
        try:
            ip = socket.gethostbyname(domain)
            results[domain] = [ip]
        except socket.gaierror:
            results[domain] = FALLBACK_IPS.get(domain, [])
    return results


def backup_hosts():
    """备份当前hosts（去除旧的GitHub加速条目）"""
    content = read_hosts()
    filtered = strip_github_block(content)
    with open(BACKUP_PATH, 'w', encoding='utf-8') as f:
        f.write(filtered)


def restore_hosts():
    """恢复hosts：优先用备份文件，否则从当前内容中移除加速区块"""
    content = read_hosts()
    if os.path.exists(BACKUP_PATH):
        try:
            with open(BACKUP_PATH, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception:
            content = strip_github_block(content)
    else:
        content = strip_github_block(content)
    write_hosts(content)
    subprocess.run(['ipconfig', '/flushdns'], capture_output=True)
    try:
        if os.path.exists(BACKUP_PATH):
            os.remove(BACKUP_PATH)
    except Exception:
        pass


class GitHubAcceleratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub加速工具")
        self.root.geometry("440x380")
        self.root.resizable(False, False)
        self.root.configure(bg='#f5f5f5')

        self.is_accelerating = False
        self.is_closing = False

        # 标题
        title_label = tk.Label(root, text="GitHub加速工具", font=('Microsoft YaHei', 18, 'bold'),
                              bg='#f5f5f5', fg='#24292e')
        title_label.pack(pady=(20, 5))

        subtitle_label = tk.Label(root, text="一键探测GitHub地址并修改hosts", font=('Microsoft YaHei', 10),
                                  bg='#f5f5f5', fg='#666')
        subtitle_label.pack(pady=(0, 15))

        # 一键加速按钮
        self.btn_accelerate = tk.Button(root, text="一键加速", font=('Microsoft YaHei', 14, 'bold'),
                                        bg='#24292e', fg='white', activebackground='#2f3640',
                                        activeforeground='white', relief='flat', cursor='hand2',
                                        width=12, height=2, command=self.on_accelerate)
        self.btn_accelerate.pack(pady=10)

        # 进度条
        self.progress = ttk.Progressbar(root, length=360, mode='determinate')
        self.progress.pack(pady=(5, 5))

        # 状态标签
        self.status_label = tk.Label(root, text="就绪", font=('Microsoft YaHei', 10),
                                     bg='#f5f5f5', fg='#666')
        self.status_label.pack(pady=5)

        # 关闭按钮
        self.btn_close = tk.Button(root, text="关闭（自动恢复hosts）", font=('Microsoft YaHei', 10),
                                   bg='#e1e4e8', fg='#24292e', relief='flat', cursor='hand2',
                                   command=self.on_close)
        self.btn_close.pack(pady=(10, 15))

        # 处理关闭事件（右上角X）
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- 一键加速 ----------
    def on_accelerate(self):
        if self.is_accelerating or self.is_closing:
            return
        self.is_accelerating = True
        self.btn_accelerate.config(state='disabled')
        self.progress['value'] = 0
        self.status_label.config(text="正在探测GitHub地址...")
        threading.Thread(target=self.do_accelerate, daemon=True).start()

    def do_accelerate(self):
        try:
            # 1. 探测IP
            self.root.after(0, lambda: self.status_label.config(text="正在探测GitHub地址..."))
            ip_map = detect_github_ips()

            # 2. 备份hosts
            self.root.after(0, lambda: self.status_label.config(text="正在备份hosts文件..."))
            self.root.after(0, lambda: self.progress.config(value=10))
            time.sleep(0.3)
            backup_hosts()

            # 3. 修改hosts
            self.root.after(0, lambda: self.status_label.config(text="正在修改hosts文件..."))

            def progress_cb(fraction):
                self.root.after(0, lambda: self.progress.config(value=10 + fraction * 80))

            apply_hosts(ip_map, progress_cb)

            # 4. 刷新DNS
            self.root.after(0, lambda: self.status_label.config(text="正在刷新DNS缓存..."))
            self.root.after(0, lambda: self.progress.config(value=95))
            time.sleep(0.3)
            subprocess.run(['ipconfig', '/flushdns'], capture_output=True)

            # 5. 完成
            self.root.after(0, lambda: self.progress.config(value=100))
            self.root.after(0, lambda: self.status_label.config(text="加速完成！GitHub访问已优化。"))
            self.root.after(0, lambda: self.btn_accelerate.config(state='normal'))

        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text=f"错误: {str(e)}"))
            self.root.after(0, lambda: self.btn_accelerate.config(state='normal'))
        finally:
            self.is_accelerating = False

    # ---------- 关闭（先恢复hosts再退出，带进度条） ----------
    def on_close(self):
        if self.is_closing:
            return
        self.is_closing = True
        self.btn_accelerate.config(state='disabled')
        self.btn_close.config(state='disabled')
        self.progress['value'] = 0
        self.status_label.config(text="正在恢复hosts，请稍候...")
        self.root.update()
        threading.Thread(target=self.do_close, daemon=True).start()

    def do_close(self):
        """分步骤恢复hosts并更新进度条，全部完成后退出"""
        steps = [
            ("正在读取hosts文件...", 15),
            ("正在移除加速条目...", 45),
            ("正在写回hosts...", 70),
            ("正在刷新DNS缓存...", 90),
        ]
        try:
            for text, value in steps:
                self.root.after(0, lambda t=text, v=value: (
                    self.status_label.config(text=t),
                    self.progress.config(value=v),
                    self.root.update(),
                ))
                time.sleep(0.35)

            restore_hosts()

            self.root.after(0, lambda: (
                self.status_label.config(text="hosts已恢复，正在退出..."),
                self.progress.config(value=100),
                self.root.update(),
            ))
            time.sleep(0.4)
        except Exception as e:
            self.root.after(0, lambda: self.status_label.config(text=f"恢复出错: {str(e)}，仍将继续退出"))
        finally:
            self.root.after(0, self.root.destroy)


def apply_hosts(ip_map, progress_callback=None):
    """应用hosts修改，带进度回调"""
    content = read_hosts()
    filtered = strip_github_block(content)

    new_entries = [GITHUB_HEADER]
    total = len(ip_map)
    for i, (domain, ips) in enumerate(ip_map.items()):
        for ip in ips:
            new_entries.append(f"{ip} {domain}")
        if progress_callback:
            progress_callback((i + 1) / total)

    new_entries.append(GITHUB_FOOTER)

    new_content = filtered.rstrip('\n') + '\n' + '\n'.join(new_entries) + '\n'
    write_hosts(new_content)
    subprocess.run(['ipconfig', '/flushdns'], capture_output=True)


def main():
    # 检查管理员权限
    if not is_admin():
        # 自我提升权限（以管理员身份重新运行自身）
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, None, None, 1
        )
        sys.exit(0)

    # 启动时检测：备份文件存在说明上次使用后没有正常关闭（未恢复hosts）
    if os.path.exists(BACKUP_PATH):
        root = tk.Tk()
        root.withdraw()
        answer = tk.messagebox.askyesno(
            "GitHub加速工具",
            "检测到上次使用后没有正常关闭，hosts 仍处于加速状态。\n\n"
            "是否立即恢复 hosts？\n"
            "（选「否」则保持加速状态，稍后点关闭按钮可恢复）"
        )
        root.destroy()
        if answer:
            restore_hosts()

    root = tk.Tk()
    app = GitHubAcceleratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
