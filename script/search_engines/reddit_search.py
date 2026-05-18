#!/usr/bin/env python3
"""Reddit 社区搜索（免Key，JSON API）— 输出 Markdown"""

import sys
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path


def reddit_search(query: str, project_root: str, person_name: str,
                  collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "reddit_results.md"

    # Reddit 搜索 JSON API
    url = f"https://www.reddit.com/search.json?q={urllib.parse.quote(query)}&sort=relevance&limit={max_results}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Reddit\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Reddit 失败: {e}")
        return

    results = []
    for post in data.get("data", {}).get("children", []):
        p = post["data"]
        results.append({
            "title": p.get("title", ""),
            "url": "https://reddit.com" + p.get("permalink", ""),
            "text": p.get("selftext", "")[:500] or p.get("body", "")[:500],
            "subreddit": p.get("subreddit", ""),
            "score": p.get("score", 0),
        })

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Reddit",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**版块**：r/{r['subreddit']}")
        md_lines.append(f"**标题**：{r['title']}")
        md_lines.append(f"**得分**：{r['score']}")
        md_lines.append(f"**链接**：{r['url']}")
        if r['text']:
            md_lines.append(f"**正文**：{r['text']}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Reddit: {len(results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python reddit_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    reddit_search(sys.argv[1], sys.argv[2], sys.argv[3],
                  sys.argv[4] if len(sys.argv) > 4 else "general",
                  int(sys.argv[5]) if len(sys.argv) > 5 else 10)
