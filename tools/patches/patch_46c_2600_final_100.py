#!/usr/bin/env python3
"""patch_46c_2600_final_100.py — 100% финал MP-2600 (Сессия 15)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 15 ✅ | 100% статика + Byte-perfect + Аннотирование (4 блока логики). Эталон. | — | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    if "Глубокая логика (Сессия 8)" in c:
        c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-06). Статика, Byte-perfect, Аннотирование, Визуал, Глубокая логика (Сессия 8). Эталонный трек.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-07). Статика, Byte-perfect, Аннотирование (4 блока логики), Визуал. Эталонный трек.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_46c применён успешно")
