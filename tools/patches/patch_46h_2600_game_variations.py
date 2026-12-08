#!/usr/bin/env python3
"""patch_46h_2600_game_variations.py — фиксирует режимы игры (Сессия 24)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 24 сессии ✅ | 🏁 **100% ЗАВЕРШЁН**. Статика, Byte-perfect, Аннотирование, Спрайты, Механика, Режимы игры. | Передан в MP-DEV. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 24 сессии)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-07). 23 сессии. Добавлена игровая механика и таблица очков. Эталонный трек. Передан в MP-DEV.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-08). 24 сессии. Добавлены режимы игры (Easy/Medium/Hard). Эталонный трек. Передан в MP-DEV.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (24 сессии, Game variations)")

print("OK: patch_46h применён успешно")
