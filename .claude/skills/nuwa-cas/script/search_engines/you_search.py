#!/usr/bin/env python3
"""You.com 通用实时搜索（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def you_search(query: str, project_root: str, person_name: str,
               collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "you_results.json"

    api_key = os.getenv("YOU_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "you", "results": [{"error": "未设置 YOU_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 YOU_API_KEY，跳过")
        return

    url = f"https://api.ydc-index.io/search?query={urllib.parse.quote(query)}"
    headers = {"X-API-Key": api_key}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "you", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ You 失败: {e}")
        return

    results = []
    for r in data.get("hits", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("snippets", [""])[0] if r.get("snippets") else "",
            "source": "you",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "you", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ You: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python you_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    you_search(sys.argv[1], sys.argv[2], sys.argv[3],
               sys.argv[4] if len(sys.argv) > 4 else "general",
               int(sys.argv[5]) if len(sys.argv) > 5 else 10)
