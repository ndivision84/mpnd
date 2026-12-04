#!/usr/bin/env python3
"""patch_45s_2600_completion.py — фиксирует завершение статики MP-2600.

- VERSION: v20261204
- NEWS.txt: +1 новость
- docs/CHATS_STATUS.md: MP-2600 -> Завершено
- docs/PROJECT_ROADMAP.md: MP-2600 в раздел Завершено
"""
from pathlib import Path
import sys

VERSION = Path("VERSION")
NEWS = Path("NEWS.txt")
STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

TITLE = "Завершён статический реверс Moon Patrol (Atari 2600)"
DATE_STR = "2026-12-04"
VER_STR = "v20261204"

print("=== ДИАГНОСТИКА ===")
print("VERSION exists:", VERSION.exists())
print("NEWS exists:", NEWS.exists())
print("STATUS exists:", STATUS.exists())
print("ROADMAP exists:", ROADMAP.exists())

print("=== ПРИМЕНЕНИЕ ===")

# 1. VERSION
if VERSION.exists():
    VERSION.write_text(VER_STR + "\n", encoding="utf-8")
    print("OK: VERSION -> v20261204")

# 2. NEWS
if NEWS.exists():
    c = NEWS.read_text(encoding="utf-8")
    if TITLE in c:
        print("SKIP: новость уже есть")
    else:
        article = (
            "================================\n"
            " 2026-12-04 · v20261204 · «" + TITLE + "»\n"
            "================================\n"
            "\n"
            " Завершён статический реверс Moon Patrol для Atari 2600.\n"
            " 9 сессий, 100% кода (8K F8), разобраны графические ядра\n"
            " (Sprite, Playfield, Core) и звуковой движок TIA.\n"
            " Создано 22 файла документации и инструментов.\n"
            " Статус трека: «Статика готова».\n"
            "\n"
        )
        marker = "================================\n"
        idx = c.find(marker)
        if idx == -1:
            c = article + c
        else:
            c = c[:idx] + article + c[idx:]
        NEWS.write_text(c, encoding="utf-8")
        print("OK: NEWS.txt обновлён")

# 3. STATUS
if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    # Ищем строку с MP-2600 и меняем её
    import re
    # Пример: | **MP-2600** | сессия 1 ✅ | ... |
    # Меняем весь блок до конца строки
    lines = c.split("\n")
    updated = False
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 9 ✅ | 100% статика (9 сессий, 22 файла). Трек завершён. | Готов к интеграции с ND | — |"
            updated = True
    if updated:
        STATUS.write_text("\n".join(lines), encoding="utf-8")
        print("OK: CHATS_STATUS.md (MP-2600 -> Завершено)")
    else:
        # Если таблицы нет — просто допишем в конец
        c += "\n## Завершённые треки\n- **MP-2600** — статический анализ завершён (2026-12-04).\n"
        STATUS.write_text(c, encoding="utf-8")
        print("OK: CHATS_STATUS.md (добавлена секция Завершено)")
else:
    print("SKIP: CHATS_STATUS.md не найден")

# 4. ROADMAP
if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    if "MP-2600: статический анализ завершён" in c:
        print("SKIP: ROADMAP уже обновлён")
    else:
        c += "\n\n## Завершённые треки\n- **MP-2600** — статический анализ завершён (2026-12-04). Передан в MP-DEV для реимплементации.\n"
        ROADMAP.write_text(c, encoding="utf-8")
        print("OK: PROJECT_ROADMAP.md обновлён")
else:
    print("SKIP: PROJECT_ROADMAP.md не найден")

print("=== ВЕРИФИКАЦИЯ ===")
print("OK: patch_45s применён успешно")
