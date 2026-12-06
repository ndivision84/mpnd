#!/usr/bin/env python3
"""patch_45x_2600_annotate4.py — обновляет статусы MP-2600 (Аннотирование: Сессия 4)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 10 ✅ | 100% статика + BYTE-PERFECT REBUILD. | Аннотирование: Bank 0 ✅, Bank 1 (Таблицы/Векторы) ✅. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace(
        "- [ ] **MP-2600 (Annotation)**: Bank 0 ✅. Bank 1 мета/ZP ✅ (81 коммент). Таблицы данных и векторы — Сессия 4.",
        "- [ ] **MP-2600 (Annotation)**: Bank 0 ✅. Bank 1 таблицы/векторы ✅. Логика (LF54C-LF9A6) — Сессия 5 (финальная)."
    )
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_45x применён успешно")
