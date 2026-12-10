#!/usr/bin/env python3
"""patch_46t_2600_audit_done.py — фиксирует завершение аудита (Сессия 37)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 37 сессий | **100% АУДИТ ЗАВЕРШЁН**. Скрытого кода нет (только таблицы). `LD80E` задокументирован. | Переход к уровням (A-Z). | - |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Убираем из завершенных, чтобы обновить
    c = c.replace(
        "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). 33 сессии, 342 комментария (95%+). Все JSR-цели покрыты. Передан в MP-BOOK-2600.",
        "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-11). 37 сессий, 342 комментария. Аудит пройден (скрытого кода нет). `LD80E` задокументирован. Передан в MP-BOOK-2600.\n- [ ] **MP-2600 (Levels)**: Анализ уровней (A-Z). Таблицы, эмулятор, визуальные карты."
    )
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён (MP-2600 -> Levels)")

print("OK: patch_46t применён успешно")
