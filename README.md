# UI自动化探索Agent

基于Claude Code的智能软件界面探索工具，通过截图分析和自动操作来探索闭源软件功能。

## 功能特性

- 🖼️ **智能截图**：自动捕获应用窗口（仅窗口内容，不含菜单栏和Dock），并隐藏终端窗口
- 🤖 **AI分析**：使用Claude Code分析界面元素
- 🖱️ **自动操作**：模拟鼠标点击和键盘输入
- 🗺️ **状态跟踪**：使用状态机记录探索过程
- 📝 **文档生成**：自动生成软件操作手册

## 系统要求

- macOS（已测试）或 Windows
- Python 3.8+
- Claude Code CLI

## ⚡ 5分钟快速开始

### 一次性设置（只需做一次）

```bash
# 1. 安装依赖
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. macOS用户：关闭Spaces隔离（推荐）
# 系统设置 → 桌面与程序坞 → 调度中心
# ❌ 取消勾选"使窗口按应用程序成组"
# 注销并重新登录
```

### 每次使用流程

```bash
# 终端A：启动Python脚本
cd /path/to/screen_reg
source venv/bin/activate
python main.py --app "Calculator"

# 终端B：启动Claude Code
cd /path/to/screen_reg
claude

# 当终端A显示"等待Claude响应"时
# 在终端B输入：检查任务
# Claude会自动分析截图并返回坐标
# Python自动继续执行
```

就这么简单！详细说明见下文 ↓

---

## 详细使用指南

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. macOS Spaces问题解决（重要！）

**问题描述**：macOS的Spaces（多桌面）功能会导致截图失败，只能截到桌面壁纸。

#### ✅ 永久解决方案（强烈推荐）

这是**一次性设置**，完成后永远有效：

1. **打开系统设置** - 点击  → 系统设置

2. **进入桌面与程序坞** - 左侧找到"桌面与程序坞"

3. **滚动到"调度中心"部分**

4. **关闭Space隔离**：
   - ❌ 取消勾选：**"使窗口按应用程序成组"**
   - ❌ 取消勾选：**"显示器具有单独空间"**（如果有多个显示器）

5. **注销并重新登录**：
   - 点击  → 注销 [您的用户名]
   - 输入密码重新登录
   - ✅ 完成！

**效果**：
- ✅ 应用窗口可以在任何Space自由显示
- ✅ 截图功能完全正常
- ✅ 不需要手动移动窗口

---

#### 🔄 临时解决方案（如果不想改系统设置）

每次使用前需要手动操作：

1. **按 F3** 或 **四指向上滑动触控板** 打开调度中心
2. 找到目标应用窗口
3. **拖动窗口**到运行脚本的Space（通常是最左边的"桌面"）
4. **按 ESC** 退出调度中心
5. 确保应用窗口可见（不要最小化）
6. 运行脚本

---

### 3. 配置Claude Code（必需）

本系统使用Claude Code CLI作为AI分析引擎。您需要在**另一个终端**启动Claude Code。

#### 步骤1：打开新终端并启动Claude Code

```bash
# 在新终端窗口中
cd /Users/daniel/Code/11_misc/claude_code_misc/screen_reg
claude
```

#### 步骤2：初始化Claude Code（重要！）

**在Claude Code启动后，首先输入以下初始化提示：**

```
你现在是一个UI界面分析助手，负责分析软件截图并识别可点击元素。

工作流程：
1. 我会告诉你"检查任务"
2. 你读取 output/communication/task.md 文件
3. 查看其中指定的截图文件
4. 分析截图中的所有可点击元素
5. 使用Write工具将结果写入 output/communication/response.md
6. 使用Write工具创建空文件 output/communication/ready.flag

响应格式要求（严格遵守）：
- 必须使用 [元素名称](x坐标, y坐标) 格式
- 示例：- [确定按钮](450, 300) - 确认操作
- 坐标必须精确，指向元素的中心位置

重要：必须执行步骤5和步骤6，只有ready.flag创建后Python脚本才会继续。

明白了吗？准备好后，等我说"检查任务"。
```

