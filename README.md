# GitHub加速工具

一键探测 GitHub 各域名地址并修改 hosts 加速访问，关闭时自动恢复 hosts。Windows 桌面小工具，带图标，单文件 exe。

## 功能

- 一键探测 21 个 GitHub 相关域名，对每个候选 IP 做 TCP 连接测速（延迟越低越快），自动选取最快 IP
- 扫描结果实时显示在界面下方：域名、选中 IP、延迟（ms），并在底部汇总显示最快的域名和速度
- 修改 `C:\Windows\System32\drivers\etc\hosts`，仅写入最快 IP（不再写入多个候选 IP）
- 修改过程带进度条
- 关闭时（点关闭按钮或右上角 X）先恢复 hosts 原样、刷新 DNS，带进度条，确认恢复完成才退出
- 修改前自动备份原始 hosts
- 启动时检测上次未正常关闭的情况，弹窗询问是否立即恢复 hosts

## 使用方法

1. 双击 `GitHub加速工具.exe`
2. 首次运行弹 UAC 授权（修改 hosts 需要管理员权限）
3. 点击「一键加速」
4. 用完后点击「关闭」或右上角 X，等待进度条走完再关窗口

## 源码结构

```
github_accelerator.py   主程序（tkinter 单文件 GUI）
generate_icon.py       图标生成脚本（Pillow 绘制）
icon.ico               程序图标
```

打包方式（Windows）：

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --icon=icon.ico --name="GitHub加速工具" github_accelerator.py
```

## 注意

- 程序需要管理员权限运行
- hosts 修改仅对本机生效
- 请从官方渠道获取本项目

> AI生成
