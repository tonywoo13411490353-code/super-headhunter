#!/usr/bin/env python3
"""下载播客音频。输出到 <项目根目录>/temp/<蒸馏人名>/source/audio/"""

import sys
import re
import requests
import xml.etree.ElementTree as ET
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def download_podcast(feed_url: str, project_root: str, person_name: str, episode_title_keyword: str = None) -> Path:
    """从 RSS feed 下载指定播客单集。"""
    out_path = Path(project_root) / "temp" / person_name / "source" / "audio"
    out_path.mkdir(parents=True, exist_ok=True)

    resp = requests.get(feed_url, timeout=15)
    resp.raise_for_status()

    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError as e:
        raise RuntimeError(f"RSS 解析失败: {e}")

    items = root.findall(".//item")
    target = None

    if episode_title_keyword:
        keyword_lower = episode_title_keyword.lower()
        for item in items:
            title = item.find("title")
            if title is not None and title.text and keyword_lower in title.text.lower():
                target = item
                break
    else:
        target = items[0] if items else None

    if not target:
        raise RuntimeError(f"未找到匹配 '{episode_title_keyword}' 的播客单集")

    enclosure = target.find("enclosure")
    if enclosure is None:
        raise RuntimeError("RSS 中无音频文件")

    audio_url = enclosure.get("url")
    if not audio_url:
        raise RuntimeError("音频 URL 为空")

    title_elem = target.find("title")
    title = title_elem.text if title_elem is not None and title_elem.text else "unknown"
    safe_title = title.replace(" ", "_").replace("/", "-")
    ext = Path(audio_url).suffix or ".mp3"
    out_file = out_path / f"{safe_title}{ext}"

    r = requests.get(audio_url, stream=True, timeout=60)
    r.raise_for_status()
    with open(out_file, "wb") as f:
        for chunk in r.iter_content(chunk_size=8192):
            f.write(chunk)

    return out_file


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python download_podcast.py <RSS_URL> <project_root> <person_name> [episode_keyword]")
        sys.exit(1)
    feed, root, name = sys.argv[1], sys.argv[2], sys.argv[3]
    keyword = sys.argv[4] if len(sys.argv) > 4 else None
    result = download_podcast(feed, root, name, keyword)
    print(f"已保存: {result}")
