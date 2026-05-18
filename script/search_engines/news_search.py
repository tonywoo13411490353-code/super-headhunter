#!/usr/bin/env python3
"""实时新闻搜索（NewsAPI，需 Key；或 GDELT 免Key）— 输出 Markdown"""

import sys
import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path


def news_search(query: str, project_root: str, person_name: str,
                collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "news_results.md"

    api_key = os.getenv("NEWSAPI_KEY")
    if not api_key:
        # fallback: 用 GDELT 免Key
        try:
            url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={urllib.parse.quote(query)}&format=json&maxrecords={max_results}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            articles = data.get("articles", [])[:max_results]
            md_lines = [
                f"# 搜索查询：{query}",
                f"",
                f"**来源**：GDELT",
                f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
                f"**结果数**：{len(articles)}",
                f"",
                f"---",
                f""
            ]
            for i, r in enumerate(articles):
                md_lines.append(f"## 结果 {i + 1}")
                md_lines.append(f"**标题**：{r.get('title', '')}")
                md_lines.append(f"**链接**：{r.get('url', '')}")
                md_lines.append(f"**来源媒体**：{r.get('domain', '')}")
                if r.get("seendata"):
                    md_lines.append(f"**摘要**：{r['seendata'][:500]}")
                md_lines.append("")

            out_file.write_text("\n".join(md_lines), encoding="utf-8")
            print(f"OK News (GDELT): {len(articles)} 条结果 -> {out_file}")
            return
        except Exception as e:
            md = f"# 搜索查询：{query}\n\n**来源**：News\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：NewsAPI Key 缺失，GDELT 也失败 — {e}\n"
            out_file.write_text(md, encoding="utf-8")
            print(f"WARNING News 搜索失败: {e}")
            return

    # NewsAPI
    url = f"https://newsapi.org/v2/everything?q={urllib.parse.quote(query)}&pageSize={max_results}&sortBy=relevancy&apiKey={api_key}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：NewsAPI\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING NewsAPI 失败: {e}")
        return

    articles = data.get("articles", [])

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：NewsAPI",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(articles)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(articles):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r.get('title', '')}")
        md_lines.append(f"**链接**：{r.get('url', '')}")
        md_lines.append(f"**来源媒体**：{r.get('source', {}).get('name', '')}")
        md_lines.append(f"**发布时间**：{r.get('publishedAt', '')}")
        if r.get("description"):
            md_lines.append(f"**摘要**：{r['description']}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK News (NewsAPI): {len(articles)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python news_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    news_search(sys.argv[1], sys.argv[2], sys.argv[3],
              sys.argv[4] if len(sys.argv) > 4 else "general",
              int(sys.argv[5]) if len(sys.argv) > 5 else 10)
