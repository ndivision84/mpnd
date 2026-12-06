#!/usr/bin/env python3
"""patch_45y_2600_annotate_done.py — фиксирует завершение аннотирования MP-2600."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 15 ✅ | 100% статика + BYTE-PERFECT REBUILD + Аннотирование. Исходники готовы к модификации. | — | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Удаляем из "В работе"
    c = c.replace("- [ ] **MP-2600 (Annotation)**: Bank 0 ✅. Bank 1 таблицы/векторы ✅. Логика (LF54C-LF9A6) — Сессия 5 (финальная).\n", "")
    # Добавляем в "Завершенные", если еще нет
    if "Аннотирование завершено" not in c:
        c = c.replace("- [x] **MP-2600** — статический анализ завершён (2026-12-04). **BYTE-PERFECT REBUILD** (2026-12-06). Эталонный трек.", "- [x] **MP-2600** — статический анализ завершён (2026-12-04). **BYTE-PERFECT REBUILD** (2026-12-06). **Аннотирование завершено** (2026-12-06). Эталонный трек.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_45y применён успешно")
