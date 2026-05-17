#!/usr/bin/env python3
"""必应全网搜索（需 Bing Search API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def bing_search(query: str, project_root: str, person_name: str,
                collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "bing_results.json"

    api_key = os.getenv("BING_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "bing", "results": [{"error": "未设置 BING_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 BING_API_KEY，跳过")
        return

    url = f"https://api.bing.microsoft.com/v7.0/search?q={urllib.parse.quote(query)}&count={max_results}"
    headers = {"Ocp-Apim-Subscription-Key": api_key}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "bing", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Bing 失败: {e}")
        return

    results = []
    for r in data.get("webPages", {}).get("value", []):
        results.append({
            "title": r.get("name", ""),
            "url": r.get("url", ""),
            "snippet": r.get("snippet", ""),
            "source": "bing",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "bing", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Bing: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python bing_web_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    bing_search(sys.argv[1], sys.argv[2], sys.argv[3],
                sys.argv[4] if len(sys.argv) > 4 else "general",
                int(sys.argv[5]) if len(sys.argv) > 5 else 10)
