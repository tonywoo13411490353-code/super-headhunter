#!/usr/bin/env python3
"""将 SRT/VTT 字幕清洗为纯文本。输出到同目录 .txt"""

import sys
import re
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def srt_to_transcript(srt_path: str, output_path: str = None) -> Path:
    """清洗字幕文件，去除时间戳、序号、重复行。"""
    srt = Path(srt_path)
    if output_path is None:
        output_path = srt.with_suffix(".txt")
    else:
        output_path = Path(output_path)

    content = srt.read_text(encoding="utf-8", errors="replace")
    content = re.sub(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}", "", content)
    content = re.sub(r"^\d+\s*$", "", content, flags=re.MULTILINE)
    content = re.sub(r"^WEBVTT.*", "", content, flags=re.MULTILINE)
    content = re.sub(r"<[^>]+>", "", content)
    lines = [line.strip() for line in content.splitlines() if line.strip()]

    deduped = []
    for line in lines:
        if not deduped or line != deduped[-1]:
            deduped.append(line)

    text = "\n".join(deduped)
    output_path.write_text(text, encoding="utf-8")
    print(f"已清洗: {output_path} ({len(deduped)} 行)")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python srt_to_transcript.py <srt_file> [output_txt]")
        sys.exit(1)
    srt, out = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    srt_to_transcript(srt, out)
