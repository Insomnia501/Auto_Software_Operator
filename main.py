#!/usr/bin/env python3
"""
UI自动化探索Agent主程序
通过截图、LLM分析和自动点击来探索软件功能
"""

import sys
import argparse
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.exploration.explorer import ExplorationEngine


def main():
    parser = argparse.ArgumentParser(
        description="UI自动化探索Agent - 通过Claude Code分析界面并自动探索软件功能"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=50,
        help="最大探索步数（默认：50）"
    )

    parser.add_argument(
        "--wait",
        type=float,
        default=1.5,
        help="点击后等待时间（秒，默认：1.5）"
    )

    parser.add_argument(
        "--initial-wait",
        type=float,
        default=3.0,
        help="启动前等待时间（秒，默认：3.0），用于切换到目标应用"
    )

    parser.add_argument(
        "--app",
        type=str,
        default=None,
        help='目标应用名称（macOS专用），如"Calculator"、"TextEdit"、"System Settings"。指定后每次截图前会自动激活该应用'
    )

    parser.add_argument(
        "--auto-detect",
        action="store_true",
        help='macOS专用：自动检测当前活动应用并锁定。启动前请先切换到目标应用'
    )

    parser.add_argument(
        "--activation-wait",
        type=float,
        default=2.0,
        help='macOS专用：激活应用后的等待时间（秒，默认：2.0）。如果截图总是空白，可以增加此值'
    )

    args = parser.parse_args()

    print("""
╔══════════════════════════════════════════════════════════════╗
║         UI自动化探索Agent v1.0                                ║
║         基于Claude Code的智能软件探索工具                      ║
╚══════════════════════════════════════════════════════════════╝

使用说明:
1. 确保Claude Code已在另一个终端启动并准备接收任务
2. 打开要探索的目标应用程序
3. 本程序将自动截图、发送给Claude分析、执行点击
4. 探索过程中的截图和状态图将保存在output/目录

注意事项:
- 确保output/communication/目录存在
- Claude Code需要监听task.md并返回response.md
- 按Ctrl+C可随时停止探索

准备就绪后，程序将自动开始...
""")

    try:
        target_app = args.app

        # 自动检测模式
        if args.auto_detect and not target_app:
            from src.core.capture import ScreenCapture
            detector = ScreenCapture()

            print("\n🔍 自动检测模式")
            print("=" * 60)
            print(f"将在 {args.initial_wait} 秒后检测当前活动应用")
            print("请立即切换到目标应用窗口！")
            print("=" * 60)

            import time
            time.sleep(args.initial_wait)

            detected_app = detector.get_active_app_name()
            if detected_app:
                target_app = detected_app
                print(f"\n✓ 检测到应用: {target_app}")
                print(f"将使用此应用进行探索\n")
            else:
                print("\n✗ 无法检测到活动应用")
                print("请使用 --app 参数手动指定应用名称\n")
                return

        engine = ExplorationEngine(
            max_iterations=args.max_iterations,
            wait_after_click=args.wait,
            target_app=target_app,
            activation_wait=args.activation_wait
        )

        if target_app:
            print(f"\n目标应用: {target_app}")
            print("每次截图前会自动激活该应用窗口\n")

        engine.start(initial_wait=0 if args.auto_detect else args.initial_wait)

    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
