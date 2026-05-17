#!/usr/bin/env python3
"""通用网页搜索 + 正文抓取（基于 DDG + readability）"""

import sys
import json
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
    out_file = out_dir / "webpage_results.json"

    # 先用 DDG 获取搜索结果 URL
    search_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        req = urllib.request.Request(search_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "webpage", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Webpage 搜索失败: {e}")
        return

    import re
    links = re.findall(r'<a rel="nofollow" class="result__a" href="(.*?)">', html)

    results = []
    for url in links[:max_results]:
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
                # fallback: 提取前 800 字符文本
                text = re.sub(r'<[^>]+>', ' ', page_html)
                text = re.sub(r'\s+', ' ', text).strip()
                snippet = text[:800]

            results.append({
                "title": title,
                "url": url,
                "snippet": snippet,
                "source": "webpage",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            })
        except Exception as e:
            results.append({"title": url, "url": url, "snippet": f"抓取失败: {e}", "source": "webpage", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")})

    out_file.write_text(json.dumps({"query": query, "source": "webpage", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Webpage: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python webpage_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    webpage_search(sys.argv[1], sys.argv[2], sys.argv[3],
                   sys.argv[4] if len(sys.argv) > 4 else "general",
                   int(sys.argv[5]) if len(sys.argv) > 5 else 10)
