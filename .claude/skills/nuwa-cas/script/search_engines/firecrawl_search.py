#!/usr/bin/env python3
"""Firecrawl 搜索 + 动态页面抓取（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def firecrawl_search(query: str, project_root: str, person_name: str,
                     collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "firecrawl_results.json"

    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "firecrawl", "results": [{"error": "未设置 FIRECRAWL_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 FIRECRAWL_API_KEY，跳过")
        return

    url = "https://api.firecrawl.dev/v1/search"
    payload = json.dumps({"query": query, "limit": max_results, "scrapeOptions": {"formats": ["markdown"]}}).encode("utf-8")
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "firecrawl", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Firecrawl 失败: {e}")
        return

    results = []
    for r in data.get("data", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("markdown", "")[:1000] or r.get("description", ""),
            "source": "firecrawl",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "firecrawl", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Firecrawl: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python firecrawl_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    firecrawl_search(sys.argv[1], sys.argv[2], sys.argv[3],
                   sys.argv[4] if len(sys.argv) > 4 else "general",
                   int(sys.argv[5]) if len(sys.argv) > 5 else 10)
