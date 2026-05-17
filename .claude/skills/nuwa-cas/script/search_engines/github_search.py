#!/usr/bin/env python3
"""GitHub 代码/仓库/用户搜索（免Key，公开API限流）"""

import sys
import json
import time
import urllib.request
from pathlib import Path


def github_search(query: str, project_root: str, person_name: str,
                  collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "github_results.json"

    # 搜索仓库 + 用户 + issues
    endpoints = [
        f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=updated&per_page={max_results}",
        f"https://api.github.com/search/users?q={urllib.parse.quote(query)}&per_page={max_results}",
        f"https://api.github.com/search/issues?q={urllib.parse.quote(query)}&sort=updated&per_page={max_results}",
    ]

    all_results = []
    headers = {"User-Agent": "nuwa-cas", "Accept": "application/vnd.github.v3+json"}

    for url in endpoints:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for item in data.get("items", [])[:max_results]:
                all_results.append({
                    "title": item.get("full_name") or item.get("title") or item.get("login", ""),
                    "url": item.get("html_url", ""),
                    "snippet": item.get("description", "")[:500],
                    "source": "github",
                    "type": "repo" if "repositories" in url else ("user" if "users" in url else "issue"),
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                })
        except Exception as e:
            print(f"⚠️ GitHub {url.split('/')[5]} 失败: {e}")
            continue

    out_file.write_text(json.dumps({"query": query, "source": "github", "results": all_results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✅ GitHub: {len(all_results)} 条结果 → {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python github_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    github_search(sys.argv[1], sys.argv[2], sys.argv[3],
                  sys.argv[4] if len(sys.argv) > 4 else "general",
                  int(sys.argv[5]) if len(sys.argv) > 5 else 10)
