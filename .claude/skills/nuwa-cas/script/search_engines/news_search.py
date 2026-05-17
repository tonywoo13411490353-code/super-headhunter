#!/usr/bin/env python3
"""实时新闻搜索（NewsAPI，需 Key；或 GDELT 免Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def news_search(query: str, project_root: str, person_name: str,
                collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "news_results.json"

    api_key = os.getenv("NEWSAPI_KEY")
    if not api_key:
        # fallback: 用 GDELT 免Key（仅英文，结果有限）
        try:
            url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={urllib.parse.quote(query)}&format=json&maxrecords={max_results}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            results = []
            for r in data.get("articles", [])[:max_results]:
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("seendata", "")[:500],
                    "source": "news_gdelt",
                    "domain": r.get("domain", ""),
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                })
            out_file.write_text(json.dumps({"query": query, "source": "news_gdelt", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"✅ News (GDELT fallback): {len(results)} 条结果 → {out_file}")
            return
        except Exception as e:
            out_file.write_text(json.dumps({"query": query, "source": "news", "results": [{"error": f"NewsAPI Key 缺失，GDELT 也失败: {e}"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"⚠️ News 搜索失败: {e}")
            return

    # NewsAPI
    url = f"https://newsapi.org/v2/everything?q={urllib.parse.quote(query)}&pageSize={max_results}&sortBy=relevancy&apiKey={api_key}"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "news", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ NewsAPI 失败: {e}")
        return

    results = []
    for r in data.get("articles", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("description", ""),
            "source": "news_newsapi",
            "publisher": r.get("source", {}).get("name", ""),
            "published": r.get("publishedAt", ""),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "news_newsapi", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ News (NewsAPI): {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python news_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    news_search(sys.argv[1], sys.argv[2], sys.argv[3],
              sys.argv[4] if len(sys.argv) > 4 else "general",
              int(sys.argv[5]) if len(sys.argv) > 5 else 10)
