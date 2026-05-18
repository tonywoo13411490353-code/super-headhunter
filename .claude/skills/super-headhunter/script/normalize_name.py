#!/usr/bin/env python3
"""人名归一化：通过 Wikipedia 获取标准英文人物名称，返回统一人名

调用方式：
  python normalize_name.py <name> <project_root>

跨平台兼容：Windows / macOS / Linux
"""

import sys
import json
import re
import urllib.request
import urllib.parse
from pathlib import Path


def get_english_wikipedia_title(name: str) -> str:
    """
    查询 Wikipedia，返回该人物的标准英文页面标题。
    中文名称：先查中文维基页面 → 通过跨语言链接获取英文标题
    英文名称：直接查英文维基
    """
    headers = {"User-Agent": "nuwa-cas/1.0 (person-name-normalizer)"}
    has_cjk = any("一" <= c <= "鿿" for c in name)

    if has_cjk:
        # 策略A：直接查中文维基页面（精确匹配）
        url = (
            "https://zh.wikipedia.org/w/api.php"
            "?action=query&titles=" + urllib.parse.quote(name) +
            "&prop=langlinks&lllang=en&lllimit=10&redirects=1&format=json"
        )
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            pages = data.get("query", {}).get("pages", {})
            for pid in pages:
                if pid == "-1":
                    continue
                links = pages[pid].get("langlinks", [])
                for link in links:
                    if link.get("lang") == "en":
                        return link.get("*", "")
        except Exception as e:
            print(f"[Normalize] zh.wikipedia page lookup failed: {e}")

        # 策略B：中文维基搜索（模糊匹配）
        url = (
            "https://zh.wikipedia.org/w/api.php"
            "?action=query&list=search&srsearch=" + urllib.parse.quote(name) +
            "&srnamespace=0&srlimit=10&format=json"
        )
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            results = data.get("query", {}).get("search", [])
            for r in results:
                title = r.get("title", "")
                if "消歧义" in title or "列表" in title:
                    continue
                url2 = (
                    "https://en.wikipedia.org/w/api.php"
                    "?action=query&titles=" + urllib.parse.quote(title) +
                    "&prop=langlinks&lllang=en&lllimit=10&format=json"
                )
                req2 = urllib.request.Request(url2, headers=headers)
                with urllib.request.urlopen(req2, timeout=10) as resp2:
                    data2 = json.loads(resp2.read().decode("utf-8"))
                pages2 = data2.get("query", {}).get("pages", {})
                for pid2 in pages2:
                    for link in pages2[pid2].get("langlinks", []):
                        if link.get("lang") == "en":
                            en_title = link.get("*", "")
                            if "disambiguation" not in en_title.lower():
                                return en_title
        except Exception as e:
            print(f"[Normalize] zh.wikipedia search failed: {e}")

    # 英文维基搜索
    url = (
        "https://en.wikipedia.org/w/api.php"
        "?action=query&list=search&srsearch=" + urllib.parse.quote(name) +
        "&srnamespace=0&srlimit=10&format=json"
    )
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = data.get("query", {}).get("search", [])
        for r in results:
            title = r.get("title", "")
            if "(disambiguation)" in title.lower():
                continue
            if title.startswith("List of") or title.startswith("Category:"):
                continue
            if ":" in title:
                continue
            return title
    except Exception as e:
        print(f"[Normalize] en.wikipedia lookup failed: {e}")

    print(f"[Normalize] All Wikipedia lookups failed, using original name: {name}")
    return name


def sanitize(name: str) -> str:
    """转为安全目录名：字母、数字、下划线、连字符"""
    result = re.sub(r"[^a-zA-Z0-9_\-]", "_", name)
    result = re.sub(r"_+", "_", result).strip("_")
    return result if result else name


def has_valid_data(dir_name: str, project_root: str) -> bool:
    """检查目录下是否有可用的 .md 数据（非空、非失败标记）"""
    source_dir = Path(project_root) / "temp" / dir_name / "source"
    if not source_dir.exists():
        return False
    for f in source_dir.rglob("*.md"):
        text = f.read_text(encoding="utf-8", errors="ignore")
        if "## 结果 1" in text:
            return True
    return False


def resolve_name(name: str, project_root: str) -> tuple:
    """
    返回 (normalized_name, data_exists)
    1. 通过 Wikipedia 归一化名称
    2. 检查是否已有可用数据
    3. 如果原名目录有数据但归一化目录没有，自动移动数据
    """
    normalized = sanitize(get_english_wikipedia_title(name))
    name_key = sanitize(name.replace(" ", "_"))

    normalized_exists = has_valid_data(normalized, project_root)
    original_exists = has_valid_data(name_key, project_root) if name_key != normalized else False

    if normalized_exists:
        print(f"[Normalize] Data already exists for '{normalized}', skipping download")
        return normalized, True

    if original_exists and name_key != normalized:
        src = Path(project_root) / "temp" / name_key
        dst = Path(project_root) / "temp" / normalized
        if src.exists():
            try:
                src.rename(dst)
                print(f"[Normalize] Moved data: '{name_key}' -> '{normalized}'")
            except Exception as e:
                print(f"[Normalize] Failed to move data: {e}")
        return normalized, True

    print(f"[Normalize] Need to download data for '{normalized}'")
    return normalized, False


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python normalize_name.py <name> <project_root>")
        sys.exit(1)

    name = sys.argv[1]
    project_root = sys.argv[2]

    normalized, data_exists = resolve_name(name, project_root)
    print(f"Original: {name}")
    print(f"Normalized: {normalized}")
    print(f"Data exists: {data_exists}")

    # 输出 JSON 供调用方读取
    out_dir = Path(project_root) / "temp" / normalized / "source"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "normalize_info.json"
    out_file.write_text(
        json.dumps(
            {"original": name, "normalized": normalized, "data_exists": data_exists},
            ensure_ascii=False, indent=2
        ),
        encoding="utf-8"
    )