**Claude会回复确认，表示理解了任务。**

现在Claude Code已准备就绪，等待您的指令！

#### 步骤3：理解工作流程

系统运行时的交互流程：

```
[终端A - Python脚本]              [终端B - Claude Code]
      ↓
1. 截图并保存
      ↓
2. 写入 task.md
   (包含截图路径和任务描述)
      ↓
                                   3. 您在Claude Code中输入：
                                      "检查任务"

                                   4. Claude读取task.md和截图
                                      ↓
                                   5. Claude分析界面元素
                                      ↓
                                   6. Claude将结果写入response.md
                                      并创建ready.flag
      ↓
7. Python检测到ready.flag
      ↓
8. 读取response.md，提取坐标
      ↓
9. 执行点击操作
      ↓
10. 循环继续...
```

#### 步骤4：实际操作示例

**在Python终端（终端A）：**
```bash
python main.py --app "Calculator"
```

输出会显示：
```
[Explorer] 等待Claude响应...
[Explorer] 任务已发送到: output/communication/task.md
[Explorer] 请在Claude Code中处理任务...
```

**在Claude Code终端（终端B）：**

此时只需简单输入：
```
检查任务
```

**Claude会自动：**
1. 读取`output/communication/task.md`
2. 查看截图文件
3. 分析界面元素
4. 返回类似这样的内容：

```markdown
## 分析结果

### 界面描述
这是计算器应用的主界面，包含数字按钮和运算符按钮。

### 可点击元素
- [数字0](150, 300) - 输入数字0
- [数字1](100, 250) - 输入数字1
- [加号](200, 200) - 加法运算
- [等号](200, 300) - 计算结果

### 建议操作
建议点击[数字1](100, 250)开始探索计算功能
```

5. Claude会自动将这个响应写入`output/communication/response.md`并创建`ready.flag`

**Python终端会自动：**
```
[Explorer] ✓ 收到Claude响应
[Explorer] 发现 4 个可点击元素
[Explorer] 选择操作: 点击 [数字1](100, 250)
[Control] 点击坐标: (100, 250)
```

然后继续下一轮...

---

### 4. 运行探索

```bash
# 基本用法 - 指定应用名称
python main.py --app "Calculator"

# 自动检测当前活动应用
python main.py --auto-detect --activation-wait 2.5

# 指定最大探索步数
python main.py --app "TextEdit" --max-iterations 100
```

## 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--app` | string | None | 目标应用名称，如"Calculator"、"System Settings" |
| `--auto-detect` | flag | False | 自动检测当前活动应用并锁定 |
| `--activation-wait` | float | 2.0 | 激活应用后的等待时间（秒） |
| `--max-iterations` | int | 50 | 最大探索步数 |
| `--wait` | float | 1.5 | 点击后等待时间（秒） |
| `--initial-wait` | float | 3.0 | 启动前等待时间（秒） |

### 🎯 智能窗口截图功能

当使用 `--app` 或 `--auto-detect` 参数指定目标应用时，系统会**自动只截取应用窗口本身**，而不是整个屏幕。

**优势：**
- ✅ **更精确的分析**：Claude Code只看到应用界面，不受菜单栏、Dock、其他窗口干扰
- ✅ **更小的截图**：只截取窗口区域，节省存储空间和处理时间
- ✅ **自动适配**：自动检测窗口位置和大小，适配任何应用和窗口尺寸

**工作原理：**
1. 使用 AppleScript 获取目标应用窗口的位置和大小
2. 只截取窗口区域（例如计算器窗口是 198×350 像素）
3. 如果无法获取窗口信息（如窗口被最小化），自动回退到全屏截图

**示例对比：**
```bash
# 不指定应用 - 截取全屏（如 1920×1080）
python main.py

# 指定应用 - 只截取窗口（如 198×350）
python main.py --app "Calculator"
```

**注意事项：**
- 需要 macOS 系统（使用 AppleScript）
- 窗口不能被最小化
- 确保授予了"辅助功能"权限（系统设置 → 隐私与安全性 → 辅助功能）

## 使用示例

