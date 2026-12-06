#!/usr/bin/env python3
"""patch_46b_2600_deep_logic.py — фиксирует глубокие комментарии логики."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 18 ✅ | 100% статика + Byte-perfect + Аннотирование + Глубокая логика. Код готов к передаче в MP-DEV. | — | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    if "Глубокая логика (Сессия 8)" not in c:
        c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-06). Статика, Byte-perfect rebuild, Аннотирование, Визуальная верификация. Эталонный трек.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-06). Статика, Byte-perfect, Аннотирование, Визуал, Глубокая логика (Сессия 8). Эталонный трек.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_46b применён успешно")
