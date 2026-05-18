#!/usr/bin/env python3
"""Exa 语义搜索（需 API Key）— 输出 Markdown"""

import sys
import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path


def exa_search(query: str, project_root: str, person_name: str,
               collector_id: str = "general", max_results: int = 10):
    out_dir = Path(project_root) / "temp" / person_name / "source" / collector_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "exa_results.md"

    api_key = os.getenv("EXA_API_KEY")
    if not api_key:
        md = f"# 搜索查询：{query}\n\n**来源**：Exa\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：未设置 EXA_API_KEY\n"
        out_file.write_text(md, encoding="utf-8")
        print("WARNING 未设置 EXA_API_KEY，跳过")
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
        md = f"# 搜索查询：{query}\n\n**来源**：Exa\n**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}\n**状态**：失败 — {e}\n"
        out_file.write_text(md, encoding="utf-8")
        print(f"WARNING Exa 失败: {e}")
        return

    results = data.get("results", [])

    md_lines = [
        f"# 搜索查询：{query}",
        f"",
        f"**来源**：Exa",
        f"**时间**：{time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**结果数**：{len(results)}",
        f"",
        f"---",
        f""
    ]

    for i, r in enumerate(results):
        md_lines.append(f"## 结果 {i + 1}")
        md_lines.append(f"**标题**：{r.get('title', '')}")
        md_lines.append(f"**链接**：{r.get('url', '')}")
        md_lines.append(f"**相关度**：{r.get('score', 0):.4f}")
        if r.get("text"):
            md_lines.append(f"**正文**：{r['text'][:1000]}")
        md_lines.append("")

    out_file.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"OK Exa: {len(results)} 条结果 -> {out_file}")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python exa_search.py <query> <project_root> <person_name> [collector_id] [max_results]")
        sys.exit(1)
    exa_search(sys.argv[1], sys.argv[2], sys.argv[3],
               sys.argv[4] if len(sys.argv) > 4 else "general",
               int(sys.argv[5]) if len(sys.argv) > 5 else 10)
