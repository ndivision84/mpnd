#!/usr/bin/env python3
"""patch_46i_2600_course_map.py — фиксирует карту уровня (Сессия 25)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 25 сессий 🔄 | **Финальная проверка**. Найдена карта уровня (26 сегментов), логика Gauge. | Продолжение проверок. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> В работе, 25 сессий)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-08). 24 сессии. Добавлены режимы игры (Easy/Medium/Hard). Эталонный трек. Передан в MP-DEV.", "- [ ] **MP-2600 (Verification)**: Финальная проверка (25 сессий). Найдена карта уровня (26 сегментов). В работе.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (MP-2600 -> Verification)")

print("OK: patch_46i применён успешно")
