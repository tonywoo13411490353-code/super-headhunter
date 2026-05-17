#!/usr/bin/env python3
"""SearXNG 私有化聚合搜索（需实例地址，默认用公共实例）"""

import sys
import json
import time
import urllib.request
from pathlib import Path


def searxng_search(query: str, project_root: str, person_name: str,
                   collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "searxng_results.json"

    import os
    instance = os.getenv("SEARXNG_INSTANCE", "https://search.sapti.me")  # 公共实例 fallback

    url = f"{instance}/search?q={urllib.parse.quote(query)}&format=json&pageno=1"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "searxng", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ SearXNG 失败: {e}")
        return

    results = []
    for r in data.get("results", [])[:max_results]:
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", ""),
            "source": "searxng",
            "engine": r.get("engine", ""),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "searxng", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ SearXNG: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python searxng_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    searxng_search(sys.argv[1], sys.argv[2], sys.argv[3],
                 sys.argv[4] if len(sys.argv) > 4 else "general",
                 int(sys.argv[5]) if len(sys.argv) > 5 else 10)
