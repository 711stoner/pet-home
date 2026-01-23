import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared_config import (
    APP_TITLE,
    BAD_WORDS,
    JPEG_QUALITY,
    MAX_UPLOAD_MB,
    SCENE_CONFIG,
    THEME_COLORS,
)


def indent_block(text, indent="    "):
    return "\n".join(f"{indent}{line}" if line else "" for line in text.splitlines())


def build_config_block():
    scene_json = json.dumps(SCENE_CONFIG, ensure_ascii=False, indent=2)
    bad_json = json.dumps(BAD_WORDS, ensure_ascii=False, indent=2)
    theme_json = json.dumps(THEME_COLORS, ensure_ascii=False, indent=2)
    jpeg_quality = round(JPEG_QUALITY / 100, 2)
    block = "\n".join(
        [
            "/* AUTO-CONFIG-START */",
            f"const SCENE_CONFIG = {scene_json};",
            f"const THEME_COLORS = {theme_json};",
            f"const BAD_WORDS = {bad_json};",
            f"const MAX_UPLOAD_MB = {MAX_UPLOAD_MB};",
            "const MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024;",
            f"const JPEG_QUALITY = {jpeg_quality};",
            "/* AUTO-CONFIG-END */",
        ]
    )
    return indent_block(block)


def main():
    html_path = ROOT / "index.html"
    html = html_path.read_text(encoding="utf-8")

    html = re.sub(r"<title>.*?</title>", f"<title>{APP_TITLE}</title>", html, flags=re.S)
    html = re.sub(r"<h1>.*?</h1>", f"<h1>🐾 {APP_TITLE}</h1>", html, flags=re.S)

    config_block = build_config_block()
    pattern = r"/\* AUTO-CONFIG-START \*/.*?/\* AUTO-CONFIG-END \*/"
    if not re.search(pattern, html, flags=re.S):
        raise RuntimeError("index.html missing AUTO-CONFIG markers.")
    html = re.sub(pattern, config_block, html, flags=re.S)

    html_path.write_text(html, encoding="utf-8")
    print("index.html synced.")


if __name__ == "__main__":
    main()
