#!/usr/bin/env python3
"""Exa 语义搜索（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def exa_search(query: str, project_root: str, person_name: str,
               collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "exa_results.json"

    api_key = os.getenv("EXA_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "exa", "results": [{"error": "未设置 EXA_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 EXA_API_KEY，跳过")
        return

    url = "https://api.exa.ai/search"
    payload = json.dumps({
        "query": query,
        "numResults": max_results,
        "contents": {"text": True}
    }).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-api-key": api_key}

    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "exa", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Exa 失败: {e}")
        return

    results = []
    for r in data.get("results", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("text", "")[:1000],
            "source": "exa",
            "score": r.get("score", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "exa", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Exa: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python exa_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    exa_search(sys.argv[1], sys.argv[2], sys.argv[3],
               sys.argv[4] if len(sys.argv) > 4 else "general",
               int(sys.argv[5]) if len(sys.argv) > 5 else 10)
