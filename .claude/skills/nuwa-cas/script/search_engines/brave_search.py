#!/usr/bin/env python3
"""Brave 隐私搜索（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def brave_search(query: str, project_root: str, person_name: str,
                 collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "brave_results.json"

    api_key = os.getenv("BRAVE_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "brave", "results": [{"error": "未设置 BRAVE_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 BRAVE_API_KEY，跳过")
        return

    url = f"https://api.search.brave.com/res/v1/web/search?q={urllib.parse.quote(query)}&count={max_results}"
    headers = {"Accept": "application/json", "X-Subscription-Token": api_key}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "brave", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Brave 失败: {e}")
        return

    results = []
    for r in data.get("web", {}).get("results", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("description", ""),
            "source": "brave",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "brave", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Brave: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python brave_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    brave_search(sys.argv[1], sys.argv[2], sys.argv[3],
                 sys.argv[4] if len(sys.argv) > 4 else "general",
                 int(sys.argv[5]) if len(sys.argv) > 5 else 10)
