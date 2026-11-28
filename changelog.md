# CHAIN v2.5.5 更新日志

版本：2.5.5
更新范围：2026-11-27至2026-11-28

本次更新主要围绕游戏内存档切换修复、Mimic 与 Chain 的威胁反馈、屏幕花屏效果、敌人警告 UI，以及相关 GDScript 脚本稳定性调整展开。

## 一、存档系统修复

### 存档切换问题

修复游戏运行过程中切换存档后，游戏未能正确切换到目标存档的问题。

检查玩家角色脚本与存档管理器之间的调用关系。

涉及文件：

- `character_body_3d(20261128-123829).gd`
- `save_manager(2).gd`

重点检查存档切换时的数据读取、玩家状态更新及场景内数据同步。

**状态：** 已提交相关脚本用于排查和修改，仍需在 Godot 游戏中验证切换结果。

## 二、Mimic 与 Chain 威胁反馈系统

### 距离花屏效果

新增基于敌人与玩家距离的屏幕花屏反馈。

Mimic 越靠近玩家，花屏效果越明显。

Chain 越靠近玩家，花屏效果越明显。

调整花屏强度，使威胁反馈更加明显。

记录中的触发范围：

- Mimic：约 30 米。
- Chain：约 40 米。

### 玩家发现机制

调整敌人被玩家发现后的花屏逻辑。

玩家在视野内发现 Mimic 后，停止 Mimic 对应的花屏效果。

Chain 发现玩家后，停止 Chain 对应的花屏效果。

根据敌人与玩家的距离及发现状态更新屏幕反馈。

## 三、Mimic 警告 UI

### 中央危险提示

新增 Mimic 危险警告标志。

当 Mimic 接近玩家并达到警告触发条件时，在屏幕中央显示 SVG 感叹号。

警告标志持续闪烁，并配合缩放变化增强提示效果。

当前脚本记录中使用约 6.5 米作为触发距离。

**说明：** 当前记录的触发方式基于距离阈值，尚未确认与 Mimic 实际攻击或处决状态直接联动。

## 四、Chain 方位追踪 HUD

### FPS 风格方向提示

新增类似 FPS 游戏的 Chain 方位追踪 UI。

Chain 接近玩家时，屏幕显示 Chain 所在方向。

根据摄像机朝向与 Chain 相对玩家的位置计算方向。

HUD 显示 Chain 的方向及距离信息，帮助玩家判断威胁来源。

当前记录中的追踪范围约为 40 米。

### 场景节点检查

Chain HUD 通过场景节点路径查找 Chain。

需要确保场景树中的 Chain 节点名称及层级与脚本查找路径一致，否则可能无法正确显示追踪 UI。

## 五、脚本与稳定性调整

### GDScript 缩进修复

修复新增代码与原脚本缩进风格不一致的问题。

原脚本使用 Tab 缩进，新增代码曾混入空格，导致 Godot 报出缩进错误及后续语法错误。

统一新增 GDScript 代码块的缩进方式。

保留 Shader 与 SVG 多行字符串内容。

### 变量类型声明问题

定位以下 GDScript 类型推断错误：

- `chain_active` 无法推断变量类型。
- `to_chain` 无法推断变量类型。

对应的明确类型声明方式：

```gdscript
var chain_active: bool = chain.get("is_active") != false
var to_chain: Vector3 = chain.global_position - camera.global_position
```

**状态：** 已定位修正方式；当前记录不能确认这两处修改已经重新打包进最终交付 ZIP。

### 涉及脚本

- `player_core(2).gd`
- `character_body_3d(20261128-132726).gd`
- `chain(20261128-132651).gd`
- `mimic(4).gd`

## 六、本次更新文件记录

本次对话中生成或讨论过以下文件：

- `player_core_threat_glitch_plus.gd`
- `threat_glitch_warning_tracker.zip`
- `player_core_threat_glitch_indent_fixed.gd`
- `threat_glitch_warning_tracker_indent_fixed.zip`

这些文件对应距离花屏、Mimic 中央警告标志、Chain 方位追踪 HUD 及缩进修正。

## 本次更新重点

- 修复游戏内切换存档无法正确切换的问题。
- 新增 Mimic 与 Chain 的距离花屏反馈。
- 玩家发现 Mimic 或 Chain 后，停止对应的花屏效果。
- 新增 Mimic 屏幕中央闪烁 SVG 感叹号。
- 新增 Chain FPS 风格方位追踪 HUD。
- 修复新增 GDScript 代码的 Tab 缩进问题。
- 定位 `chain_active` 与 `to_chain` 的类型推断错误。

感谢参与 CHAIN 的测试与反馈！
