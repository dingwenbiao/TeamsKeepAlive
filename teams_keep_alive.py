import tkinter as tk
from tkinter import messagebox
import threading
import time
import pyautogui
from datetime import datetime
import platform

# Windows-specific imports for preventing sleep/screensaver
if platform.system() == "Windows":
    import ctypes
    from ctypes import wintypes
    SPI_GETSCREENSAVEACTIVE = 16
    SPI_SETSCREENSAVEACTIVE = 17
    ES_CONTINUOUS = 0x80000000
    ES_SYSTEM_REQUIRED = 0x00000001
    ES_DISPLAY_REQUIRED = 0x00000002

class TeamsKeepAliveApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Teams Keep-Alive")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        # 设置窗口图标和样式
        self.root.configure(bg="#f0f0f0")
        
        self.is_running = False
        self.thread = None
        self.interval = 30  # 默认30秒
        
        # 创建界面元素
        self.create_widgets()
        
    def create_widgets(self):
        """创建界面元素"""
        
        # 标题
        title_label = tk.Label(
            self.root, 
            text="Teams Keep-Alive",
            font=("Arial", 18, "bold"),
            bg="#f0f0f0",
            fg="#0078d4"
        )
        title_label.pack(pady=15)
        
        # 状态显示
        self.status_label = tk.Label(
            self.root,
            text="状态: 停止中",
            font=("Arial", 12),
            bg="#f0f0f0",
            fg="#d13438"
        )
        self.status_label.pack(pady=10)
        
        # 时间戳显示
        self.time_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 10),
            bg="#f0f0f0",
            fg="#666666"
        )
        self.time_label.pack(pady=5)
        
        # 间隔设置框
        interval_frame = tk.Frame(self.root, bg="#f0f0f0")
        interval_frame.pack(pady=15)
        
        interval_label = tk.Label(
            interval_frame,
            text="活动间隔(秒):",
            font=("Arial", 10),
            bg="#f0f0f0"
        )
        interval_label.pack(side=tk.LEFT, padx=5)
        
        self.interval_spinbox = tk.Spinbox(
            interval_frame,
            from_=10,
            to=300,
            width=8,
            font=("Arial", 10)
        )
        self.interval_spinbox.delete(0, tk.END)
        self.interval_spinbox.insert(0, "30")
        self.interval_spinbox.pack(side=tk.LEFT, padx=5)
        
        # 按钮框架
        button_frame = tk.Frame(self.root, bg="#f0f0f0")
        button_frame.pack(pady=20)
        
        # 启动按钮
        self.start_btn = tk.Button(
            button_frame,
            text="启动",
            command=self.start_keep_alive,
            width=15,
            height=2,
            font=("Arial", 11, "bold"),
            bg="#0078d4",
            fg="white",
            cursor="hand2"
        )
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        # 停止按钮
        self.stop_btn = tk.Button(
            button_frame,
            text="停止",
            command=self.stop_keep_alive,
            width=15,
            height=2,
            font=("Arial", 11, "bold"),
            bg="#d13438",
            fg="white",
            cursor="hand2",
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        # 提示文本
        info_text = tk.Label(
            self.root,
            text="⚠ 提示：程序运行时会定期模拟\n用户活动（移动鼠标）来保持\nTeams处于Active状态",
            font=("Arial", 9),
            bg="#f0f0f0",
            fg="#666666",
            justify=tk.LEFT
        )
        info_text.pack(pady=10)
        
    def start_keep_alive(self):
        """启动保活"""
        try:
            self.interval = int(self.interval_spinbox.get())
            if self.interval < 10 or self.interval > 300:
                messagebox.showerror("错误", "间隔时间必须在10-300秒之间")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
            return
        
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.interval_spinbox.config(state=tk.DISABLED)
        
        self.status_label.config(text="状态: 运行中", fg="#107c10")
        
        # 启动后台线程
        self.thread = threading.Thread(target=self.keep_alive_loop, daemon=True)
        self.thread.start()
        # Windows: prevent system sleep / display off and disable screensaver for current user
        if platform.system() == "Windows":
            try:
                # prevent sleep/display off
                ctypes.windll.kernel32.SetThreadExecutionState(
                    ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
                )
                # store current screensaver state and disable it
                self._prev_screensaver = wintypes.BOOL()
                ctypes.windll.user32.SystemParametersInfoW(SPI_GETSCREENSAVEACTIVE, 0, ctypes.byref(self._prev_screensaver), 0)
                ctypes.windll.user32.SystemParametersInfoW(SPI_SETSCREENSAVEACTIVE, 0, None, 0)
            except Exception:
                pass
        
        messagebox.showinfo("成功", f"已启动！将每{self.interval}秒模拟一次用户活动")
    
    def stop_keep_alive(self):
        """停止保活"""
        self.is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.interval_spinbox.config(state=tk.NORMAL)
        
        self.status_label.config(text="状态: 停止中", fg="#d13438")
        self.time_label.config(text="")
        
        messagebox.showinfo("成功", "已停止保活")
        # Windows: restore sleep/screensaver settings
        if platform.system() == "Windows":
            try:
                ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
                if hasattr(self, "_prev_screensaver"):
                    val = 1 if self._prev_screensaver.value else 0
                    ctypes.windll.user32.SystemParametersInfoW(SPI_SETSCREENSAVEACTIVE, val, None, 0)
            except Exception:
                pass
    
    def keep_alive_loop(self):
        """保活循环"""
        while self.is_running:
            try:
                # 获取当前鼠标位置
                current_x, current_y = pyautogui.position()
                
                # 移动鼠标1像素然后移回（不影响用户使用）
                pyautogui.moveTo(current_x + 1, current_y + 1, duration=0.1)
                pyautogui.moveTo(current_x, current_y, duration=0.1)
                
                # 更新时间戳
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.time_label.config(text=f"最后活动: {current_time}")
                # Windows: refresh execution state to prevent sleep/display off while running
                if platform.system() == "Windows":
                    try:
                        ctypes.windll.kernel32.SetThreadExecutionState(
                            ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
                        )
                    except Exception:
                        pass
                
                # 等待指定的间隔时间
                time.sleep(self.interval)
            except Exception as e:
                print(f"错误: {e}")
                break

def main():
    root = tk.Tk()
    app = TeamsKeepAliveApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
