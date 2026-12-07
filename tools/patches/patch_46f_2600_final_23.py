#!/usr/bin/env python3
"""patch_46f_2600_final_23.py — 100% архив MP-2600 (23 сессии)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 23 сессии ✅ | 🏁 **100% ЗАВЕРШЁН**. Статика, Byte-perfect, Аннотирование, Спрайты, Механика. | Передан в MP-DEV. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 23 сессии)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-07). 21 сессия. Статика, Byte-perfect rebuild, Полное аннотирование. Эталонный трек. Передан в MP-DEV.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-07). 23 сессии. Добавлена игровая механика и таблица очков. Эталонный трек. Передан в MP-DEV.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (23 сессии, Game Mechanics)")

print("OK: patch_46f применён успешно")
