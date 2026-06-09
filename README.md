# alt-backquote

Windows 下的 Alt+` 窗口切换工具，类似 macOS 的 Cmd+` 功能，可以在同一个应用的不同窗口之间快速切换。

## 功能特点

- **Alt + `**：切换到同一应用的下一个窗口
- **Alt + Shift + `**：切换到同一应用的上一个窗口
- 支持自定义快捷键
- 自动过滤系统窗口和工具窗口
- 仅切换真正的应用程序窗口

## 安装

```bash
pip install -r requirements.txt
```

或

```bash
py -m pip install -r requirements.txt
```

## 使用方法

### 启动程序

双击 `run.bat` 或在命令行中运行：

```bash
py main.py
```

### 命令行选项

```bash
# 列出所有应用的窗口
py main.py --list
py main.py -l

# 显示详细输出
py main.py --verbose
py main.py -v

# 自定义快捷键
py main.py --next-key "alt+tab" --prev-key "alt+shift+tab"
```

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Alt + `` | 切换到同一应用的下一个窗口 |
| `Alt + Shift + `` | 切换到同一应用的上一个窗口 |
| `Ctrl + C` | 退出程序 |

## 注意事项

- 如果快捷键注册失败，请尝试以**管理员身份**运行
- 程序需要保持运行状态才能响应快捷键
- 仅切换可见的、有标题的主窗口，会排除工具窗口和系统窗口

## 工作原理

1. 监听全局快捷键 Alt+`
2. 获取当前活动窗口的进程 ID
3. 枚举所有属于同一进程的可见窗口
4. 按照 Z 顺序切换到下一个/上一个窗口
5. 使用 AttachThreadInput 确保 SetForegroundWindow 在跨进程切换时正常工作
