#!/usr/bin/env python3
"""Brave 隐私搜索（需 API Key）— 输出 Markdown"""

import sys
import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path


def brave_search(query: str, project_root: str, person_name: str,
                 collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "brave_results.md"

    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        md = f"# 搜索查询：{query}\n\n**来源**：Brave\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：未设置 BRAVE_API_KEY\n"
        out_file.write_text(md, encoding="utf-8")
        print("WARNING 未设置 BRAVE_API_KEY，跳过")
        return

    url = f"https://api.search.brave.com/res/v1/web/search?q={urllib.parse.quote(query)}&count={max_results}"
    headers = {"Accept": "application/json", "X-Subscription-Token": api_key}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Brave\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Brave 失败: {e}")
        return

    results = data.get("web", {}).get("results", [])

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Brave",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results[:max_results])}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(results[:max_results]):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r.get('title', '')}")
        md_lines.append(f"**链接**：{r.get('url', '')}")
        if r.get("description"):
            md_lines.append(f"**摘要**：{r['description']}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Brave: {len(results[:max_results])} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python brave_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    brave_search(sys.argv[1], sys.argv[2], sys.argv[3],
                 sys.argv[4] if len(sys.argv) > 4 else "general",
                 int(sys.argv[5]) if len(sys.argv) > 5 else 10)
