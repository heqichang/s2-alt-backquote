import win32gui
import win32con
import win32api
import win32process
import keyboard
import sys
import time
import argparse


EXCLUDED_TITLES = [
    "Program Manager",
    "Microsoft Text Input Application",
    "Start",
    "Windows Shell Experience Host",
    "Task Switching",
]


def is_valid_window(hwnd):
    if not win32gui.IsWindowVisible(hwnd):
        return False
    if not win32gui.IsWindowEnabled(hwnd):
        return False
    if win32gui.GetWindow(hwnd, win32con.GW_OWNER) != 0:
        return False
    
    title = win32gui.GetWindowText(hwnd)
    if not title:
        return False
    
    for excluded in EXCLUDED_TITLES:
        if title == excluded:
            return False
    
    ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
    if ex_style & win32con.WS_EX_TOOLWINDOW:
        return False
    
    if not is_alt_tab_window(hwnd):
        return False
    
    return True


def is_alt_tab_window(hwnd):
    try:
        if win32gui.IsWindowVisible(hwnd) == 0:
            return False
        
        ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
        
        if ex_style & win32con.WS_EX_APPWINDOW:
            return True
        
        if ex_style & win32con.WS_EX_TOOLWINDOW:
            return False
        
        if win32gui.GetWindow(hwnd, win32con.GW_OWNER) != 0:
            return False
        
        if win32gui.GetWindowTextLength(hwnd) == 0:
            return False
        
        style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
        if not (style & win32con.WS_CAPTION):
            return False
        
        return True
    except:
        return False


def get_process_id(hwnd):
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    return pid


def get_foreground_window():
    return win32gui.GetForegroundWindow()


def get_app_windows(pid):
    windows = []
    
    def callback(hwnd, _):
        if is_valid_window(hwnd) and get_process_id(hwnd) == pid:
            windows.append(hwnd)
        return True
    
    win32gui.EnumWindows(callback, None)
    return windows


def switch_to_window(hwnd):
    try:
        foreground_thread, _ = win32process.GetWindowThreadProcessId(
            win32gui.GetForegroundWindow()
        )
        target_thread, _ = win32process.GetWindowThreadProcessId(hwnd)
        
        if foreground_thread != target_thread:
            win32process.AttachThreadInput(foreground_thread, target_thread, True)
        
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        else:
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        
        win32gui.SetForegroundWindow(hwnd)
        win32gui.BringWindowToTop(hwnd)
        
        if foreground_thread != target_thread:
            win32process.AttachThreadInput(foreground_thread, target_thread, False)
            
    except Exception as e:
        print(f"切换窗口失败: {e}")


def switch_next_window(verbose=False):
    foreground_hwnd = get_foreground_window()
    if not foreground_hwnd:
        return
    
    pid = get_process_id(foreground_hwnd)
    windows = get_app_windows(pid)
    
    if len(windows) <= 1:
        if verbose:
            print("当前应用只有一个窗口，无需切换")
        return
    
    try:
        current_index = windows.index(foreground_hwnd)
    except ValueError:
        current_index = 0
    
    next_index = (current_index + 1) % len(windows)
    next_hwnd = windows[next_index]
    
    if verbose:
        next_title = win32gui.GetWindowText(next_hwnd)
        print(f"切换到: {next_title}")
    
    switch_to_window(next_hwnd)


def switch_prev_window(verbose=False):
    foreground_hwnd = get_foreground_window()
    if not foreground_hwnd:
        return
    
    pid = get_process_id(foreground_hwnd)
    windows = get_app_windows(pid)
    
    if len(windows) <= 1:
        if verbose:
            print("当前应用只有一个窗口，无需切换")
        return
    
    try:
        current_index = windows.index(foreground_hwnd)
    except ValueError:
        current_index = 0
    
    prev_index = (current_index - 1) % len(windows)
    prev_hwnd = windows[prev_index]
    
    if verbose:
        prev_title = win32gui.GetWindowText(prev_hwnd)
        print(f"切换到: {prev_title}")
    
    switch_to_window(prev_hwnd)


def list_windows():
    windows = []
    
    def callback(hwnd, _):
        if is_valid_window(hwnd):
            pid = get_process_id(hwnd)
            title = win32gui.GetWindowText(hwnd)
            windows.append((hwnd, pid, title))
        return True
    
    win32gui.EnumWindows(callback, None)
    return windows


def list_app_windows():
    all_windows = list_windows()
    from collections import defaultdict
    by_pid = defaultdict(list)
    
    for hwnd, pid, title in all_windows:
        by_pid[pid].append((hwnd, title))
    
    print("所有运行中的应用窗口：")
    print("=" * 80)
    
    for pid, wins in sorted(by_pid.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"\nPID: {pid} ({len(wins)} 个窗口)")
        for hwnd, title in wins:
            print(f"  - {title}")
    
    print("\n" + "=" * 80)


def main():
    parser = argparse.ArgumentParser(
        description="Alt+` 窗口切换工具 - 在同一应用的不同窗口间切换"
    )
    parser.add_argument(
        "--list", "-l", 
        action="store_true",
        help="列出所有应用的窗口，然后退出"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出"
    )
    parser.add_argument(
        "--next-key",
        default="alt+`",
        help="下一个窗口的快捷键 (默认: alt+`)"
    )
    parser.add_argument(
        "--prev-key",
        default="alt+shift+`",
        help="上一个窗口的快捷键 (默认: alt+shift+`)"
    )
    
    args = parser.parse_args()
    
    if args.list:
        list_app_windows()
        return
    
    print("Alt+` 窗口切换工具已启动")
    print(f"按 {args.next_key} 切换到下一个同应用窗口")
    print(f"按 {args.prev_key} 切换到上一个同应用窗口")
    print("按 Ctrl + C 退出")
    print()
    
    try:
        keyboard.add_hotkey(
            args.next_key, 
            lambda: switch_next_window(verbose=args.verbose)
        )
        keyboard.add_hotkey(
            args.prev_key, 
            lambda: switch_prev_window(verbose=args.verbose)
        )
    except Exception as e:
        print(f"注册快捷键失败: {e}")
        print("请尝试以管理员身份运行")
        sys.exit(1)
    
    print("快捷键注册成功，正在运行...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n程序已退出")


if __name__ == "__main__":
    main()
