#!/usr/bin/env python3
"""学术文献搜索（Semantic Scholar API，免Key）"""

import sys
import json
import time
import urllib.request
from pathlib import Path


def academic_search(query: str, project_root: str, person_name: str,
                    collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "academic_results.json"

    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={urllib.parse.quote(query)}&limit={max_results}&fields=title,authors,year,abstract,url,citationCount,venue"
    headers = {"User-Agent": "nuwa-cas"}

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        out_file.write_text(json.dumps({"query": query, "source": "academic", "results": [{"error": str(e)}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"⚠️ Academic 失败: {e}")
        return

    results = []
    for r in data.get("data", []):
        authors = ", ".join([a.get("name", "") for a in r.get("authors", [])[:3]])
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("abstract", "")[:800],
            "source": "academic_semanticscholar",
            "authors": authors,
            "year": r.get("year", ""),
            "venue": r.get("venue", ""),
            "citations": r.get("citationCount", 0),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })

    out_file.write_text(json.dumps({"query": query, "source": "academic", "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ Academic: {len(results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python academic_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    academic_search(sys.argv[1], sys.argv[2], sys.argv[3],
                    sys.argv[4] if len(sys.argv) > 4 else "general",
                    int(sys.argv[5]) if len(sys.argv) > 5 else 10)
