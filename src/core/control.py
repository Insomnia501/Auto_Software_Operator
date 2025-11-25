"""
鼠标和键盘控制模块
使用pyautogui进行UI操作
"""

import pyautogui
import time
from typing import Optional, Tuple


class UIControl:
    """UI自动化控制器"""

    def __init__(self, click_duration: float = 0.1, mouse_speed: float = 0.3):
        """
        初始化控制器

        Args:
            click_duration: 点击持续时间（秒）
            mouse_speed: 鼠标移动速度（秒），0表示瞬移
        """
        self.click_duration = click_duration
        self.mouse_speed = mouse_speed

        # 禁用安全机制
        pyautogui.FAILSAFE = False

    def click(self, x: int, y: int, button: str = 'left', clicks: int = 1,
              is_global_coords: bool = True, window_offset: Optional[Tuple[int, int]] = None) -> None:
        """
        点击指定坐标

        Args:
            x: x坐标
            y: y坐标
            button: 鼠标按钮 ('left', 'right', 'middle')
            clicks: 点击次数（1=单击，2=双击）
            is_global_coords: 坐标是否为屏幕全局坐标（True表示全局，False表示窗口相对）
            window_offset: 窗口位置 (window_x, window_y)，用于相对坐标转换
        """
        actual_x = x
        actual_y = y

        # 如果是窗口相对坐标，需要转换为屏幕全局坐标
        if not is_global_coords:
            if window_offset:
                window_x, window_y = window_offset
                actual_x = window_x + x
                actual_y = window_y + y
                print(f"[Control] 坐标转换: 相对坐标({x}, {y}) + 窗口偏移({window_x}, {window_y}) = 全局坐标({actual_x}, {actual_y})")
            else:
                print(f"[Control] 警告: 未提供窗口位置，使用原始坐标({x}, {y})")
                actual_x = x
                actual_y = y

        print(f"[Control] 点击坐标 ({actual_x}, {actual_y}), 按钮={button}, 次数={clicks}")

        # 移动到目标位置
        pyautogui.moveTo(actual_x, actual_y, duration=self.mouse_speed)

        # 点击
        pyautogui.click(actual_x, actual_y, clicks=clicks, button=button, duration=self.click_duration)

    def double_click(self, x: int, y: int, is_global_coords: bool = True,
                     window_offset: Optional[Tuple[int, int]] = None) -> None:
        """
        双击指定坐标

        Args:
            x: x坐标
            y: y坐标
            is_global_coords: 坐标是否为屏幕全局坐标
            window_offset: 窗口位置，用于坐标转换
        """
        self.click(x, y, clicks=2, is_global_coords=is_global_coords, window_offset=window_offset)

    def right_click(self, x: int, y: int, is_global_coords: bool = True,
                    window_offset: Optional[Tuple[int, int]] = None) -> None:
        """
        右键点击指定坐标

        Args:
            x: x坐标
            y: y坐标
            is_global_coords: 坐标是否为屏幕全局坐标
            window_offset: 窗口位置，用于坐标转换
        """
        self.click(x, y, button='right', is_global_coords=is_global_coords, window_offset=window_offset)

    def move_to(self, x: int, y: int) -> None:
        """
        移动鼠标到指定坐标（不点击）

        Args:
            x: x坐标
            y: y坐标
        """
        print(f"[Control] 移动鼠标到 ({x}, {y})")
        pyautogui.moveTo(x, y, duration=self.mouse_speed)

    def type_text(self, text: str, interval: float = 0.05) -> None:
        """
        输入文本

        Args:
            text: 要输入的文本
            interval: 每个字符之间的间隔（秒）
        """
        print(f"[Control] 输入文本: {text}")
        pyautogui.typewrite(text, interval=interval)

    def press_key(self, key: str) -> None:
        """
        按下键盘按键

        Args:
            key: 按键名称（如'enter', 'escape', 'tab'等）
        """
        print(f"[Control] 按下按键: {key}")
        pyautogui.press(key)

    def hotkey(self, *keys: str) -> None:
        """
        按下组合键

        Args:
            keys: 按键序列（如'ctrl', 'c'表示Ctrl+C）
        """
        print(f"[Control] 按下组合键: {'+'.join(keys)}")
        pyautogui.hotkey(*keys)

    def wait(self, seconds: float) -> None:
        """
        等待指定时间

        Args:
            seconds: 等待时间（秒）
        """
        print(f"[Control] 等待 {seconds} 秒")
        time.sleep(seconds)

    def get_mouse_position(self) -> tuple:
        """
        获取当前鼠标位置

        Returns:
            (x, y) 坐标
        """
        pos = pyautogui.position()
        return pos.x, pos.y

    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None) -> None:
        """
        滚动鼠标滚轮

        Args:
            clicks: 滚动量（正数向上，负数向下）
            x: 可选的x坐标（在指定位置滚动）
            y: 可选的y坐标（在指定位置滚动）
        """
        if x is not None and y is not None:
            pyautogui.moveTo(x, y, duration=self.mouse_speed)
            print(f"[Control] 在 ({x}, {y}) 处滚动 {clicks}")
        else:
            print(f"[Control] 滚动 {clicks}")

        pyautogui.scroll(clicks)


if __name__ == "__main__":
    # 测试控制功能
    control = UIControl()

    # 获取当前鼠标位置
    x, y = control.get_mouse_position()
    print(f"当前鼠标位置: ({x}, {y})")

    # 测试移动（移动到屏幕中心）
    print("\n测试移动鼠标...")
    screen_width, screen_height = pyautogui.size()
    center_x, center_y = screen_width // 2, screen_height // 2
    control.move_to(center_x, center_y)

    # 等待
    control.wait(1)

    print("\n控制模块测试完成！")
    print("注意：实际点击测试已跳过，避免误操作")
