#!/usr/bin/env python3
"""Tavily AI 智能搜索（需 API Key）— 输出 Markdown"""

import sys
import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path


def tavily_search(query: str, project_root: str, person_name: str,
                  collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "tavily_results.md"

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        md = f"# 搜索查询：{query}\n\n**来源**：Tavily\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：未设置 TAVILY_API_KEY\n"
        out_file.write_text(md, encoding="utf-8")
        print("WARNING 未设置 TAVILY_API_KEY，跳过")
        return

    url = "https://api.tavily.com/search"
    payload = json.dumps({
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": max_results,
        "include_answer": True
    }).encode("utf-8")

    headers = {"Content-Type": "application/json"}
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Tavily\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Tavily 失败: {e}")
        return

    results = data.get("results", [])
    answer = data.get("answer", "")

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Tavily",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results) + (1 if answer else 0)}",
        f"",
        f"---",
        f""
    ]

    # AI 总结放第一条
    if answer:
        md_lines.append(f"## AI 总结")
        md_lines.append(f"{answer}")
        md_lines.append("")

    for i, r in enumerate(results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r.get('title', '')}")
        md_lines.append(f"**链接**：{r.get('url', '')}")
        md_lines.append(f"**相关度**：{r.get('score', 0):.4f}")
        if r.get("content"):
            md_lines.append(f"**正文**：{r['content'][:1000]}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Tavily: {len(results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python tavily_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    tavily_search(sys.argv[1], sys.argv[2], sys.argv[3],
                  sys.argv[4] if len(sys.argv) > 4 else "general",
                  int(sys.argv[5]) if len(sys.argv) > 5 else 10)
