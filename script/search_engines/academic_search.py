#!/usr/bin/env python3
"""学术文献搜索（Semantic Scholar API，免Key）— 输出 Markdown"""

import sys
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path


def academic_search(query: str, project_root: str, person_name: str,
                    collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "academic_results.md"

    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&limit={max_results}&fields=title,authors,year,abstract,url,citationCount,venue"
    headers = {"User-Agent": "nuwa-cas"}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Semantic Scholar\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Academic 失败: {e}")
        return

    results = []
    for r in data.get("data", []):
        authors = ", ".join([a.get("name", "") for a in r.get("authors", [])[:3]])
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "abstract": r.get("abstract", "")[:800],
            "authors": authors,
            "year": r.get("year", ""),
            "venue": r.get("venue", ""),
            "citations": r.get("citationCount", 0),
        })

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Semantic Scholar",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r['title']}")
        md_lines.append(f"**作者**：{r['authors']}")
        if r['year']:
            md_lines.append(f"**年份**：{r['year']}")
        if r['venue']:
            md_lines.append(f"**期刊/会议**：{r['venue']}")
        md_lines.append(f"**引用数**：{r['citations']}")
        md_lines.append(f"**链接**：{r['url']}")
        if r['abstract']:
            md_lines.append(f"**摘要**：{r['abstract']}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Academic: {len(results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python academic_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    academic_search(sys.argv[1], sys.argv[2], sys.argv[3],
                    sys.argv[4] if len(sys.argv) > 4 else "general",
                    int(sys.argv[5]) if len(sys.argv) > 5 else 10)
