#!/usr/bin/env python3
"""合并多个 Collector 的调研文件为统一分析输入。"""

import sys
import re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def merge_research(project_root: str, person_name: str, position: str) -> Path:
    """合并 temp/<人名>/source/ 下的所有调研文件为单个分析输入文件。"""
    source_dir = Path(project_root) / "temp" / person_name / "source"
    out_path = Path(project_root) / "temp" / person_name
    out_path.mkdir(parents=True, exist_ok=True)
    output_path = out_path / f"{person_name}_{position}_merged.md"

    sections = []
    # 扫描所有子目录下的 .md / .txt / .srt
    files = sorted(source_dir.rglob("*"))
    valid_files = [f for f in files if f.suffix in (".md", ".txt", ".srt") and not f.name.endswith("_merged.md")]

    for f in valid_files:
        content = f.read_text(encoding="utf-8", errors="replace")
        rel_path = f.relative_to(source_dir)
        sections.append(f"## {rel_path}\n\n{content}\n---\n")

    merged = f"# 调研合并: {person_name} · {position}\n\n" + "\n".join(sections)
    merged += f"\n\n> 合并时间: 2026-05-16\n> 文件数: {len(valid_files)}\n"

    output_path.write_text(merged, encoding="utf-8")
    print(f"已合并: {output_path} ({len(valid_files)} 个文件)")
    return output_path


def extract_sources(project_root: str, person_name: str) -> dict:
    """提取所有调研文件的来源统计。"""
    source_dir = Path(project_root) / "temp" / person_name / "source"
    stats = {"total_files": 0, "total_chars": 0, "sources": []}

    for f in sorted(source_dir.rglob("*")):
        if f.suffix not in (".md", ".txt"):
            continue
        content = f.read_text(encoding="utf-8", errors="replace")
        stats["total_files"] += 1
        stats["total_chars"] += len(content)
        urls = re.findall(r"https?://[^\s\)\]]+", content)
        stats["sources"].extend(urls)

    stats["unique_sources"] = len(set(stats["sources"]))
    return stats


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python merge_research.py <project_root> <person_name> <position>")
        sys.exit(1)
    root, name, pos = sys.argv[1], sys.argv[2], sys.argv[3]
    merge_research(root, name, pos)
