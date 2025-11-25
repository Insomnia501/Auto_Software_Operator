"""
探索引擎主循环
整合所有模块，实现UI自动探索
"""

import sys
import time
from pathlib import Path
from typing import Optional, Dict, List

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.core.capture import ScreenCapture
from src.core.control import UIControl
from src.core.claude_bridge import ClaudeCodeBridge
from src.core.initial_prompt import SYSTEM_PROMPT, INITIAL_REPORT_TEMPLATE
from src.exploration.state_machine import StateMachine


class ExplorationEngine:
    """探索引擎"""

    def __init__(self,
                 max_iterations: int = 100,
                 wait_after_click: float = 1.5,
                 output_dir: str = "output",
                 target_app: Optional[str] = None,
                 activation_wait: float = 2.0):
        """
        初始化探索引擎

        Args:
            max_iterations: 最大探索步数
            wait_after_click: 点击后等待时间（秒）
            output_dir: 输出目录
            target_app: 目标应用名称（macOS专用，如"Calculator"、"TextEdit"）
            activation_wait: 激活应用后的等待时间（秒）
        """
        self.max_iterations = max_iterations
        self.wait_after_click = wait_after_click
        self.target_app = target_app
        self.activation_wait = activation_wait

        # 初始化各个模块
        self.capture = ScreenCapture(
            output_dir=f"{output_dir}/screenshots",
            target_app=target_app,
            activation_wait=activation_wait
        )
        self.control = UIControl()
        self.bridge = ClaudeCodeBridge(base_dir=output_dir)
        self.state_machine = StateMachine(state_file=f"{output_dir}/state/state_graph.json")

        # 探索状态
        self.iteration = 0
        self.is_running = False

        # 窗口位置缓存（用于坐标转换）
        self.window_offset = None

    def start(self, initial_wait: float = 2.0) -> None:
        """
        开始探索

        Args:
            initial_wait: 启动前等待时间（秒），给用户时间切换到目标应用
        """
        print("=" * 60)
        print("UI自动化探索引擎启动")
        print("=" * 60)

        # 清理上次运行的结果
        self._clean_previous_results()

        print(f"最大迭代次数: {self.max_iterations}")
        print(f"点击后等待时间: {self.wait_after_click}秒")
        print(f"\n请确保目标应用程序已经打开...")
        print(f"将在 {initial_wait} 秒后开始探索")
        print("=" * 60)

        time.sleep(initial_wait)

        # 获取并缓存窗口位置
        print("\n[初始化] 获取窗口位置...")
        bounds = self.capture.get_window_bounds()
        if bounds:
            window_x, window_y, window_w, window_h = bounds
            self.window_offset = (window_x, window_y)
            print(f"[初始化] 窗口位置: ({window_x}, {window_y}), 大小: {window_w}x{window_h}")
        else:
            print("[警告] 无法获取窗口位置，坐标转换可能失败")

        # 初始化最终报告文件
        print("\n[初始化] 初始化操作手册...")
        final_report_path = Path("output/documentation/final_report.md")
        final_report_path.parent.mkdir(parents=True, exist_ok=True)

        # 如果报告文件不存在，创建初始版本
        if not final_report_path.exists():
            with open(final_report_path, 'w', encoding='utf-8') as f:
                f.write(INITIAL_REPORT_TEMPLATE)
            print(f"[初始化] 已创建初始报告: {final_report_path}")
        else:
            print(f"[初始化] 报告文件已存在，将继续更新: {final_report_path}")

        self.is_running = True
        self._exploration_loop()

    def _clean_previous_results(self) -> None:
        """清理上次运行的结果"""
        import shutil
        from pathlib import Path

        print("[Cleanup] 清理上次运行的结果...")

        base_dir = Path("output")
        cleaned_count = 0

        # 清理screenshots目录
        screenshots_dir = base_dir / "screenshots"
        if screenshots_dir.exists():
            for file in screenshots_dir.iterdir():
                if file.name != ".gitkeep" and file.is_file():
                    file.unlink()
                    cleaned_count += 1

        # 清理communication目录
        comm_dir = base_dir / "communication"
        if comm_dir.exists():
            for file in comm_dir.iterdir():
                if file.name != ".gitkeep" and file.is_file():
                    file.unlink()
                    cleaned_count += 1

        # 清理state目录
        state_dir = base_dir / "state"
        if state_dir.exists():
            for file in state_dir.iterdir():
                if file.name != ".gitkeep" and file.is_file():
                    file.unlink()
                    cleaned_count += 1

        # 清理documentation目录
        doc_dir = base_dir / "documentation"
        if doc_dir.exists():
            for file in doc_dir.iterdir():
                if file.name != ".gitkeep" and file.is_file():
                    file.unlink()
                    cleaned_count += 1

        print(f"[Cleanup] 已清理 {cleaned_count} 个旧文件")
        print("=" * 60)

    def _exploration_loop(self) -> None:
        """主探索循环"""
        try:
            while self.is_running and self.iteration < self.max_iterations:
                self.iteration += 1
                print(f"\n{'=' * 60}")
                print(f"迭代 #{self.iteration}")
                print(f"{'=' * 60}")

                # 1. 截图
                print(f"\n[步骤1] 截取屏幕...")
                screenshot_path = self.capture.save_current_screenshot("current.png")

                # 2. 发送给Claude分析
                print(f"\n[步骤2] 发送给Claude Code分析...")
                context = self.state_machine.get_context()
                self.bridge.send_task(screenshot_path, context)

                # 3. 等待Claude响应
                print(f"\n[步骤3] 等待Claude响应...")
                try:
                    response = self.bridge.wait_for_response(timeout=300)
                except TimeoutError as e:
                    print(f"[错误] {e}")
                    print("请检查Claude Code是否正在运行并处理任务")
                    self._pause_for_user()
                    continue
                except Exception as e:
                    print(f"[错误] 解析响应失败: {e}")
                    self._pause_for_user()
                    continue

                # 4. 更新状态机
                print(f"\n[步骤4] 更新状态机...")
                current_state = self.state_machine.add_state(screenshot_path, response)

                # 5. 选择下一个动作
                print(f"\n[步骤5] 选择下一步动作...")
                action = self._select_action(response)

                if action is not None:
                    print(f"[步骤5] Claude建议的动作: {action['name']} at ({action['x']}, {action['y']}) - {action.get('description', '')}")

                if action is None:
                    print("[完成] 没有更多可探索的操作")
                    stats = self.state_machine.get_statistics()
                    print(f"\n探索统计:")
                    print(f"  - 访问状态: {stats['total_states']}")
                    print(f"  - 状态转换: {stats['total_transitions']}")
                    print(f"  - 探索操作: {stats['explored_actions']}")
                    break

                # 6. 执行动作前，确保应用在前台
                print(f"\n[步骤6前] 确保应用在前台...")
                self.capture.activate_target_app(verify=False)

                # 6. 执行动作
                print(f"\n[步骤6] 执行动作: {action['name']} at ({action['x']}, {action['y']})")
                # 使用窗口相对坐标，自动转换为全局坐标
                self.control.click(action['x'], action['y'], is_global_coords=False, window_offset=self.window_offset)

                # 7. 等待界面更新
                print(f"\n[步骤7] 等待 {self.wait_after_click} 秒...")
                time.sleep(self.wait_after_click)

                # 8. 截图新状态
                print(f"\n[步骤8] 截取新状态...")
                new_screenshot_path = self.capture.capture_full_screen()[1]

                # 9. 分析新状态
                print(f"\n[步骤9] 分析新状态...")
                self.bridge.send_task(new_screenshot_path, self.state_machine.get_context())
                try:
                    new_response = self.bridge.wait_for_response(timeout=300)
                except Exception as e:
                    print(f"[错误] 分析新状态失败: {e}")
                    continue

                new_state = self.state_machine.add_state(new_screenshot_path, new_response)

                # 10. 记录转换
                print(f"\n[步骤10] 记录状态转换...")
                self.state_machine.record_transition(current_state, action, new_state)

                # 11. 保存状态
                self.state_machine.save()

                # 显示进度
                stats = self.state_machine.get_statistics()
                print(f"\n当前进度:")
                print(f"  - 迭代: {self.iteration}/{self.max_iterations}")
                print(f"  - 状态: {stats['total_states']}")
                print(f"  - 转换: {stats['total_transitions']}")
                print(f"  - 已探索: {stats['explored_actions']} 个操作")

        except KeyboardInterrupt:
            print("\n\n[中断] 用户终止探索")
            self.stop()
        except Exception as e:
            print(f"\n[错误] 探索过程中发生异常: {e}")
            import traceback
            traceback.print_exc()
            self.stop()

    def _select_action(self, response: Dict) -> Optional[Dict]:
        """
        选择下一个要执行的动作

        Args:
            response: Claude的响应

        Returns:
            要执行的动作，如果没有则返回None
        """
        # 策略1: 优先使用Claude的建议
        suggested = self.bridge.get_suggested_action(response)
        if suggested:
            # 检查是否已探索
            action_key = (self.state_machine.current_state_id, suggested.get("name", ""))
            if action_key not in self.state_machine.explored_actions:
                print(f"  采用Claude建议: {suggested['name']}")
                return suggested
            else:
                print(f"  Claude建议的操作已探索过: {suggested['name']}")

        # 策略2: 获取未探索的操作
        unvisited = self.state_machine.get_unvisited_actions()
        if unvisited:
            action = unvisited[0]
            print(f"  选择未探索操作: {action['name']}")
            return action

        # 策略3: 没有未探索的操作
        return None

    def _pause_for_user(self) -> None:
        """暂停并等待用户确认"""
        print("\n按Enter继续，或Ctrl+C退出...")
        try:
            input()
        except KeyboardInterrupt:
            self.stop()

    def stop(self) -> None:
        """停止探索"""
        print("\n" + "=" * 60)
        print("停止探索引擎")
        print("=" * 60)

        self.is_running = False

        # 保存最终状态
        print("保存状态图...")
        self.state_machine.save()

        # 显示最终统计
        stats = self.state_machine.get_statistics()
        print(f"\n最终统计:")
        print(f"  - 总迭代: {self.iteration}")
        print(f"  - 访问状态: {stats['total_states']}")
        print(f"  - 状态转换: {stats['total_transitions']}")
        print(f"  - 探索操作: {stats['explored_actions']}")

        print("\n探索数据已保存到:")
        print(f"  - 状态图: {self.state_machine.state_file}")
        print(f"  - 截图: output/screenshots/")
        print(f"  - 文档: output/documentation/software_manual.md")
        print("=" * 60)


def main():
    """主函数"""
    # 创建并启动探索引擎
    engine = ExplorationEngine(
        max_iterations=50,
        wait_after_click=1.5
    )

    try:
        engine.start(initial_wait=3.0)
    except Exception as e:
        print(f"启动失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
