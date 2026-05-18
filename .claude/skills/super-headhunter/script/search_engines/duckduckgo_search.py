#!/usr/bin/env python3
"""DuckDuckGo 免Key搜索 — 输出 Markdown"""

import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path


def duckduckgo_search(query: str, project_root: str, person_name: str,
                      collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "duckduckgo_results.md"

    # DDG HTML 抓取
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0"}

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：DuckDuckGo\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"DDG search failed: {e}")
        return

    import re
    links = re.findall(r'<a rel="nofollow" class="result__a" href="(.*?)">(.*?)</a>', html)
    snippets = re.findall(r'<a class="result__snippet">(.*?)</a>', html)

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：DuckDuckGo",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{min(len(links), max_results)}",
        f"",
        f"---",
        f""
    ]

    for i, (href, title) in enumerate(links[:max_results]):
        snippet = snippets[i] if i < len(snippets) else ""
        title = re.sub(r'<[^>]+>', '', title)
        snippet = re.sub(r'<[^>]+>', '', snippet)
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{title}")
        md_lines.append(f"**链接**：{href}")
        if snippet:
            md_lines.append(f"**摘要**：{snippet}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"DDG: {min(len(links), max_results)} results -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python duckduckgo_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    duckduckgo_search(sys.argv[1], sys.argv[2], sys.argv[3],
                      sys.argv[4] if len(sys.argv) > 4 else "general",
                      int(sys.argv[5]) if len(sys.argv) > 5 else 10)
