#!/usr/bin/env python3
"""下载 YouTube 视频字幕。输出到 <项目根目录>/temp/<蒸馏人名>/source/transcripts/"""

import sys
import re
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def download_subtitles(youtube_url: str, project_root: str, person_name: str) -> Path:
    """使用 yt-dlp 下载 YouTube 字幕，回退到 whisper 转录。"""
    out_path = Path(project_root) / "temp" / person_name / "source" / "transcripts"
    out_path.mkdir(parents=True, exist_ok=True)

    video_id = re.search(r"(?:v=|/)([0-9A-Za-z_-]{11})", youtube_url)
    if not video_id:
        raise ValueError(f"无法解析 YouTube URL: {youtube_url}")
    vid = video_id.group(1)

    langs = ["zh-CN", "zh", "en", "ja", "auto"]
    for lang in langs:
        cmd = [
            "yt-dlp", "--skip-download", "--write-subs",
            "--sub-langs", lang, "--convert-subs", "srt",
            "-o", str(out_path / f"{vid}.%(ext)s"),
            youtube_url
        ]
        try:
            subprocess.run(cmd, capture_output=True, timeout=60)
            srt_file = out_path / f"{vid}.{lang}.srt"
            if srt_file.exists():
                return srt_file
        except Exception:
            continue

    # 回退：下载音频转录
    print("[WARN] 字幕下载失败，回退到音频转录...")
    audio_path = out_path / f"{vid}.mp3"
    subprocess.run([
        "yt-dlp", "-f", "bestaudio", "--extract-audio",
        "--audio-format", "mp3", "-o", str(audio_path), youtube_url
    ], capture_output=True, timeout=120)

    if audio_path.exists():
        from transcribe import transcribe_audio
        txt_path = out_path / f"{vid}_whisper.txt"
        transcribe_audio(str(audio_path), str(txt_path))
        return txt_path

    raise RuntimeError(f"无法获取 {youtube_url} 的字幕或音频")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python download_subtitles.py <YouTube_URL> <project_root> <person_name>")
        sys.exit(1)
    url, root, name = sys.argv[1], sys.argv[2], sys.argv[3]
    result = download_subtitles(url, root, name)
    print(f"已保存: {result}")