### 示例1：探索计算器

```bash
# 1. 打开计算器
open -a Calculator

# 2. 运行探索（如果已完成永久设置）
python main.py --app "Calculator"

# 如果使用临时方案，先按F3将计算器移到当前Space
```

### 示例2：探索工业软件

```bash
# 1. 打开目标软件
# 2. 如果不知道软件的确切名称，使用自动检测
python main.py --auto-detect --activation-wait 3.0

# 或者指定软件名称
python main.py --app "YourSoftwareName" --max-iterations 200
```

### 示例3：探索系统设置

```bash
# macOS系统设置
python main.py --app "System Settings" --activation-wait 2.5

# 文本编辑器
python main.py --app "TextEdit"
```

## 工作原理

```
1. 激活目标应用
   ↓
2. 自动隐藏终端窗口
   ↓
3. 截取应用窗口（仅窗口内容，不含菜单栏和Dock）
   ↓
4. 将截图发送给Claude Code分析
   ↓
5. Claude识别界面元素并建议操作
   ↓
6. 执行点击操作
   ↓
7. 记录状态转换
   ↓
8. 重复2-7直到完成探索
```

## 输出文件

所有输出文件保存在 `output/` 目录：

- `output/screenshots/` - 截图文件
- `output/exploration_graph.png` - 探索状态图
- `output/communication/task.md` - 发送给Claude的任务
- `output/communication/response.md` - Claude的响应
- `output/communication/ready.flag` - 就绪标记

## 通信协议详解

### task.md 格式示例

Python脚本会生成这样的任务文件：

```markdown
## 任务 #1
**截图**: `output/screenshots/screenshot_20231123_190000.png`
**当前状态**: 初始状态
**已探索操作**: 无
**已访问状态数**: 1

请分析这个截图，识别所有可以点击的界面元素。

返回格式要求：
1. 界面描述
2. 可点击元素列表，格式为：- [元素名称](x坐标, y坐标) - 功能描述
3. 建议下一步操作

重要：坐标必须精确，格式必须为 [名称](x, y)
```

### response.md 格式要求

**关键要求**：必须使用 `[元素名称](x, y)` 格式返回坐标！

**正确示例：**

```markdown
## 分析结果 #1

### 界面描述
这是计算器应用的主界面，显示数字键盘和运算符。

### 可点击元素
- [数字1](120, 250) - 输入数字1
- [数字2](180, 250) - 输入数字2
- [加号](240, 200) - 加法运算符
- [等号](240, 300) - 计算结果

### 建议操作
建议点击[数字1](120, 250)开始测试计算功能
```

**错误示例（会导致解析失败）：**

```markdown
❌ 元素1：数字1按钮，位置(120, 250)  # 格式错误
❌ [数字1] 坐标: x=120, y=250        # 格式错误
❌ - 数字1: (120, 250)               # 缺少方括号
```

### 自动化提示

写完`response.md`后，Claude Code会**自动**：
1. 保存文件到 `output/communication/response.md`
2. 创建 `output/communication/ready.flag` 标记文件
3. Python脚本检测到标记后会自动读取响应并继续

**您不需要手动创建ready.flag！** Claude Code的Write工具会自动处理。

## 常见问题

### Q1: 截图总是空白或只有桌面壁纸？

**A**: 这是macOS Spaces问题。请执行以下步骤：

1. **首选**：完成上面的"永久解决方案"（5分钟一次性设置）
2. **或者**：每次使用前按F3将应用移到当前Space

### Q2: 提示"无法检测到活动应用"？

**A**: 确保：
1. 目标应用正在运行
2. 应用窗口可见（未最小化）
3. 如果使用`--auto-detect`，在倒计时期间切换到目标应用

### Q3: 截图包含终端窗口？

**A**: 程序会自动隐藏终端。如果仍然出现：
1. 检查是否使用了`--app`参数
2. 确保应用名称正确

### Q4: 如何找到应用的确切名称？

**A**: 使用提供的工具：

```bash
python find_app_name.py
```

这会显示当前运行的所有应用名称。

### Q5: "注销并重新登录"是什么意思？

