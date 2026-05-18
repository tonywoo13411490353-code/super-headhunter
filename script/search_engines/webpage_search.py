#!/usr/bin/env python3
"""通用网页搜索 + 正文抓取（基于 DDG + readability）— 输出 Markdown"""

import sys
import time
import urllib.request
import urllib.parse
from pathlib import Path

try:
    from readability import Document
except ImportError:
    Document = None


def webpage_search(query: str, project_root: str, person_name: str,
                   collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "webpage_results.md"

    # 先用 DDG 获取搜索结果 URL
    search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        req = urllib.request.Request(search_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        md = f"# 搜索查询：{query}\n\n**来源**：Webpage\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Webpage 搜索失败: {e}")
        return

    import re
    links = re.findall(r'<a rel="nofollow" class="result__a" href="(.*?)">', html)

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Webpage（正文抓取）",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(links[:max_results])}",
        f"",
        f"---",
        f""
    ]

    for i, url in enumerate(links[:max_results]):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                page_html = resp.read().decode("utf-8", errors="ignore")

            title = re.search(r'<title>(.*?)</title>', page_html, re.I)
            title = title.group(1).strip() if title else url

            snippet = ""
            if Document:
                doc = Document(page_html)
                snippet = re.sub(r'<[^>]+>', '', doc.summary())[:800]
            else:
                text = re.sub(r'<[^>]+>', ' ', page_html)
                text = re.sub(r'\s+', ' ', text).strip()
                snippet = text[:800]

            md_lines.append(f"## 结果 {i + 1}")
            md_lines.append(f"**标题**：{title}")
            md_lines.append(f"**链接**：{url}")
            if snippet:
                md_lines.append(f"**正文摘要**：{snippet}")
            else:
                md_lines.append(f"**正文摘要**：（提取失败）")
            md_lines.append("")

        except Exception as e:
            md_lines.append(f"## 结果 {i + 1}")
            md_lines.append(f"**链接**：{url}")
            md_lines.append(f"**状态**：抓取失败 — {e}")
            md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Webpage: {len(links[:max_results])} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python webpage_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    webpage_search(sys.argv[1], sys.argv[2], sys.argv[3],
                   sys.argv[4] if len(sys.argv) > 4 else "general",
                   int(sys.argv[5]) if len(sys.argv) > 5 else 10)
