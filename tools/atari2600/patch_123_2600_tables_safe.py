#!/usr/bin/env python3
"""patch_123_2600_tables_safe.py — безопасная аннотация таблиц bank0.asm.

Отличия от patch_122:
- Построчная обработка (line.startswith), не replace по всему тексту.
- Вставляет комментарий только ПЕРЕД меткой в начале строки.
- Пропускает строки, которые уже имеют комментарий.
"""
from pathlib import Path
import sys
import re

TARGET = Path("tools/atari2600/rebuild/bank0.asm")
MARKER = "СЕССИЯ 30: ТАБЛИЦЫ BANK 0"

# Словарь: метка (без :), описание
TABLES = {
    "LDD00": "КАРТА УРОВНЯ (26 байт: 00=пусто, 01=камень, 02=кратер, 03=мина, 08=танк)",
    "LDD05": "ТАБЛИЦА СМЕЩЕНИЙ (4 байта: 02, 01, 00, 00)",
    "LDD09": "ТАБЛИЦА МАСОК (5 байт)",
    "LDD0E": "ТАБЛИЦА МАСОК (8 байт)",
    "LDD16": "ТАБЛИЦА (2 байта: 03, 02)",
    "LDD18": "ТАБЛИЦА (2 байта: 02, 01)",
    "LDD1A": "ТАБЛИЦА X-СМЕЩЕНИЙ (17 байт)",
    "LDD2B": "ТАБЛИЦА (3 байта: 10, 20, 40)",
    "LDD2E": "ТАБЛИЦА НАЧАЛЬНЫХ ЗНАЧЕНИЙ (5 байт: 1A, 1E, 12, 19, 00)",
    "LDD33": "ТАБЛИЦА (6 байт: 55, 55, 60, 60, 65, 70)",
    "LDD39": "ТАБЛИЦА (5 байт: 14, 28, 3C, 50, 68)",
    "LDD3E": "ТАБЛИЦА (14 байт)",
    "LDD4C": "ТАБЛИЦА (12 байт: 0E, 03, 15, 08, 2A, 1C, 32, 24, 46, 38, 4B, 3F)",
    "LDD58": "ТАБЛИЦА (7 байт: 01, 02, 02, 03, 02, 02, 03)",
    "LDD5F": "ТАБЛИЦА БОНУСОВ/СКОРОСТЕЙ (4 байта: 01, 01, 02, FD)",
    "LDD63": "ТАБЛИЦА (4 байта: 06, 01, 01, 07)",
    "LDD67": "ТАБЛИЦА (5 байт: 80, 00, 00, 00, 50)",
    "LDD6C": "ТАБЛИЦА (2 байта: 50, 90)",
    "LDD6E": "ТАБЛИЦА (1 байт: 05)",
    "LDD6F": "ТАБЛИЦА (3 байта: 10, 08, 08)",
    "LDD72": "ТАБЛИЦА (10 байт: 00, 14, 28, 14, 00, 02, 01, 01, 00, 04)",
    "LDD7C": "ТАБЛИЦА (8 байт: 70, 00, 00, 02, 04, FF, 00, 08)",
    "LDD84": "ТАБЛИЦА (42 байта: 00, 01, 01, 01, 00, 00, 00, 04, 08, 07, ...)",
    "LDDA6": "ТАБЛИЦА (3 байта: 04, 02, 01)",
    "LDDA9": "ТАБЛИЦА (1 байт: FF)",
    "LDDAA": "ТАБЛИЦА (7 байт: 00, 01, 05, 01, 03, 02, 06)",
    "LDDB1": "ТАБЛИЦА (2 байта: 44, 40)",
    "LDDB3": "ТАБЛИЦА ИНИЦИАЛИЗАЦИИ (17 байт, копируется в $AE-$C0)",
    "LDDC5": "ТАБЛИЦА ОТРИСОВКИ (большая, до LDE5F)",
    "LDE60": "ТАБЛИЦА ОТРИСОВКИ (продолжение, до LDE8F)",
    "LDE90": "ТАБЛИЦА ОТРИСОВКИ (продолжение, до LDF34)",
    "LDF35": "ТАБЛИЦА ГРОМКОСТИ (AUDV1, 46 байт)",
    "LDF63": "ТАБЛИЦА (5 байт: 04, 08, 08, 06, 08)",
    "LDF68": "ТАБЛИЦА (5 байт: 10, 00, 08, 10, 16)",
    "LDF6D": "ТАБЛИЦА ТИПОВ (AUDC1, 5 байт: 1E, 04, 04, 04, 0F)",
    "LDF72": "ТАБЛИЦА (6 байт: 04, 00, 01, 01, 01, 01)",
    "LDF78": "ТАБЛИЦА ЧАСТОТ (AUDF1, 46 байт)",
    "LDFA6": "ТАБЛИЦА ЧАСТОТ МОТОРА (AUDF0, 63 байта)",
    "LDFE4": "ТАБЛИЦА ЦВЕТОВ (28 байт)",
}

LABEL_RE = re.compile(r'^(L[0-9A-F]{4}):')

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1

    lines = TARGET.read_text(encoding="utf-8").split("\n")
    result = []
    count = 0
    found = []
    not_found = []

    for line in lines:
        m = LABEL_RE.match(line)
        if m:
            label = m.group(1)
            if label in TABLES:
                desc = TABLES[label]
                # Проверяем: есть ли уже блок-комментарий перед этой меткой?
                prev_nonempty = None
                for p in reversed(result):
                    if p.strip():
                        prev_nonempty = p
                        break
                already = prev_nonempty and desc in prev_nonempty

                if not already:
                    result.append(f"; === {desc} ===")
                    count += 1
                    found.append(label)

        result.append(line)

    # Собираем статистику: какие метки не нашлись
    all_in_text = set(LABEL_RE.findall("\n".join(lines)))
    for label in TABLES:
        if label not in all_in_text:
            not_found.append(label)

    text = "\n".join(result)

    # Маркер в начало
    if MARKER not in text:
        text = text.replace(
            "; Command Line:",
            f"; {MARKER}\n; Command Line:",
            1
        )

    TARGET.write_text(text, encoding="utf-8")
    print(f"ИТОГО: добавлено {count} inline-комментариев к таблицам")
    if found:
        print(f"  Найдено: {len(found)} меток")
    if not_found:
        print(f"  Не найдено в файле: {len(not_found)} меток")
        print(f"    {', '.join(not_found)}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
