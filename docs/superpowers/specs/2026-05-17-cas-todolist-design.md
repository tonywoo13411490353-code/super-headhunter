# CAS 流水线任务列表设计

**日期**：2026-05-17
**主题**：在步骤 0.5 临时目录创建后，立即创建完整 todolist
**状态**：已实现

## 问题

CAS 流水线（阶段 0 → 6）在执行过程中缺少任务追踪机制。用户无法通过 `/tasks` 查看当前进度，也无法追踪哪些 Collector 成功/失败。

## 设计

### 注入点

在 SKILL.md 的步骤 0.5（临时调研目录创建）之后、阶段 1 之前，插入新的**步骤 0.6：创建流水线任务列表（强制）**。

### 任务清单（18 个）

| # | 阶段 | 任务名 |
|---|------|--------|
| 1 | 阶段 0 | Gate 0 验证 — 真实性检查与同名消歧 |
| 2 | 阶段 0 | 语言锁定 — 检测输入语言并锁定全文件一致性 |
| 3 | 阶段 0 | 参数解析 — 剥离触发词，提取 NAME 和 POSITION |
| 4 | 阶段 1 | Collector 01 — 职业轨迹搜索（学术/GitHub/webpage） |
| 5 | 阶段 1 | Collector 02 — 访谈/播客搜索（DuckDuckGo/webpage） |
| 6 | 阶段 1 | Collector 03 — 表达/DNA 搜索（Reddit/quotes） |
| 7 | 阶段 1 | Collector 04 — 同行评价搜索（DuckDuckGo/Reddit） |
| 8 | 阶段 1 | Collector 05 — 决策/争议搜索（DuckDuckGo/webpage） |
| 9 | 阶段 1 | Collector 06 — 时间线搜索（DuckDuckGo/webpage） |
| 10 | 阶段 1 | Collector 结果写入 — 6 个 .md 文件落盘 |
| 11 | 阶段 1.5 | Gate 1 质量检查 — 文件完整性/来源数量/一手占比 |
| 12 | 阶段 1.5 | 岗位诊断 — 基于 Collector 资料推断/验证岗位 |
| 13 | 阶段 1.5 | 锁定岗位 — 用户确认后进入阶段 2 |
| 14 | 阶段 2 | 6 维认知评分 — D1-D6 打分与证据绑定 |
| 15 | 阶段 2 | Description 提炼与质量检查 |
| 16 | 阶段 3-4 | 原型混合计算 + 加载本地原型片段 |
| 17 | 阶段 5 | 模板拼装与内容合成 |
| 18 | 阶段 5.5 | 独立评审 R1-R9 |
| 19 | 阶段 6 | 输出与安装（双写 + 质量校验） |

### 执行规则

1. 使用 `TaskCreate` 一次性创建全部任务
2. 每完成一步，立即 `TaskUpdate` 标记 `completed`
3. 若某 Collector 失败，标记 `completed` 并备注失败原因
4. 阶段 1.5 必须等待全部 Collector 任务完成后才启动

### 降级方案

若 `TaskCreate` 失败（API 限制/工具不可用），使用 `status.md` 文件作为降级：

```
temp/{{NAME}}/source/status.md
```

记录每个阶段的完成状态。

## 修改文件

- `.claude/skills/super-headhunter/SKILL.md` — 插入步骤 0.6，重编号原步骤 0.6 为 0.7
