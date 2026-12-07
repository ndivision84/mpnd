#!/usr/bin/env python3
"""patch_46e_2600_final_archive.py — 100% архив MP-2600."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 21 ✅ | 🏁 **100% ЗАВЕРШЁН**. Статика + Byte-perfect + Аннотирование + Полная карта спрайтов. | Передан в MP-DEV. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> Архив)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Обновляем запись в завершенных
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-07). Статика, Byte-perfect, Аннотирование (4 блока логики), Полная карта спрайтов ($FB58-$FC4E). Эталонный трек.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-07). 21 сессия. Статика, Byte-perfect rebuild, Полное аннотирование. Эталонный трек. Передан в MP-DEV.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (MP-2600 -> Заархивирован)")

print("OK: patch_46e применён успешно")
