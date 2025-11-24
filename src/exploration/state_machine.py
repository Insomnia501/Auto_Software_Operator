"""
状态机模块
使用networkx管理UI探索的状态图
"""

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import networkx as nx
from PIL import Image


@dataclass
class UIState:
    """UI状态节点"""
    state_id: str
    screenshot_path: str
    description: str
    elements: List[Dict]  # 可点击元素列表
    timestamp: str
    visited: bool = False


@dataclass
class StateTransition:
    """状态转换（边）"""
    from_state: str
    to_state: str
    action: Dict  # 执行的动作（元素信息）
    timestamp: str


class StateMachine:
    """状态机管理器"""

    def __init__(self, state_file: str = "output/state/state_graph.json"):
        self.state_file = Path(state_file)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

        # 创建有向图
        self.graph = nx.DiGraph()

        # 状态ID到状态对象的映射
        self.states: Dict[str, UIState] = {}

        # 当前状态ID
        self.current_state_id: Optional[str] = None

        # 已探索的动作（from_state_id, action_name）
        self.explored_actions: Set[Tuple[str, str]] = set()

        # 加载已有状态图（如果存在）
        self.load()

    def _compute_state_id(self, screenshot_path: str, description: str) -> str:
        """
        计算状态ID（基于截图哈希和描述）

        Args:
            screenshot_path: 截图路径
            description: 界面描述

        Returns:
            状态ID
        """
        # 读取图片并计算哈希（用于识别相似界面）
        try:
            with Image.open(screenshot_path) as img:
                # 缩小图片加快哈希计算
                img_resized = img.resize((100, 100))
                img_bytes = img_resized.tobytes()
                img_hash = hashlib.md5(img_bytes).hexdigest()[:8]
        except Exception as e:
            print(f"[StateMachine] 警告：无法读取图片 {screenshot_path}: {e}")
            img_hash = "unknown"

        # 结合描述的哈希
        desc_hash = hashlib.md5(description.encode()).hexdigest()[:8]

        return f"state_{img_hash}_{desc_hash}"

    def add_state(self, screenshot_path: str, analysis: Dict) -> str:
        """
        添加新状态

        Args:
            screenshot_path: 截图路径
            analysis: Claude分析结果（包含description、elements等）

        Returns:
            状态ID
        """
        description = analysis.get("description", "未知界面")
        elements = analysis.get("elements", [])

        # 计算状态ID
        state_id = self._compute_state_id(screenshot_path, description)

        # 检查状态是否已存在
        if state_id in self.states:
            print(f"[StateMachine] 状态 {state_id} 已存在，标记为已访问")
            self.states[state_id].visited = True
            self.current_state_id = state_id
            return state_id

        # 创建新状态
        state = UIState(
            state_id=state_id,
            screenshot_path=screenshot_path,
            description=description,
            elements=elements,
            timestamp=datetime.now().isoformat(),
            visited=True
        )

        # 添加到字典和图中
        self.states[state_id] = state
        self.graph.add_node(state_id, **asdict(state))

        self.current_state_id = state_id

        print(f"[StateMachine] 添加新状态: {state_id}")
        print(f"  描述: {description}")
        print(f"  可点击元素: {len(elements)} 个")

        return state_id

    def record_transition(self, from_state_id: str, action: Dict, to_state_id: str) -> None:
        """
        记录状态转换

        Args:
            from_state_id: 起始状态ID
            action: 执行的动作
            to_state_id: 目标状态ID
        """
        transition = StateTransition(
            from_state=from_state_id,
            to_state=to_state_id,
            action=action,
            timestamp=datetime.now().isoformat()
        )

        # 添加边到图中
        self.graph.add_edge(
            from_state_id,
            to_state_id,
            **asdict(transition)
        )

        # 记录已探索的动作
        action_key = (from_state_id, action.get("name", ""))
        self.explored_actions.add(action_key)

        print(f"[StateMachine] 记录转换: {from_state_id} --[{action.get('name')}]--> {to_state_id}")

    def get_unvisited_actions(self, state_id: Optional[str] = None) -> List[Dict]:
        """
        获取未探索的动作

        Args:
            state_id: 指定状态ID，如果为None则使用当前状态

        Returns:
            未探索的元素列表
        """
        if state_id is None:
            state_id = self.current_state_id

        if state_id is None or state_id not in self.states:
            return []

        state = self.states[state_id]
        unvisited = []

        for element in state.elements:
            action_key = (state_id, element.get("name", ""))
            if action_key not in self.explored_actions:
                unvisited.append(element)

        return unvisited

    def get_context(self) -> Dict:
        """
        获取当前上下文信息（用于与Claude通信）

        Returns:
            包含当前状态、已探索操作等信息的字典
        """
        if self.current_state_id is None:
            return {
                "current_state": "初始状态",
                "explored_actions": [],
                "visited_states": 0
            }

        current_state = self.states.get(self.current_state_id)
        if current_state is None:
            return {
                "current_state": "未知状态",
                "explored_actions": [],
                "visited_states": len(self.states)
            }

        # 获取当前状态的已探索动作
        explored = [action_name for (state_id, action_name) in self.explored_actions
                    if state_id == self.current_state_id]

        return {
            "current_state": current_state.description,
            "explored_actions": explored,
            "visited_states": len(self.states)
        }

    def save(self) -> None:
        """保存状态图到文件"""
        data = {
            "states": {
                state_id: asdict(state)
                for state_id, state in self.states.items()
            },
            "edges": [
                {
                    "from": u,
                    "to": v,
                    "data": data
                }
                for u, v, data in self.graph.edges(data=True)
            ],
            "current_state_id": self.current_state_id,
            "explored_actions": list(self.explored_actions)
        }

        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"[StateMachine] 状态图已保存到 {self.state_file}")

    def load(self) -> None:
        """从文件加载状态图"""
        if not self.state_file.exists():
            print(f"[StateMachine] 状态文件不存在，创建新的状态图")
            return

        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 恢复状态
            for state_id, state_data in data.get("states", {}).items():
                state = UIState(**state_data)
                self.states[state_id] = state
                self.graph.add_node(state_id, **state_data)

            # 恢复边
            for edge in data.get("edges", []):
                self.graph.add_edge(edge["from"], edge["to"], **edge["data"])

            # 恢复当前状态
            self.current_state_id = data.get("current_state_id")

            # 恢复已探索动作
            self.explored_actions = set(
                tuple(action) for action in data.get("explored_actions", [])
            )

            print(f"[StateMachine] 从 {self.state_file} 加载了 {len(self.states)} 个状态")

        except Exception as e:
            print(f"[StateMachine] 加载状态文件失败: {e}")

    def get_statistics(self) -> Dict:
        """
        获取统计信息

        Returns:
            统计字典
        """
        return {
            "total_states": len(self.states),
            "total_transitions": self.graph.number_of_edges(),
            "explored_actions": len(self.explored_actions),
            "current_state": self.current_state_id
        }


