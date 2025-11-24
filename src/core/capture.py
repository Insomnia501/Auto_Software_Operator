"""
屏幕截图模块
使用pyautogui进行屏幕截图
"""

import pyautogui
import subprocess
import time
from PIL import Image
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple


class ScreenCapture:
    """屏幕截图管理器"""

    def __init__(self, output_dir: str = "output/screenshots", target_app: Optional[str] = None, activation_wait: float = 2.0):
        """
        初始化截图管理器

        Args:
            output_dir: 输出目录
            target_app: 目标应用名称（如"Calculator"、"TextEdit"），用于自动激活
            activation_wait: 激活应用后的等待时间（秒），默认2.0秒
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.target_app = target_app
        self.activation_wait = activation_wait

        # 禁用pyautogui的安全机制（移动到角落暂停）
        pyautogui.FAILSAFE = False

    def activate_target_app(self, verify: bool = True) -> bool:
        """
        激活目标应用窗口（仅macOS）

        Args:
            verify: 是否验证应用已成为前台应用

        Returns:
            是否成功激活
        """
        if not self.target_app:
            return False

        try:
            # 使用AppleScript激活应用
            script = f'tell application "{self.target_app}" to activate'
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                print(f"[Capture] 已激活应用: {self.target_app}")

                # 等待应用切换完成（使用配置的等待时间）
                print(f"[Capture] 等待 {self.activation_wait} 秒让窗口切换完成...")
                time.sleep(self.activation_wait)

                # 隐藏终端窗口，避免截图时被包含
                try:
                    hide_script = '''
                    tell application "System Events"
                        set visible of process "Terminal" to false
                    end tell
                    '''
                    subprocess.run(['osascript', '-e', hide_script],
                                 capture_output=True, timeout=2)
                    print(f"[Capture] 已隐藏终端窗口")
                    time.sleep(0.3)  # 等待隐藏动画完成
                except Exception as e:
                    # 隐藏失败不影响主流程
                    print(f"[Capture] 隐藏终端失败（不影响截图）: {e}")
                    pass

                # 验证应用是否真的成为了前台应用
                if verify:
                    current_app = self.get_active_app_name()
                    if current_app == self.target_app:
                        print(f"[Capture] ✓ 验证成功：{self.target_app} 已是前台应用")
                        return True
                    else:
                        print(f"[Capture] ⚠️ 验证失败：当前前台应用是 '{current_app}'，不是 '{self.target_app}'")
                        print(f"[Capture] 再等待 1 秒...")
                        time.sleep(1)
                        # 再次验证
                        current_app = self.get_active_app_name()
                        if current_app == self.target_app:
                            print(f"[Capture] ✓ 第二次验证成功")
                            return True
                        else:
                            print(f"[Capture] ✗ 应用未能切换到前台，可能需要手动操作")
                            return False

                return True
            else:
                print(f"[Capture] 警告：无法激活应用 {self.target_app}: {result.stderr}")
                return False

        except Exception as e:
            print(f"[Capture] 警告：激活应用失败: {e}")
            return False

    def get_active_app_name(self, timeout: float = 2.0) -> Optional[str]:
        """
        获取当前活动应用名称（仅macOS）

        Args:
            timeout: 命令超时时间（秒）

        Returns:
            应用名称或None
        """
        try:
            script = 'tell application "System Events" to get name of first application process whose frontmost is true'
            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            if result.returncode == 0:
                app_name = result.stdout.strip()
                return app_name
            return None

        except subprocess.TimeoutExpired:
            print(f"[Capture] 警告：获取活动应用超时（{timeout}秒）")
            return None
        except Exception as e:
            print(f"[Capture] 警告：获取活动应用失败: {e}")
            return None

    def get_window_bounds(self) -> Optional[Tuple[int, int, int, int]]:
        """
        获取目标应用窗口的位置和大小（macOS专用）

        Returns:
            (x, y, width, height) 或 None（如果获取失败）
        """
        if not self.target_app:
            return None

        try:
            # 简化的 AppleScript，分别获取 position 和 size
            # 使用单行脚本避免格式问题
            script = f'tell application "System Events" to tell process "{self.target_app}" to get position of window 1'

            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=3
            )

            if result.returncode != 0:
                print(f"[Capture] ⚠️ 无法获取窗口位置: {result.stderr.strip()}")
                return None

            # 解析 position: "x, y"
            position_str = result.stdout.strip()
            position_parts = position_str.split(',')
            if len(position_parts) != 2:
                print(f"[Capture] ⚠️ 位置格式错误: {position_str}")
                return None

            x, y = map(lambda s: int(s.strip()), position_parts)

            # 获取 size
            script = f'tell application "System Events" to tell process "{self.target_app}" to get size of window 1'

            result = subprocess.run(
                ['osascript', '-e', script],
                capture_output=True,
                text=True,
                timeout=3
            )

            if result.returncode != 0:
                print(f"[Capture] ⚠️ 无法获取窗口大小: {result.stderr.strip()}")
                return None

            # 解析 size: "width, height"
            size_str = result.stdout.strip()
            size_parts = size_str.split(',')
            if len(size_parts) != 2:
                print(f"[Capture] ⚠️ 大小格式错误: {size_str}")
                return None

            width, height = map(lambda s: int(s.strip()), size_parts)

            print(f"[Capture] 窗口位置: ({x}, {y}), 大小: {width}x{height}")
            return (x, y, width, height)

        except subprocess.TimeoutExpired:
            print(f"[Capture] ⚠️ 获取窗口信息超时")
            return None
        except Exception as e:
            print(f"[Capture] ⚠️ 获取窗口位置失败: {e}")
            return None

    def capture_full_screen(self, save_as: Optional[str] = None) -> Tuple[Image.Image, str]:
        """
        捕获截图（如果指定了目标应用，只截取应用窗口；否则截取全屏）

        Args:
            save_as: 保存的文件名，如果为None则使用时间戳

        Returns:
            (PIL Image对象, 保存的文件路径)
        """
        # 如果指定了目标应用，先激活它
        if self.target_app:
            self.activate_target_app()

            # 获取窗口位置
            bounds = self.get_window_bounds()

            if bounds:
                # 只截取窗口区域
                x, y, width, height = bounds
                screenshot = pyautogui.screenshot(region=(x, y, width, height))
                print(f"[Capture] 已截取窗口区域: {width}x{height}")
            else:
                # 获取失败，截取全屏
                screenshot = pyautogui.screenshot()
                print(f"[Capture] 已截取全屏")
        else:
            # 没有指定应用，截取全屏
            screenshot = pyautogui.screenshot()
            print(f"[Capture] 已截取全屏")

        # 生成文件名
        if save_as is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            save_as = f"screenshot_{timestamp}.png"

        # 保存路径
        save_path = self.output_dir / save_as

        # 保存
        screenshot.save(save_path)

        print(f"[Capture] 截图已保存: {save_path}")

        return screenshot, str(save_path)

    def capture_region(self, x: int, y: int, width: int, height: int,
                       save_as: Optional[str] = None) -> Tuple[Image.Image, str]:
        """
        捕获指定区域的截图

        Args:
            x: 左上角x坐标
            y: 左上角y坐标
            width: 宽度
            height: 高度
            save_as: 保存的文件名

        Returns:
            (PIL Image对象, 保存的文件路径)
        """
        # 截图指定区域
        screenshot = pyautogui.screenshot(region=(x, y, width, height))

        # 生成文件名
        if save_as is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            save_as = f"region_{timestamp}.png"

        # 保存路径
        save_path = self.output_dir / save_as

        # 保存
        screenshot.save(save_path)

        print(f"[Capture] 区域截图已保存: {save_path}")

        return screenshot, str(save_path)

    def get_screen_size(self) -> Tuple[int, int]:
        """
        获取屏幕尺寸

        Returns:
            (width, height)
        """
        size = pyautogui.size()
        return size.width, size.height

    def save_current_screenshot(self, filename: str = "current.png") -> str:
        """
        保存当前截图为固定文件名（用于与Claude Code通信）

        Args:
            filename: 文件名

        Returns:
            保存的文件路径
        """
        _, save_path = self.capture_full_screen(save_as=filename)
        return save_path


if __name__ == "__main__":
    # 测试截图功能
    capture = ScreenCapture()

    # 获取屏幕尺寸
    width, height = capture.get_screen_size()
    print(f"屏幕尺寸: {width} x {height}")

    # 全屏截图
    print("\n测试全屏截图...")
    img, path = capture.capture_full_screen()
    print(f"图像尺寸: {img.size}")

    # 保存为current.png
    print("\n测试保存current.png...")
    current_path = capture.save_current_screenshot()
    print(f"当前截图路径: {current_path}")

    print("\n截图模块测试完成！")
