#!/usr/bin/env python3
"""Tavily AI 智能搜索（需 API Key）"""

import sys
import json
import os
import time
import urllib.request
from pathlib import Path


def tavily_search(query: str, project_root: str, person_name: str,
                  collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "tavily_results.json"

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        out_file.write_text(json.dumps({"query": query, "source": "tavily", "results": [{"error": "未设置 TAVILY_API_KEY"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("⚠️ 未设置 TAVILY_API_KEY，跳过")
        return

    url = "https://api.tavily.com/search"
    payload = json.dumps({
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": max_results,
        "include_answer": True
    }).encode("utf-8")

    headers = {"Content-Type": "application/json"}
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "tavily", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Tavily 失败: {e}")
        return

    results = []
    for r in data.get("results", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", "")[:1000],
            "source": "tavily",
            "score": r.get("score", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    # 加入 AI 总结
    answer = data.get("answer", "")
    if answer:
        results.insert(0, {"title": "[Tavily AI 总结]", "url": "", "snippet": answer, "source": "tavily", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")})

    out_file.write_text(json.dumps({"query": query, "source": "tavily", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Tavily: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python tavily_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    tavily_search(sys.argv[1], sys.argv[2], sys.argv[3],
                  sys.argv[4] if len(sys.argv) > 4 else "general",
                  int(sys.argv[5]) if len(sys.argv) > 5 else 10)
