#!/usr/bin/env python3
"""patch_113_2600_extralife.py — документирует бонусные жизни (Extra Life)."""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/static_summary.md")
MARKER = "## 9. Бонусные жизни (Extra Life)"

CONTENT = """
## 9. Бонусные жизни (Extra Life)

По руководству, игрок получает бонусный луноход на 10 000, 30 000 и 50 000 очков.

В коде это реализовано через проверку старшего байта счёта:
*   `CMP #$01` (10 000 очков)
*   `CMP #$03` (30 000 очков) — найдено по адресу `$FA70`
*   `CMP #$05` (50 000 очков)

При достижении порога игра увеличивает счётчик жизней (переменная в Zero-Page) и, возможно, проигрывает звук.
"""

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    if MARKER in text:
        print("SKIP: уже добавлено")
        return 0

    TARGET.write_text(text + CONTENT, encoding="utf-8")
    print(f"written: {TARGET} (+{len(CONTENT)} байт)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
