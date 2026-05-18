#!/usr/bin/env python3
"""抓取网页文章正文。输出到 <项目根目录>/temp/<蒸馏人名>/source/articles/"""

import sys
import re
import requests
from pathlib import Path
from urllib.parse import urlparse

sys.stdout.reconfigure(encoding="utf-8")


def fetch_article(url: str, project_root: str, person_name: str) -> Path:
    """抓取 URL 正文，提取标题+内容，保存为 Markdown。"""
    try:
        from readability import Document
    except ImportError:
        raise ImportError("请先安装 readability-lxml: pip install readability-lxml")

    out_path = Path(project_root) / "temp" / person_name / "source" / "articles"
    out_path.mkdir(parents=True, exist_ok=True)

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()

    doc = Document(resp.text)
    title = doc.title() or "未命名文章"
    content = doc.summary() or ""

    content = re.sub(r"<[^>]+>", "", content)
    content = re.sub(r"\s+\n", "\n", content)

    domain = urlparse(url).netloc.replace(".", "_")
    filename = re.sub(r"[^\w\-一-鿿]", "_", title)[:50]
    out_file = out_path / f"{domain}_{filename}.md"

    md_content = f"# {title}\n\n> 来源: {url}\n> 抓取时间: 2026-05-16\n\n{content}"
    out_file.write_text(md_content, encoding="utf-8")
    print(f"已抓取: {out_file} ({len(content)} 字符)")
    return out_file


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python fetch_article.py <URL> <project_root> <person_name>")
        sys.exit(1)
    url, root, name = sys.argv[1], sys.argv[2], sys.argv[3]
    fetch_article(url, root, name)
