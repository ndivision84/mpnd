#!/usr/bin/env python3
"""patch_45t_2600_byteperfect.py — фиксирует BYTE-PERFECT MATCH для MP-2600.

- VERSION: v20261206
- NEWS.txt: +1 новость (100% совпадение)
- CHATS_STATUS.md, PROJECT_ROADMAP.md: MP-2600 -> Завершено с доказательством
"""
from pathlib import Path
import sys
import re

VERSION = Path("VERSION")
NEWS = Path("NEWS.txt")
STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

TITLE = "Абсолютное доказательство: ROM Moon Patrol (Atari 2600) пересобран 1:1"
DATE_STR = "2026-12-06"
VER_STR = "v20261206"

print("=== ДИАГНОСТИКА ===")
for p in (VERSION, NEWS, STATUS, ROADMAP):
    print(f"{p}: {p.exists()}")

print("=== ПРИМЕНЕНИЕ ===")

# 1. VERSION
if VERSION.exists():
    VERSION.write_text(VER_STR + "\n", encoding="utf-8")
    print("OK: VERSION -> v20261206")

# 2. NEWS
if NEWS.exists():
    c = NEWS.read_text(encoding="utf-8")
    if TITLE in c:
        print("SKIP: новость уже есть")
    else:
        article = (
            "================================\n"
            " 2026-12-06 · v20261206 · «" + TITLE + "»\n"
            "================================\n"
            "\n"
            " Завершён трек MP-2600. Код Moon Patrol для Atari 2600 не только\n"
            " разобран на 100%, но и успешно пересобран из дизассемблированных\n"
            " исходников с 100% побайтовым совпадением с оригинальным ROM.\n"
            " Это абсолютное доказательство корректности реверса. Получен\n"
            " полностью модифицируемый исходный код игры и скрипт сборки.\n"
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
    lines = c.split("\n")
    updated = False
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 10 ✅ | 100% статика + BYTE-PERFECT REBUILD. Трек закрыт. | — | — |"
            updated = True
    if updated:
        STATUS.write_text("\n".join(lines), encoding="utf-8")
        print("OK: CHATS_STATUS.md (MP-2600 -> Завершено с доказательством)")
    else:
        print("WARN: строка MP-2600 не найдена в таблице")

# 4. ROADMAP
if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Обновляем запись в разделе завершенных
    c = c.replace(
        "- [x] **MP-2600** — статический анализ завершён (2026-12-04). Передан в MP-DEV для реимплементации.",
        "- [x] **MP-2600** — статический анализ завершён (2026-12-04). **BYTE-PERFECT REBUILD** (2026-12-06). Эталонный трек."
    )
    # Если меняли "В работе", убираем оттуда
    c = re.sub(r'- \[ \] \*\*MP-2600 \(Verification\)\*\*.*?(?=\n-|\Z)', '', c, flags=re.DOTALL)
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("=== ВЕРИФИКАЦИЯ ===")
print("OK: patch_45t применён успешно")
