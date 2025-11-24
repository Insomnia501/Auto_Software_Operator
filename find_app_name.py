#!/usr/bin/env python3
"""
查找macOS应用名称的辅助工具
用于小众软件或不确定应用名称的情况
"""

import sys
import subprocess
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def get_all_apps():
    """获取所有运行中的应用"""
    try:
        script = 'tell application "System Events" to get name of every application process whose background only is false'
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            # AppleScript返回格式："App1, App2, App3"
            apps = result.stdout.strip().split(', ')
            return apps
        return []

    except Exception as e:
        print(f"错误: {e}")
        return []


def get_current_app():
    """获取当前活动应用"""
    try:
        script = 'tell application "System Events" to get name of first application process whose frontmost is true'
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            return result.stdout.strip()
        return None

    except Exception as e:
        print(f"错误: {e}")
        return None


def test_app_name(app_name):
    """测试应用名称是否能激活"""
    try:
        script = f'tell application "{app_name}" to activate'
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=5
        )

        return result.returncode == 0

    except Exception as e:
        return False


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║         macOS应用名称查找工具                                  ║
╚══════════════════════════════════════════════════════════════╝

此工具帮助您找到小众软件的正确应用名称

""")

    print("=" * 60)
    print("方法1: 列出所有前台应用")
    print("=" * 60)

    apps = get_all_apps()
    if apps:
        print(f"\n找到 {len(apps)} 个前台应用：\n")
        for i, app in enumerate(apps, 1):
            print(f"  {i}. {app}")
    else:
        print("无法获取应用列表")

    print("\n" + "=" * 60)
    print("方法2: 检测当前活动应用")
    print("=" * 60)
    print("\n请切换到目标应用，然后按Enter...")
    input()

    print("检测中...")
    time.sleep(1)

    current = get_current_app()
    if current:
        print(f"\n✓ 当前活动应用: {current}")
        print(f"\n使用此应用的命令：")
        print(f'  python main.py --app "{current}"')

        # 测试是否能激活
        print(f"\n测试激活功能...")
        if test_app_name(current):
            print(f"✓ 应用名称有效，可以使用！")
        else:
            print(f"✗ 无法激活此应用，可能需要检查权限")

    else:
        print("✗ 无法检测到当前应用")

    print("\n" + "=" * 60)
    print("方法3: 手动测试应用名称")
    print("=" * 60)

    while True:
        app_name = input("\n输入应用名称测试（直接回车退出）: ").strip()
        if not app_name:
            break

        print(f"测试激活 '{app_name}'...")
        if test_app_name(app_name):
            print(f"✓ 成功！应用名称正确")
            print(f"\n使用命令：")
            print(f'  python main.py --app "{app_name}"')
        else:
            print(f"✗ 失败。可能原因：")
            print(f"  - 应用名称不正确")
            print(f"  - 应用未打开")
            print(f"  - 大小写不匹配")

    print("\n" + "=" * 60)
    print("完成！")
    print("=" * 60)
    print("\n提示：如果仍然找不到应用名称，使用自动检测模式：")
    print("  python main.py --auto-detect")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n已取消")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
