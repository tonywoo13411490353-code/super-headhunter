#!/usr/bin/env python3
"""从视频文件提取音频。输出到 <项目根目录>/temp/<蒸馏人名>/source/audio/"""

import sys
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def extract_audio(video_path: str, project_root: str, person_name: str, output_format: str = "mp3") -> Path:
    """使用 ffmpeg 提取视频音频。"""
    video = Path(video_path)
    out_path = Path(project_root) / "temp" / person_name / "source" / "audio"
    out_path.mkdir(parents=True, exist_ok=True)

    out_file = out_path / f"{video.stem}.{output_format}"
    cmd = [
        "ffmpeg", "-y", "-i", str(video),
        "-vn", "-acodec", "libmp3lame" if output_format == "mp3" else "aac",
        "-q:a", "2", str(out_file)
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_file


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python extract_audio.py <video_file> <project_root> <person_name> [format]")
        sys.exit(1)
    video, root, name, fmt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "mp3"
    result = extract_audio(video, root, name, fmt)
    print(f"已提取: {result}")