**A**:
- 点击左上角  → 注销 [您的用户名]
- 等待回到登录界面
- 输入密码重新登录
- **不需要重启电脑**

### Q6: 完成永久设置后仍然失败？

**A**: 请确认：
1. ✓ 已取消勾选"使窗口按应用程序成组"
2. ✓ 已注销并重新登录
3. ✓ 应用窗口可见且未最小化
4. ✓ 应用名称正确（区分大小写）

如果仍有问题，使用临时方案（F3手动移动窗口）。

### Q7: Python脚本一直显示"等待Claude响应"？

**A**: 这说明Claude Code还没有处理任务。请：

1. **检查Claude Code是否在运行**：
   ```bash
   # 在另一个终端应该看到Claude Code的提示符
   ```

2. **检查Claude Code是否已初始化**：
   - 如果刚启动Claude Code，需要先输入初始化提示（见"步骤2：初始化Claude Code"）

3. **在Claude Code中输入**：
   ```
   检查任务
   ```

4. **确认响应格式正确**：
   - 必须使用 `[元素名称](x, y)` 格式
   - Claude会自动创建ready.flag，无需手动创建

### Q8: Claude返回的坐标不准确？

**A**:
1. **查看截图**：检查`output/screenshots/`中的最新截图
2. **手动验证**：打开截图，用鼠标悬停查看实际坐标
3. **调整提示**：在Claude Code中可以要求"请给出更精确的坐标"
4. **重新分析**：让Claude重新查看截图并更正坐标

### Q9: 截图包含菜单栏、Dock等其他元素？

**A**: 这说明窗口截图功能没有生效。可能的原因：

1. **未指定目标应用**：
   ```bash
   # ✗ 错误 - 会截取全屏
   python main.py

   # ✓ 正确 - 只截取窗口
   python main.py --app "Calculator"
   ```

2. **窗口被最小化**：
   - 检查目标应用窗口是否可见
   - Dock中的窗口缩略图不算可见

3. **权限问题**：
   - 系统设置 → 隐私与安全性 → 辅助功能
   - 确保终端/Terminal有权限

4. **应用名称错误**：
   ```bash
   # 使用工具查找正确名称
   python find_app_name.py
   ```

**验证窗口截图是否工作**：
- 查看截图文件大小
- 窗口截图：通常小于 500KB（只有窗口内容）
- 全屏截图：通常 1-3MB（整个屏幕）

### Q10: 如何查看task.md的内容？

**A**:
```bash
# 在任何终端
cat output/communication/task.md

# 或者在Claude Code中
读取output/communication/task.md
```

### Q10: 响应格式错误导致解析失败？

**A**: 确保Claude的响应包含：

**必须有的格式：**
```markdown
- [元素名称](x坐标, y坐标) - 描述
```

**示例：**
```markdown
- [确定按钮](450, 300) - 确认操作
- [取消](350, 300) - 取消操作
```

**不要使用：**
- ❌ `确定按钮(450, 300)`（缺少方括号）
- ❌ `[确定按钮] x=450 y=300`（格式错误）
- ❌ `确定按钮：坐标(450, 300)`（没有方括号）

## 技术架构

```
screen_reg/
├── src/
│   ├── core/              # 核心功能
│   │   ├── capture.py     # 屏幕截图（含应用激活和终端隐藏）
│   │   ├── control.py     # 鼠标键盘控制
│   │   └── claude_bridge.py  # Claude Code通信
│   └── exploration/       # 探索逻辑
│       ├── state_machine.py   # 状态机
│       └── explorer.py        # 探索引擎
├── main.py               # 主程序
├── find_app_name.py     # 应用名称查找工具
└── requirements.txt     # 依赖列表
```

## 注意事项

1. **隐私和安全**
   - 截图可能包含敏感信息，请妥善保管
   - 建议在测试环境使用

2. **应用兼容性**
   - 已测试：Calculator, TextEdit, System Settings
   - 某些应用可能有额外的安全限制

3. **性能**
   - 探索过程可能较慢，取决于应用复杂度
   - 可以通过`--max-iterations`限制探索步数

