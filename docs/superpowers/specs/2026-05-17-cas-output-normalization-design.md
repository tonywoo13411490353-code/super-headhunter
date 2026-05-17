---
name: cas-output-normalization
description: Unified directory structure, naming convention, and per-collector status.md for CAS engine
---

# CAS 输出规范化设计

## 问题

1. **目录不一致**：英文输入走 `temp/Alan_Turing/`，中文输入走 `temp/艾伦图灵/`，同一人创建多个调研目录
2. **命名不一致**：生成的 Agent 文件名有些用英文(`alan_turing_cryptanalyst.md`)，有些用中文(`艾伦·图灵_密码分析专家.md`)，中文还出现带不带中间点的变体
3. **资料重复下载**：归一化机制存在但不够细粒度——`data_exists` 是全有/全无判断，无法做到按需补充缺失 collector

## 目标

无论输入语言如何，同一人名归一化到同一个英文目录，共享调研进度，避免重复搜索。

## 方案

### 1. 每个 Collector 独立 status.md

在每个 `temp/{{NORMALIZED_NAME}}/source/collector_xx/` 目录下创建 `status.md`，只包含该 Collector 的子任务状态。

**文件位置**：
```
temp/{{NORMALIZED_NAME}}/source/collector_01/status.md
temp/{{NORMALIZED_NAME}}/source/collector_02/status.md
temp/{{NORMALIZED_NAME}}/source/collector_03/status.md
temp/{{NORMALIZED_NAME}}/source/collector_04/status.md
temp/{{NORMALIZED_NAME}}/source/collector_05/status.md
temp/{{NORMALIZED_NAME}}/source/collector_06/status.md
```

**协议格式**（SKILL.md 只定义协议，脚本按协议读写）：

```markdown
# Status — {{COLLECTOR_NAME}}

**Created**: YYYY-MM-DDTHH:MM:SS
**Last Updated**: YYYY-MM-DDTHH:MM:SS

## Sub-tasks
| Script | Status | Output | Notes |
|--------|--------|--------|-------|
| xxx_search.py | pending | xxx_results.md | — |
```

**状态标记**：`pending` → `in_progress` → `completed` / `failed`

**脚本读取协议**：
- 每个 Python 脚本启动时，**只读取自己目录下的 `status.md`**
- 若对应 script 状态为 `completed` → 跳过执行，直接返回
- 若对应 script 状态为 `pending` → 将状态改为 `in_progress`，执行搜索，完成后改为 `completed`
- 若对应 script 状态为 `failed` → 可重试或跳过（根据重试策略）

**阶段 1.5 检查**：读取全部 6 个 Collector 的 `status.md`，确认所有子任务为 `completed`/`failed` 后才启动

### 2. 统一临时目录

所有调研文件统一归一化到 `temp/{{NORMALIZED_NAME}}/source/`，`{{NORMALIZED_NAME}}` 为 Wikipedia 标准化英文标题。

| 输入 | 归一化目录 |
|------|-----------|
| Alan Turing | temp/Alan_Turing/source/ |
| 艾伦·图灵 | temp/Alan_Turing/source/ |
| 图灵 | temp/Alan_Turing/source/ |
| Dennis Ritchie | temp/Dennis_Ritchie/source/ |
| 丹尼斯·里奇 | temp/Dennis_Ritchie/source/ |

### 3. Agent 文件统一英文命名

无论输入语言，最终 `.claude/agents/` 下的文件统一使用归一化英文小写下划线命名：

| 输入 | 输出文件名 |
|------|-----------|
| Alan Turing mathematician | alan_turing_mathematician.md |
| 艾伦·图灵 数学家 | alan_turing_mathematician.md |

**注意**：文件内容语言跟随输入语言（中文输入 → 中文内容），但文件名和目录名始终英文。

### 4. SKILL.md 修改点

| 步骤 | 修改内容 |
|------|---------|
| 步骤 0.2 语言表 | "文件命名"列：中文输入也改为英文小写下划线，内容跟随锁定语言 |
| 步骤 0.5 临时目录 | 增加 per-collector status.md 协议，替代 data_exists 全有/全无判断 |
| 步骤 0.6 | 新增：TaskCreate + 6 个独立 status.md，定义协议格式、更新规则、脚本读取协议 |
| 步骤 1 Agent 执行 | 每个 Agent 执行前增加"读自己的 status.md → 判重 → 只执行 pending 任务"逻辑 |
| 步骤 1.5 | 读取 6 个 status.md 判断完成度 |
| 步骤 6.1 文件名 | 中文输入也统一为英文小写下划线命名 |
| 铁律 | 增加第17条：同名归一化铁律 + per-collector status.md 复用规则 |

## 自审

- [x] 无 TBD/TODO 占位符
- [x] 内部一致：per-collector status.md 目录和 Agent 文件目录都使用归一化英文名
- [x] 范围聚焦：只改 SKILL.md 规则和文件命名，不改业务逻辑
- [x] 需求明确：同一人同一目录，先查后补，不重复下载
