#!/usr/bin/env python3
"""SerpAPI 标准 SERP 结果搜索（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def serpapi_search(query: str, project_root: str, person_name: str,
                   collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "serpapi_results.json"

    api_key = os.getenv("SERPAPI_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "serpapi", "results": [{"error": "未设置 SERPAPI_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 SERPAPI_KEY，跳过")
        return

    url = f"https://serpapi.com/search.json?q={urllib.parse.quote(query)}&num={max_results}&api_key={api_key}"

    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "serpapi", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ SerpAPI 失败: {e}")
        return

    results = []
    for r in data.get("organic_results", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("link", ""),
            "snippet": r.get("snippet", ""),
            "source": "serpapi",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "serpapi", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ SerpAPI: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python serp_api_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    serpapi_search(sys.argv[1], sys.argv[2], sys.argv[3],
                   sys.argv[4] if len(sys.argv) > 4 else "general",
                   int(sys.argv[5]) if len(sys.argv) > 5 else 10)