4. **Claude Code配置**

   **必须在单独的终端运行：**
   ```bash
   # 终端B（Claude Code）
   cd /Users/daniel/Code/11_misc/claude_code_misc/screen_reg
   claude
   ```

   **每次Python脚本等待时的操作：**

   当终端A显示`[Explorer] 等待Claude响应...`时，在终端B输入：
   ```
   检查任务
   ```

   就这么简单！Claude已经知道要做什么了（因为初始化时已经告知）。

   **重要提示：**
   - Claude Code必须在项目根目录运行（可以访问output/目录）
   - 响应必须严格遵循 `[名称](x, y)` 格式
   - Write工具会自动创建ready.flag，无需手动创建
   - 每轮分析后Python会自动继续，无需额外操作

## 故障排查

### 无法激活应用

```bash
# 检查应用是否在运行
osascript -e 'tell application "System Events" to get name of every process'

# 手动激活测试
osascript -e 'tell application "Calculator" to activate'
```

### 截图权限问题

macOS可能需要屏幕录制权限：
1. 系统设置 → 隐私与安全性 → 屏幕录制
2. 添加终端或Python到允许列表

### 查看详细日志

程序运行时会输出详细日志，包括：
- `[Capture]` - 截图相关
- `[Control]` - 控制相关
- `[Explorer]` - 探索逻辑

### Claude Code相关问题

**问题1：Claude Code无法读取截图**

```bash
# 检查文件是否存在
ls -la output/screenshots/
ls -la output/communication/

# 检查权限
chmod -R 755 output/
```

**问题2：Python一直等待，Claude没反应**

确保：
1. Claude Code在正确的目录运行
2. 在Claude Code中输入"检查任务"
3. 检查output/communication/task.md是否存在

**问题3：Claude的响应格式不对**

检查response.md内容：
```bash
cat output/communication/response.md
```

确保包含正确格式：
```markdown
- [元素名](x, y) - 描述
```

**问题4：Python一直等待，Claude已完成但没有创建ready.flag**

**原因**：Claude Code可能使用了Edit工具而不是Write工具，或者忘记创建ready.flag。

**立即解决**：
```bash
# 手动创建ready.flag让Python继续
touch output/communication/ready.flag
```

**根本解决**：
1. 重新初始化Claude Code，使用更新后的初始化提示（步骤2）
2. 确保初始化提示中包含"创建ready.flag"的明确指令
3. 下次Claude响应时，它会同时创建response.md和ready.flag

**检查ready.flag是否存在**：
```bash
ls -la output/communication/ready.flag
```

如果不存在，说明Claude没有创建，需要手动创建或重新初始化。

---

## macOS Spaces问题 - 技术说明

### 为什么会出现这个问题？

macOS的**调度中心（Mission Control）**使用Spaces来管理多个虚拟桌面。当启用"使窗口按应用程序成组"时：

- 每个应用可以被"固定"到特定的Space
- 程序无法强制将应用从一个Space移动到另一个Space
- 这是**macOS的安全设计**，防止程序擅自操作用户界面

### 我们测试过的所有方法（全部失败）

| 方法 | 为什么失败 |
|------|----------|
| `osascript activate` | 只激活应用，不改变Space |
| `set frontmost to true` | 只在当前Space内有效 |
| `reopen` | 在原Space重新打开 |
| `open -a` | 在上次的Space打开 |
| CMD+Tab快捷键 | 切换应用但不移动窗口 |
| 增加等待时间 | 不是时间问题，是Space隔离 |
| 重启应用 | 应用"记住"被分配的Space |

### 唯一有效的解决方案

1. **系统级别**：关闭Space隔离（永久解决方案）
2. **用户操作**：手动移动窗口（临时方案）

**技术限制**：
- ✗ 无法通过代码解决跨Space问题
- ✗ macOS没有公开API让程序切换Space
- ✓ 必须通过系统设置或用户手动操作

这就是为什么我们强烈推荐完成"永久解决方案"的原因。

---

**最后更新**: 2025-11-23

## 许可证

MIT License
