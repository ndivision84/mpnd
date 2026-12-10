#!/usr/bin/env python3
"""patch_46n_2600_session28.py — фиксирует сессию 28 (bank0)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 28 сессий 🔄 | **Аннотирование**. Bank 0 разобран на 55%. Добавлены Init, Audio, BCD, таблицы. | Финальная вычистка (Сессия 29). | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 28 сессий)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [ ] **MP-2600 (Annotation)**: Bank 1 готов (27 сессий). Осталось: Bank 0 + таблицы. Оценка: 20-25 часов.", "- [ ] **MP-2600 (Annotation)**: Bank 1 готов. Bank 0 — 55% (28 сессий). Осталось: таблицы, equates, вычитка.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (MP-2600 -> Annotation 28)")

print("OK: patch_46n применён успешно")
