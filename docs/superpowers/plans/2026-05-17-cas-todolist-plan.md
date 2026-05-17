# CAS 流水线任务列表 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在 CAS SKILL.md 中插入步骤 0.6，强制要求临时文件夹创建后立即建立 todolist

**Architecture:** 在 SKILL.md 步骤 0.5（临时目录创建）后插入新步骤 0.6，原步骤 0.6 重编号为 0.7

**Tech Stack:** Markdown (SKILL.md)

---

### Task 1: 插入步骤 0.6 + 重编号后续步骤

**Files:**
- Modify: `.claude/skills/super-headhunter/SKILL.md` (line 163-166)

- [ ] **Step 1: 验证当前文件状态**

读取 SKILL.md 第 160-200 行，确认插入点位于步骤 0.5 之后、阶段 1 之前。

- [ ] **Step 2: 插入步骤 0.6 内容**

在 `**写入工具**：使用 `write_file` 工具写入上述路径。`（步骤 0.5 结尾）与 `---`（阶段 1 分隔线）之间插入：

```markdown

### 步骤 0.6：创建流水线任务列表（强制）

**铁律**：临时文件夹创建后，必须立即创建完整 todolist。禁止在无任何 Task 的情况下进入阶段 1。

**任务清单**（约 18 个，按阶段分组）：

| 阶段 | 任务数 | 任务内容 |
|------|--------|---------|
| 阶段 0 | 3 | Gate 0 验证、语言锁定、参数解析 |
| 阶段 1 | 7 | 6 个 Collector 搜索 + 结果写入 |
| 阶段 1.5 | 3 | Gate 1 质量检查、岗位诊断、锁定岗位 |
| 阶段 2 | 2 | 6 维评分、description 提炼 |
| 阶段 3-4 | 2 | 原型混合、加载本地原型片段 |
| 阶段 5 | 1 | 模板拼装与合成 |
| 阶段 5.5 | 1 | 独立评审 |
| 阶段 6 | 1 | 输出与安装 |

**执行规则**：
1. 使用 TaskCreate 一次性创建全部任务
2. 每完成一步，立即 TaskUpdate 标记 completed
3. 若某 Collector 失败（LOW_DATA/TIMEOUT），标记该任务 completed 并备注失败原因
4. 阶段 1.5 必须等待全部 Collector 任务 completed 后才标记为 in_progress

**失败处理**：若 TaskCreate 失败（API 限制/工具不可用），使用 `status.md` 文件作为降级方案，写入 `temp/{{NAME}}/source/status.md`。
```

- [ ] **Step 3: 重编号步骤 0.6 → 0.7**

查找所有 `### 步骤 0.6：本地素材收集`，替换为 `### 步骤 0.7：本地素材收集`。

验证命令：
```bash
grep -n "步骤 0\." .claude/skills/super-headhunter/SKILL.md
```

预期输出应包含：`步骤 0.1` 到 `步骤 0.7`，无重复编号。

- [ ] **Step 4: 提交**

```bash
git add .claude/skills/super-headhunter/SKILL.md
git commit -m "feat(CAS): add mandatory todolist creation step after temp directory setup"
```

Expected: Clean commit with single file change.
