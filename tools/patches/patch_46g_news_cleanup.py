#!/usr/bin/env python3
"""patch_46g_news_cleanup.py — удаляет старые новости и добавляет новую."""
from pathlib import Path
import re
import sys

NEWS = Path("NEWS.txt")
VERSION = Path("VERSION")

KILL_TITLES = [
    "Sega Mega Drive: внешняя версия Moon Patrol",
    "Browser: браузерная версия Moon Patrol",
    "Wiki пополнен: Sega MD и Browser",
    "Atari 2600: сравнение EU/US ревизий",
    "Dendy: FCEUX 2.7.0 — основной эмулятор",
    "Порты: Dendy (Famicom/NES) и УКНЦ",
    "ZX: новые инструменты, версия в работе"
]

print("=== ПРИМЕНЕНИЕ ===")

if not NEWS.exists():
    print("FAIL: NEWS.txt не найден")
    sys.exit(1)

content = NEWS.read_text(encoding="utf-8")
blocks = re.split(r"(?=^================================$)", content, flags=re.MULTILINE)

new_blocks = []
removed = 0
for block in blocks:
    if not block.strip(): continue
    m = re.search(r"«(.*?)»", block)
    if m and m.group(1) in KILL_TITLES:
        print(f"  Удалено: {m.group(1)}")
        removed += 1
        continue
    new_blocks.append(block)

print(f"Всего удалено: {removed} новостей")

new_article = """================================
 2026-12-07 · v20261207 · «Wiki-движок обновлён, добавлены ссылки на версии»
================================

 Обновили wiki-движок и добавили ссылки на версии игры для
 Sega Mega Drive, Browser и Commodore 64.
"""

final_content = new_article + "\n" + "\n".join(new_blocks)
NEWS.write_text(final_content, encoding="utf-8")
print("OK: NEWS.txt обновлён")

if VERSION.exists():
    VERSION.write_text("v20261207\n", encoding="utf-8")
    print("OK: VERSION -> v20261207")

print("OK: patch_46g применён успешно")
