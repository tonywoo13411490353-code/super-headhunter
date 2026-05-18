#!/usr/bin/env python3
"""
统一搜索调度器
用法: python search_dispatcher.py <source> <query> <project_root> <person_name> [collector_id] [max_results]
"""

import sys
import subprocess
from pathlib import Path

SOURCES = {
    "tavily": "tavily_search.py",
    "brave": "brave_search.py",
    "exa": "exa_search.py",
    "duckduckgo": "duckduckgo_search.py",
    "you": "you_search.py",
    "searxng": "searxng_search.py",
    "webpage": "webpage_search.py",
    "news": "news_search.py",
    "academic": "academic_search.py",
    "github": "github_search.py",
    "reddit": "reddit_search.py",
    "bing": "bing_web_search.py",
    "serpapi": "serp_api_search.py",
    "firecrawl": "firecrawl_search.py",
    "browser": "browser_search.py",
}

def dispatch(source: str, query: str, project_root: str, person_name: str,
             collector_id: str = "general", max_results: int = 10):
    script = SOURCES.get(source)
    if not script:
        raise ValueError(f"未知搜索源: {source}. 可用: {list(SOURCES.keys())}")

    cmd = [
        sys.executable, str(Path(__file__).parent / script),
        query, project_root, person_name, collector_id, str(max_results)
    ]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("用法: python search_dispatcher.py <source> <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    dispatch(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4],
             sys.argv[5] if len(sys.argv) > 5 else "general",
             int(sys.argv[6]) if len(sys.argv) > 6 else 10)