if __name__ == "__main__":
    # 测试状态机
    sm = StateMachine(state_file="output/state/test_state_graph.json")

    # 模拟添加状态
    print("\n=== 测试添加状态 ===")
    analysis1 = {
        "description": "主菜单界面",
        "elements": [
            {"name": "文件", "x": 50, "y": 20, "description": "文件操作"},
            {"name": "编辑", "x": 120, "y": 20, "description": "编辑功能"}
        ]
    }

    state1 = sm.add_state("output/screenshots/test1.png", analysis1)

    # 获取未探索动作
    print("\n=== 未探索动作 ===")
    unvisited = sm.get_unvisited_actions()
    print(f"未探索: {len(unvisited)} 个")
    for elem in unvisited:
        print(f"  - {elem['name']}")

    # 模拟点击并添加新状态
    print("\n=== 模拟点击 '文件' ===")
    action = analysis1["elements"][0]

    analysis2 = {
        "description": "文件菜单展开",
        "elements": [
            {"name": "新建", "x": 50, "y": 50, "description": "新建文件"},
            {"name": "打开", "x": 50, "y": 80, "description": "打开文件"}
        ]
    }

    state2 = sm.add_state("output/screenshots/test2.png", analysis2)
    sm.record_transition(state1, action, state2)

    # 获取统计
    print("\n=== 统计信息 ===")
    stats = sm.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    # 保存
    print("\n=== 保存状态图 ===")
    sm.save()

    print("\n状态机测试完成！")
