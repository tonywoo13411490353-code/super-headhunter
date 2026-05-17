---
name: cas-output-normalization
description: Unified directory structure, naming convention, and status.md-based dedup for CAS engine
---

# CAS 输出规范化设计

## 问题

1. **目录不一致**：英文输入走 `temp/Alan_Turing/`，中文输入走 `temp/艾伦图灵/`，同一人创建多个调研目录
2. **命名不一致**：生成的 Agent 文件名有些用英文(`alan_turing_cryptanalyst.md`)，有些用中文(`艾伦·图灵_密码分析专家.md`)，中文还出现带不带中间点的变体
3. **资料重复下载**：归一化机制存在但不够细粒度——`data_exists` 是全有/全无判断，无法做到按需补充缺失 collector

## 目标

无论输入语言如何，同一人名归一化到同一个英文目录，共享调研进度，避免重复搜索。

## 方案

### 1. status.md 共享状态板

在 `temp/{{NORMALIZED_NAME}}/source/status.md` 创建任务清单，作为所有 collector 脚本执行进度的唯一真相源。同时通过 `TaskCreate`/`TaskUpdate` 提供 UI 层进度展示。

**格式**：

```markdown
# CAS Pipeline Status — {{NAME}} (Normalized: {{NORMALIZED_NAME}})

**Created**: YYYY-MM-DDTHH:MM:SS
**Last Updated**: YYYY-MM-DDTHH:MM:SS
**Language**: zh-CN|en

## Phase 0: Gate & Setup
| Step | Task | Status | Script | Output |
|------|------|--------|--------|--------|
| 0.1 | Identity verification | pending | duckduckgo_search.py | gate0/duckduckgo_results.md |
| 0.2 | Language lock | pending | — | — |
| 0.3 | Parameter parsing | pending | — | — |

## Phase 1: Collectors
| Step | Task | Status | Script | Output |
|------|------|--------|--------|--------|
| 1.1 | Collector 01 Career | pending | academic_search.py | collector_01/academic_results.md |
| 1.2 | Collector 01 Career | pending | github_search.py | collector_01/github_results.md |
| ... | ... | ... | ... | ... |

## Phase 1.5: Quality Gate
| Step | Task | Status | Notes |
|------|------|--------|-------|
| 1.5.1 | Gate 1 quality check | pending | — |

## Phase 2: Cognitive Analysis
| Step | Task | Status | Notes |
|------|------|--------|-------|
| 2.1 | 6-dimension scoring (D1-D6) | pending | — |

## Phase 3-6: Remaining
| Step | Task | Status | Notes |
|------|------|--------|-------|
| 3.1 | Archetype blending | pending | — |
| 5.1 | Template assembly | pending | — |
| 5.5 | Independent review (R1-R9) | pending | — |
| 6.1 | Output & install | pending | — |
```

**状态标记**：`pending` → `in_progress` → `completed` / `failed`

**每个 Agent 执行前必须先读 status.md**：
1. status.md 不存在 → 创建（步骤 0.6 初始化），所有任务标记 pending
2. status.md 存在 → 只执行 pending/failed 的任务，跳过 completed
3. 执行完成后更新对应行为 completed + 完成时间
4. 同时 `TaskUpdate` 标记对应 Task 状态，保持 UI 层和文件层一致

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
| 步骤 0.5 临时目录 | 增加 status.md 创建/读取协议，替代 data_exists 全有/全无判断 |
| 步骤 0.6 | 新增：TaskCreate + status.md 双轨创建，定义格式、更新规则、脚本读取协议 |
| 步骤 1 Agent 执行 | 每个 Agent 执行前增加"读 status.md → 判重 → 只执行 pending 任务"逻辑 |
| 步骤 1.5 | 读取 status.md 判断完成度，而非硬编码读 6 个文件 |
| 步骤 6.1 文件名 | 中文输入也统一为英文小写下划线命名 |
| 铁律 | 增加第17条：同名归一化铁律 + status.md 复用规则 |

## 自审

- [x] 无 TBD/TODO 占位符
- [x] 内部一致：status.md 目录和 Agent 文件目录都使用归一化英文名
- [x] 范围聚焦：只改 SKILL.md 规则和文件命名，不改业务逻辑
- [x] 需求明确：同一人同一目录，先查后补，不重复下载
