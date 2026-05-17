#!/usr/bin/env python3
"""下载 B站 视频字幕。输出到 <项目根目录>/temp/<蒸馏人名>/source/transcripts/"""

import sys
import json
import re
import requests
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def download_bilibili_subtitles(bvid: str, project_root: str, person_name: str) -> Path:
    """通过 B站 API 获取视频字幕。"""
    out_path = Path(project_root) / "temp" / person_name / "source" / "transcripts"
    out_path.mkdir(parents=True, exist_ok=True)

    info_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    resp = requests.get(info_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    if data.get("code", 0) != 0:
        raise RuntimeError(f"B站 API 错误: {data.get('message', '未知错误')}")

    cid = data.get("data", {}).get("cid")
    if not cid:
        raise RuntimeError(f"无法获取视频 {bvid} 的 cid")

    subtitle_url = f"https://api.bilibili.com/x/player/wbi/v2?cid={cid}&bvid={bvid}"
    resp = requests.get(subtitle_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    resp.raise_for_status()
    sub_data = resp.json()

    if sub_data.get("code", 0) != 0:
        raise RuntimeError(f"B站字幕 API 错误: {sub_data.get('message', '未知错误')}")

    subtitles = sub_data.get("data", {}).get("subtitle", {}).get("subtitles", [])
    if not subtitles:
        raise RuntimeError(f"视频 {bvid} 无可用字幕")

    sub = subtitles[0]
    sub_url = sub.get("subtitle_url")
    if not sub_url:
        raise RuntimeError(f"字幕 URL 为空")
    if sub_url.startswith("//"):
        sub_url = "https:" + sub_url
    elif not sub_url.startswith("http"):
        sub_url = "https://" + sub_url

    sub_resp = requests.get(sub_url, timeout=10)
    sub_resp.raise_for_status()
    sub_json = sub_resp.json()

    body = sub_json.get("body", [])
    if not body:
        raise RuntimeError(f"字幕内容为空")

    srt_lines = []
    for i, item in enumerate(body, 1):
        start = item.get("from", 0)
        end = item.get("to", 0)
        content = item.get("content", "")
        srt_lines.append(f"{i}\n{start:.3f} --> {end:.3f}\n{content}\n")

    out_file = out_path / f"{bvid}.srt"
    out_file.write_text("\n".join(srt_lines), encoding="utf-8")
    return out_file


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python download_bilibili_subtitles.py <BV号/B站URL> <project_root> <person_name>")
        sys.exit(1)
    raw, root, name = sys.argv[1], sys.argv[2], sys.argv[3]
    bvid = re.search(r"BV[0-9A-Za-z]{10}", raw)
    if not bvid:
        raise ValueError(f"无法解析 B站 BV 号: {raw}")
    result = download_bilibili_subtitles(bvid.group(0), root, name)
    print(f"已保存: {result}")
