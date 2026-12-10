#!/usr/bin/env python3
"""patch_126_2600_gfx_fix.py — исправление gfx_manifest.md (шрифт Title Screen)."""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/gfx_manifest.md")
MARKER = "## 16. Исправление: шрифт Title Screen"

CONTENT = """
## 16. Исправление: шрифт Title Screen ($FB58-$FB77)

В Сессии 7 мы ошибочно назвали `$FB58` "UFO (кадр 1)". На самом деле,
это **шрифт стартового экрана** (буквы "MOON").

### Шрифт "MOON" ($FB58-$FB77)
| Адрес | Буква | ASCII |
|-------|-------|-------|
| `$FB58` | M | `EC D1 B6 9B 80 65 3C 42` |
| `$FB60` | O | `5A 52 5A 42 3C 66 66 66` |
| `$FB68` | O | `66 66 66 66 66 66 66 66` |
| `$FB70` | N | `66 66 66 66 6F 7F 39 39` |

### UFO начинается с $FB78
| Адрес | Что это |
|-------|---------|
| `$FB78` | UFO (кадр 1) — `18 00 EE 42 4E CA 4E 00` |
| `$FB80` | UFO (кадр 2) — `60 61 63 63 67 7F 77 77` |
| `$FB88` | UFO (кадр 3) — `71 75 75 71 7F 66 66 67` |
| `$FB90` | UFO / Танк (фрагмент) — `E3 C3 C1 80 00 EE A2 EE` |

### Почему это важно
В коде `LF7E6` (Title Screen) загружает `LFB58,X` (X = 5..0) → `STA $84,Y`
для отрисовки букв "MOON". Если бы это был UFO, заставка не отображалась бы.
"""

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"SKIP: {MARKER} уже есть")
        return 0
    TARGET.write_text(text + CONTENT, encoding="utf-8")
    print(f"written: {TARGET} (+{len(CONTENT)} байт)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
