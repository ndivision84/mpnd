#!/usr/bin/env python3
"""patch_46o_2600_collection_done.py — завершает сбор материала."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 28 сессий ✅ | **Сбор материала ЗАВЕРШЁН**. 100% byte-perfect, исходники и манифесты готовы. | Передан в MP-BOOK. | — |"
        if "MP-BOOK-2600" in line and "|" in line:
            lines[i] = "| **MP-BOOK-2600** | Сессия 1 🔄 | **Литературная обработка**. Получены исходники и 9 MD-документов от MP-2600. | Написание глав. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Убираем из активных
    c = c.replace("- [ ] **MP-2600 (Annotation)**: Bank 1 готов. Bank 0 — 55% (28 сессий). Осталось: таблицы, equates, вычитка.\n", "")
    c = c.replace("- [ ] **MP-BOOK-2600**: Написание книги. Получен `bank0.asm`, начата работа над Частью IV (Bank 0).\n", "")
    # Обновляем завершенные
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН И ЗААРХИВИРОВАН** (2026-12-08). 24 сессии. Добавлены режимы игры (Easy/Medium/Hard). Эталонный трек. Передан в MP-DEV.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). Сбор материала для книги окончен. Исходники, манифесты и инструменты переданы в MP-BOOK-2600.")
    # Добавляем книгу в работу
    c = c.replace("## В работе\n", "## В работе\n- [ ] **MP-BOOK-2600**: Написание книги-энциклопедии (PDF). Исходники получены (28 сессий MP-2600).\n")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_46o применён успешно")
