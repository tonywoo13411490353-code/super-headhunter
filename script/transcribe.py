#!/usr/bin/env python3
"""音频转录。输出到 <项目根目录>/temp/<蒸馏人名>/source/transcripts/"""

import sys
import os
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def transcribe_audio(audio_path: str, project_root: str, person_name: str, model: str = "base") -> Path:
    """使用 OpenAI Whisper 转录音频。"""
    try:
        import whisper
    except ImportError:
        raise ImportError("请先安装 whisper: pip install openai-whisper")

    audio = Path(audio_path)
    out_path = Path(project_root) / "temp" / person_name / "source" / "transcripts"
    out_path.mkdir(parents=True, exist_ok=True)
    output_path = out_path / f"{audio.stem}.txt"

    print(f"[INFO] 加载 Whisper 模型: {model} ...")
    m = whisper.load_model(model)

    print(f"[INFO] 转录中: {audio} ...")
    result = m.transcribe(str(audio), language="zh" if "zh" in str(audio) else None)

    text = result["text"]
    output_path.write_text(text, encoding="utf-8")
    print(f"已保存: {output_path} ({len(text)} 字符)")
    return output_path


def transcribe_with_api(audio_path: str, project_root: str, person_name: str, api_key: str = None) -> Path:
    """使用 OpenAI API 转录。"""
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("请先安装 openai: pip install openai")

    client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
    if not client.api_key:
        raise RuntimeError("未设置 OPENAI_API_KEY")

    audio = Path(audio_path)
    out_path = Path(project_root) / "temp" / person_name / "source" / "transcripts"
    out_path.mkdir(parents=True, exist_ok=True)
    output_path = out_path / f"{audio.stem}.txt"

    with open(audio, "rb") as f:
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="text"
        )

    output_path.write_text(transcript, encoding="utf-8")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python transcribe.py <audio_file> <project_root> <person_name> [model_size]")
        sys.exit(1)
    audio, root, name, model = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "base"
    transcribe_audio(audio, root, name, model)
