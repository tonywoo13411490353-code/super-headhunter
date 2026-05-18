#!/usr/bin/env python3
"""Firecrawl 搜索 + 动态页面抓取（需 API Key）— 输出 Markdown"""

import sys
import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path


def firecrawl_search(query: str, project_root: str, person_name: str,
                     collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "firecrawl_results.md"

    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        md = f"# 搜索查询：{query}\n\n**来源**：Firecrawl\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：未设置 FIRECRAWL_API_KEY\n"
        out_file.write_text(md, encoding="utf-8")
        print("WARNING 未设置 FIRECRAWL_API_KEY，跳过")
        return

    url = "https://api.firecrawl.dev/v1/search"
    payload = json.dumps({"query": query, "limit": max_results, "scrapeOptions": {"formats": ["markdown"]}}).encode("utf-8")
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Firecrawl\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Firecrawl 失败: {e}")
        return

    results = data.get("data", [])

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Firecrawl",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r.get('title', '')}")
        md_lines.append(f"**链接**：{r.get('url', '')}")
        content = r.get("markdown", "") or r.get("description", "")
        if content:
            md_lines.append(f"**正文**：{content[:1000]}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Firecrawl: {len(results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python firecrawl_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    firecrawl_search(sys.argv[1], sys.argv[2], sys.argv[3],
                   sys.argv[4] if len(sys.argv) > 4 else "general",
                   int(sys.argv[5]) if len(sys.argv) > 5 else 10)
