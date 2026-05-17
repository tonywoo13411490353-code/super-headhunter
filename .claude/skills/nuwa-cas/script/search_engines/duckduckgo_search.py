#!/usr/bin/env python3
"""DuckDuckGo 免Key搜索"""

import sys
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path


def duckduckgo_search(query: str, project_root: str, person_name: str,
                      collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "duckduckgo_results.json"

    # DDG HTML 抓取（简单实现）
    url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
    headers = {"User-Agent": "Mozilla/5.0"}

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        results = [{"error": str(e)}]
        out_file.write_text(json.dumps({"query": query, "source": "duckduckgo", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ DDG 搜索失败: {e}")
        return

    # 简单正则提取结果
    import re
    results = []
    links = re.findall(r'<a rel="nofollow" class="result__a" href="(.*?)">(.*?)</a>', html)
    snippets = re.findall(r'<a class="result__snippet">(.*?)</a>', html)

    for i, (href, title) in enumerate(links[:max_results]):
        snippet = snippets[i] if i < len(snippets) else ""
        # 清理 HTML 标签
        title = re.sub(r'<[^>]+>', '', title)
        snippet = re.sub(r'<[^>]+>', '', snippet)
        results.append({
            "title": title,
            "url": href,
            "snippet": snippet,
            "source": "duckduckgo",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "duckduckgo", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ DDG: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python duckduckgo_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    duckduckgo_search(sys.argv[1], sys.argv[2], sys.argv[3],
                      sys.argv[4] if len(sys.argv) > 4 else "general",
                      int(sys.argv[5]) if len(sys.argv) > 5 else 10)
