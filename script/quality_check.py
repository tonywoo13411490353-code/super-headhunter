#!/usr/bin/env python3
"""Agent 生成后的质量校验脚本（R1-R9 硬指标检查）。"""

import sys
import re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REQUIRED_SECTIONS = [
    "身份锚点", "核心张力", "认知维度签名", "认知模式",
    "心智模型", "决策启发式", "技能与交付物", "工作流",
    "诚实边界", "智识谱系"
]


def quality_check(agent_file: str) -> dict:
    """对生成的 Agent 文件执行 R1-R9 质量检查。"""
    path = Path(agent_file)
    text = path.read_text(encoding="utf-8")
    issues = []
    passed = []

    # R1: Frontmatter 完整
    if not text.startswith("---"):
        issues.append("[R1 FAIL] 缺少 YAML frontmatter")
    else:
        passed.append("[R1 PASS] Frontmatter 存在")

    # R2: 所有必需章节
    for sec in REQUIRED_SECTIONS:
        if f"## {sec}" not in text:
            issues.append(f"[R2 FAIL] 缺少章节: {sec}")
    if not any("[R2 FAIL]" in i for i in issues):
        passed.append("[R2 PASS] 所有必需章节完整")

    # R3: 原型混合声明
    if "原型混合" not in text:
        issues.append("[R3 FAIL] 缺少原型混合声明")
    else:
        passed.append("[R3 PASS] 原型混合已声明")

    # R4: 诚实边界
    if "我无法" not in text or "诚实边界" not in text:
        issues.append("[R4 FAIL] 诚实边界不完整")
    else:
        passed.append("[R4 PASS] 诚实边界存在")

    # R5: 维度表格
    if "| D1 " not in text or "| D6 " not in text:
        issues.append("[R5 FAIL] 认知维度签名表格不完整")
    else:
        passed.append("[R5 PASS] 维度签名完整")

    # R6: 技能数量 3-7
    skill_count = len(re.findall(r"技能\d+[:：]", text))
    if skill_count < 3:
        issues.append(f"[R6 FAIL] 技能数量不足: {skill_count} < 3")
    elif skill_count > 7:
        issues.append(f"[R6 FAIL] 技能数量过多: {skill_count} > 7")
    else:
        passed.append(f"[R6 PASS] 技能数量: {skill_count}")

    # R7: 技能证据链
    skills = re.findall(r"技能\d+[:：].*?(?=技能\d+[:：]|## |$)", text, re.S)
    unverified = 0
    for sk in skills:
        if "[高]" not in sk and "[中]" not in sk and "[低]" not in sk:
            unverified += 1
    if unverified > 0:
        issues.append(f"[R7 FAIL] {unverified} 个技能缺少证据链标注")
    else:
        passed.append("[R7 PASS] 所有技能有证据链")

    # R8: 绝对不做的事 >=5 条（匹配列表项，如 "- ..." 或 "* ..." 或数字列表）
    hard_no_items = re.findall(r"(?:^\s*[-*\d][.\)]?\s*.*?(?:不能|不会|拒绝|不做|无法)[^\n]*)", text, re.MULTILINE | re.IGNORECASE)
    if len(hard_no_items) < 5:
        issues.append(f"[R8 FAIL] 硬边界不足: {len(hard_no_items)} < 5")
    else:
        passed.append(f"[R8 PASS] 硬边界: {len(hard_no_items)} 条")

    # R9: 文件名规范
    expected = re.sub(r"[^\w一-鿿]", "_", path.stem).lower()
    if path.stem != expected and not any(ord(c) > 0x4e00 for c in path.stem):
        issues.append(f"[R9 FAIL] 文件名不规范: {path.name}")
    else:
        passed.append("[R9 PASS] 文件名规范")

    return {
        "passed": passed,
        "issues": issues,
        "score": len(passed) / (len(passed) + len(issues)) * 100,
        "pass": len(issues) == 0
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python quality_check.py <agent_file.md>")
        sys.exit(1)
    result = quality_check(sys.argv[1])
    print(f"\n{'='*50}")
    print(f"质量检查: {sys.argv[1]}")
    print(f"得分: {result['score']:.0f}%")
    print(f"结果: {'通过' if result['pass'] else '未通过'}")
    print(f"\n通过项 ({len(result['passed'])}):")
    for p in result["passed"]:
        print(f"  {p}")
    if result["issues"]:
        print(f"\n未通过项 ({len(result['issues'])}):")
        for i in result["issues"]:
            print(f"  {i}")
    sys.exit(0 if result["pass"] else 1)
