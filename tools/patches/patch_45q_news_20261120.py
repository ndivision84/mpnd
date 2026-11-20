#!/usr/bin/env python3
"""patch_45q_news_20261120.py — 7 новостей за 2026-11-11..20.

1. 2026-11-20 Sega Mega Drive (ShinobiZ)
2. 2026-11-20 Browser (gushavi)
3. 2026-11-20 Wiki пополнен
4. 2026-11-19 Atari 2600 EU/US
5. 2026-11-11 ZX эталонный реверс
6. 2026-11-11 UKNC: eCat 4.5.0 + wdigger/uknc v0.1.8
7. 2026-11-11 Dendy: FCEUX 2.7.0

Идемпотентно: если все 7 заголовков уже есть — SKIP.
"""
from pathlib import Path
import sys

NEWS = Path("NEWS.txt")

TITLES = [
    ("2026-11-20", "Sega Mega Drive: внешняя версия Moon Patrol"),
    ("2026-11-20", "Browser: браузерная версия Moon Patrol"),
    ("2026-11-20", "Wiki пополнен: Sega MD и Browser"),
    ("2026-11-19", "Atari 2600: сравнение EU/US ревизий"),
    ("2026-11-11", "ZX: найден эталонный полный реверс"),
    ("2026-11-11", "UKNC: eCat 4.5.0 + GCC-тулчейн"),
    ("2026-11-11", "Dendy: FCEUX 2.7.0 — основной эмулятор"),
]

ARTICLES = (
    "================================\n"
    " 2026-11-20 · v20261120 · «" + TITLES[0][1] + "»\n"
    "================================\n"
    "\n"
    " Вышла версия Moon Patrol для Sega Mega Drive / Genesis\n"
    " (ShinobiZ, 12.11.2026). Нативная адаптация: режимы Beginner\n"
    " и Champion, чекпоинты, выбор стартового сектора, сохранение\n"
    " рекордов через SRAM, поддержка 3- и 6-кнопочных геймпадов.\n"
    " ROM собирается самостоятельно. Тестируется.\n"
    "\n"
    "================================\n"
    " 2026-11-20 · v20261120 · «" + TITLES[1][1] + "»\n"
    "================================\n"
    "\n"
    " Вышла браузерная версия Moon Patrol (gushavi, HTML5).\n"
    " На ноябрь 2026 наблюдаются проблемы с запуском — проверка\n"
    " отложена. Ссылка: https://gushavi.itch.io/moonpatrol\n"
    "\n"
    "================================\n"
    " 2026-11-20 · v20261120 · «" + TITLES[2][1] + "»\n"
    "================================\n"
    "\n"
    " Wiki-сайт moonpatrol.mooo.com пополнен: добавлены версии\n"
    " для Sega Mega Drive и браузерная (с пометкой о проблемах\n"
    " запуска). Список версий будет обновляться по мере\n"
    " тестирования.\n"
    "\n"
    "================================\n"
    " 2026-11-19 · v20261120 · «" + TITLES[3][1] + "»\n"
    "================================\n"
    "\n"
    " Atari 2600: опубликовано техническое сравнение европейской\n"
    " (PAL) и американской (NTSC) версий Moon Patrol. Оба ROM —\n"
    " 8 КБ, mapper F8 (2 x 4K), различия — 1735 байт (21.2%),\n"
    " почти всё в банке 1. EU собрана из USA. Базовый ROM для\n"
    " реверса — USA (NTSC, 60 Гц). Статья:\n"
    " docs/atari2600/euro_vs_usa.md\n"
    "\n"
    "================================\n"
    " 2026-11-11 · v20261120 · «" + TITLES[4][1] + "»\n"
    "================================\n"
    "\n"
    " MP-ZX: найден эталонный полный реверс Moon Patrol для\n"
    " ZX Spectrum (alfishe/unrealng-reverse-cases, status:\n"
    " complete, 2026-11-09). Байт-в-байт sjasmplus-исходник,\n"
    " 12 документов, 67 ресурсов. Методология трека обновлена:\n"
    " сверка с эталоном как «золотым стандартом».\n"
    "\n"
    "================================\n"
    " 2026-11-11 · v20261120 · «" + TITLES[5][1] + "»\n"
    "================================\n"
    "\n"
    " MP-PORT-UKNC: смена стека разработки — эмулятор eCat 4.5.0,\n"
    " тулчейн wdigger/uknc v0.1.8 (GCC 15.2.0 + newlib + libppu\n"
    " + GDB + CMake). Стратегия сессии 1 переформулирована:\n"
    " воспроизведение examples/gfour вместо скелета с нуля.\n"
    "\n"
    "================================\n"
    " 2026-11-11 · v20261120 · «" + TITLES[6][1] + "»\n"
    "================================\n"
    "\n"
    " MP-PORT-DENDY: FCEUX 2.7.0 зафиксирован как основной\n"
    " эмулятор трека (NTSC/PAL/Hybrid/Dendy-режимы). Сборка\n"
    " на macOS Intel — задача инфраструктурная, не блокирует\n"
    " старт разработки.\n"
    "\n"
)

print("=== ДИАГНОСТИКА ===")
if not NEWS.exists():
    print("FAIL: NEWS.txt не найден")
    sys.exit(1)

c = NEWS.read_text(encoding="utf-8")
print("Длина NEWS:", len(c))

already = sum(1 for _, t in TITLES if t in c)
print("Уже есть заголовков:", already, "из", len(TITLES))

if already == len(TITLES):
    print("SKIP: все 7 новостей уже добавлены")
    sys.exit(0)

print("=== ПРИМЕНЕНИЕ ===")
# Prepend: статьи встают перед первой существующей
marker = "================================\n"
idx = c.find(marker)
if idx == -1:
    new_content = ARTICLES + c
    print("OK: статьи добавлены в начало")
else:
    new_content = c[:idx] + ARTICLES + c[idx:]
    print("OK: статьи вставлены перед первой существующей")

NEWS.write_text(new_content, encoding="utf-8")

print("=== ВЕРИФИКАЦИЯ ===")
final = NEWS.read_text(encoding="utf-8")
print("Длина после:", len(final))

ok = True
for date, title in TITLES:
    has = title in final
    print(("OK  " if has else "FAIL"), date, title)
    if not has:
        ok = False

# Порядок: первая статья должна быть Sega MD (2026-11-20), самая старая — Dendy
i_first = final.find(TITLES[0][1])
i_last = final.find(TITLES[6][1])
if i_first == -1 or i_last == -1 or i_first > i_last:
    print("FAIL: порядок нарушен (первая статья должна быть выше последней)")
    ok = False
else:
    print("OK  Порядок newest-first")

if ok:
    print("OK: patch_45q применён успешно")
else:
    print("FAIL: проверка не прошла")
    sys.exit(1)
