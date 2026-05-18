#!/usr/bin/env python3
"""GitHub 代码/仓库/用户搜索（免Key，公开API限流）— 输出 Markdown"""

import sys
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path


def github_search(query: str, project_root: str, person_name: str,
                  collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "github_results.md"

    endpoints = [
        (f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=updated&per_page={max_results}", "repo"),
        (f"https://api.github.com/search/users?q={urllib.parse.quote(query)}&per_page={max_results}", "user"),
        (f"https://api.github.com/search/issues?q={urllib.parse.quote(query)}&sort=updated&per_page={max_results}", "issue"),
    ]

    all_results = []
    headers = {"User-Agent": "nuwa-cas", "Accept": "application/vnd.github.v3+json"}

    for url, item_type in endpoints:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("items", [])[:max_results]:
                all_results.append({
                    "title": item.get("full_name") or item.get("title") or item.get("login", ""),
                    "url": item.get("html_url", ""),
                    "snippet": (item.get("description") or "")[:500],
                    "type": item_type,
                })
        except Exception as e:
            print(f"WARNING GitHub 请求失败: {e}")
            continue

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：GitHub",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(all_results)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(all_results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**类型**：{r['type']}")
        md_lines.append(f"**标题**：{r['title']}")
        md_lines.append(f"**链接**：{r['url']}")
        if r['snippet']:
            md_lines.append(f"**摘要**：{r['snippet']}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK GitHub: {len(all_results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python github_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    github_search(sys.argv[1], sys.argv[2], sys.argv[3],
                  sys.argv[4] if len(sys.argv) > 4 else "general",
                  int(sys.argv[5]) if len(sys.argv) > 5 else 10)
