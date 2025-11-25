"""
Claude Code通信桥接器
负责与Claude Code会话进行文件系统通信
"""

import os
import time
import re
from pathlib import Path
from typing import Dict, List, Optional


class ClaudeCodeBridge:
    """与Claude Code通信的桥接器"""

    def __init__(self, base_dir: str = "output"):
        self.base_dir = Path(base_dir)
        self.comm_dir = self.base_dir / "communication"
        self.task_file = self.comm_dir / "task.md"
        self.response_file = self.comm_dir / "response.md"
        self.ready_flag = self.comm_dir / "ready.flag"
        self.task_counter = 0

        # 确保通信目录存在
        self.comm_dir.mkdir(parents=True, exist_ok=True)

    def send_task(self, screenshot_path: str, context: Dict) -> None:
        """
        发送任务给Claude Code

        Args:
            screenshot_path: 截图文件路径
            context: 当前上下文信息，包含已探索状态等
        """
        self.task_counter += 1

        # 清理之前的响应和标志
        if self.response_file.exists():
            self.response_file.unlink()
        if self.ready_flag.exists():
            self.ready_flag.unlink()

        # 构建任务描述
        task_content = f"""## 任务 #{self.task_counter}

**截图**: `{screenshot_path}`
**当前状态**: {context.get('current_state', '初始状态')}
**已探索操作**: {', '.join(context.get('explored_actions', []))}
**已访问状态数**: {context.get('visited_states', 0)}

请执行以下操作：

### 第一部分：界面分析
请分析截图并在 response.md 中返回：

1. **界面描述**: 简要描述当前界面的功能和布局
2. **可点击元素**: 列出所有可见的可点击元素，格式：`[元素名称](x坐标,y坐标) - 功能描述`
3. **建议操作**: 基于已探索的操作，建议下一步应该点击哪个元素（优先未探索的）

注意：坐标应该是元素中心点的像素坐标，原点(0,0)在屏幕左上角。

### 第二部分：报告更新
同时，请根据当前界面的新信息，更新 output/documentation/final_report.md 文件：

**更新内容应包括**：
1. 如果是首次分析此界面，添加该界面的详细说明（名称、功能、各板块说明）
2. 补充或完善该界面中各个可点击元素的作用和交互说明
3. 补充整个软件框架的理解（目前掌握的软件整体结构）
4. 如果发现新的操作流程，补充到报告中

**报告格式参考**：
- 从上到下包含：软件概述、框架结构、详细操作流程
- 每个界面都应该有清晰的说明
- 每个可点击元素都应该说明其作用和点击后的效果

【重要】你必须同时生成以下两个文件：
- response.md: 当前界面分析结果
- output/documentation/final_report.md: 累积的完整报告（逐步完善）
"""

        # 写入任务文件
        with open(self.task_file, 'w', encoding='utf-8') as f:
            f.write(task_content)

        print(f"[Bridge] 任务 #{self.task_counter} 已发送，等待Claude Code响应...")

    def wait_for_response(self, timeout: int = 300) -> Dict:
        """
        等待Claude Code的响应

        Args:
            timeout: 超时时间（秒）

        Returns:
            解析后的响应字典，包含description、elements、suggestion
        """
        start_time = time.time()

        # 等待ready标志
        while not self.ready_flag.exists():
            if time.time() - start_time > timeout:
                raise TimeoutError(f"等待Claude Code响应超时（{timeout}秒）")
            time.sleep(0.5)

        # 读取响应文件
        if not self.response_file.exists():
            raise FileNotFoundError("ready.flag存在但response.md不存在")

        with open(self.response_file, 'r', encoding='utf-8') as f:
            response_content = f.read()

        # 解析响应
        parsed = self._parse_response(response_content)

        print(f"[Bridge] 收到响应：发现 {len(parsed['elements'])} 个可点击元素")

        # 清理ready标志，准备下一轮
        self.ready_flag.unlink()

        return parsed

    def _parse_response(self, markdown_text: str) -> Dict:
        """
        解析Claude Code返回的Markdown响应

        格式示例：
        ## 分析结果 #1
        ### 界面描述
        这是主菜单界面...

        ### 可点击元素
        - [文件](50,20) - 文件操作
        - [编辑](120,20) - 编辑功能

        ### 建议操作
        点击[文件](50,20)探索文件功能
        """
        result = {
            "description": "",
            "elements": [],
            "suggestion": ""
        }

        # 提取界面描述（### 界面描述 到下一个###之间的内容）
        desc_match = re.search(r'### 界面描述\s*(.*?)\s*###', markdown_text, re.DOTALL)
        if desc_match:
            result["description"] = desc_match.group(1).strip()

        # 提取可点击元素 - 格式：[名称](x,y) - 描述
        # 匹配模式：可以是 - 或 * 开头的列表项
        element_pattern = r'[-*]\s*\[(.+?)\]\((\d+),\s*(\d+)\)\s*-?\s*(.*?)(?=\n[-*]|\n###|\n##|$)'
        elements = re.findall(element_pattern, markdown_text, re.DOTALL)

        for name, x, y, desc in elements:
            result["elements"].append({
                "name": name.strip(),
                "x": int(x),
                "y": int(y),
                "description": desc.strip()
            })

        # 提取建议操作（### 建议操作 之后的内容）
        sugg_match = re.search(r'### 建议操作\s*(.*?)(?=\n##|$)', markdown_text, re.DOTALL)
        if sugg_match:
            result["suggestion"] = sugg_match.group(1).strip()

        return result

    def get_suggested_action(self, response: Dict) -> Optional[Dict]:
        """
        从响应中提取建议的操作

        Args:
            response: parse_response返回的字典

        Returns:
            建议操作的元素字典，如果没有建议则返回None
        """
        suggestion = response.get("suggestion", "")

        # 尝试从建议文本中提取坐标
        coord_match = re.search(r'\[(.+?)\]\((\d+),\s*(\d+)\)', suggestion)
        if coord_match:
            name, x, y = coord_match.groups()
            # 在elements中查找对应元素
            for elem in response["elements"]:
                if elem["name"] == name.strip():
                    return elem
            # 如果找不到，直接返回坐标
            return {
                "name": name.strip(),
                "x": int(x),
                "y": int(y),
                "description": "建议操作"
            }

        return None


if __name__ == "__main__":
    # 测试代码
    bridge = ClaudeCodeBridge()

    # 模拟发送任务
    context = {
        "current_state": "主界面",
        "explored_actions": ["点击文件菜单"],
        "visited_states": 2
    }

    bridge.send_task("output/screenshots/test.png", context)

    # 测试解析功能
    test_response = """## 分析结果 #1

### 界面描述
这是一个文本编辑器的主界面，包含顶部菜单栏和工具栏。

### 可点击元素
- [文件菜单](50,20) - 文件相关操作
- [编辑菜单](120,20) - 编辑功能
- [视图菜单](190,20) - 视图设置
- [新建按钮](30,60) - 创建新文档

### 建议操作
建议点击[视图菜单](190,20)探索视图相关功能
"""

    parsed = bridge._parse_response(test_response)
    print("\n=== 解析测试 ===")
    print(f"描述: {parsed['description']}")
    print(f"元素数量: {len(parsed['elements'])}")
    for elem in parsed['elements']:
        print(f"  - {elem['name']} at ({elem['x']}, {elem['y']}): {elem['description']}")
    print(f"建议: {parsed['suggestion']}")

    suggested = bridge.get_suggested_action(parsed)
    if suggested:
        print(f"\n建议操作: 点击 {suggested['name']} at ({suggested['x']}, {suggested['y']})")
