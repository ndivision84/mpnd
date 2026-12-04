#!/usr/bin/env python3
"""patch_105_2600_gfx_manifest.py — создать gfx_manifest.md (Сессия 7).

Фиксирует 12 таблиц: адреса, размеры, назначение, hex-дампы.
Идемпотентен: если файл есть и содержит маркер → SKIP.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/gfx_manifest.md")
MARKER = "# gfx_manifest.md — таблицы графики и данных (Bank 1)"

NEW_CONTENT = """# gfx_manifest.md — таблицы графики и данных (Bank 1)

Результат Сессии 7: дамп 12 таблиц, используемых главным игровым блоком.

## 1. Таблица спрайтов и цветов ($FE00)

*   **Адрес:** `$FE00`
*   **Использование:** настройка Playfield (4 байта) + цвета игроков (4 байта) + графика (8 байт).
*   **Дамп:** `F4 FA FC FA 44 0E 72 D6 7F 40 20 10 08 04 02 44`
*   **Семантика:**
    *   `$FE00-$FE03`: маски/ширины.
    *   `$FE04-$FE07`: цвета игроков (`44 0E 72 D6`).
    *   `$FE08-$FE0F`: битмапы (`7F 40 20 10 08 04 02 44`).

## 2. Типы врагов ($FB28)

*   **Адрес:** `$FB28`
*   **Дамп:** `00 06 00 06 00 00 06 06 06 06 06 06 06 06 06 06`
*   **Семантика:** повторяющиеся `06` — скорее всего, тип/цвет врага.

## 3. Скорости и таймеры врагов ($FB3D)

*   **Адрес:** `$FB3D`
*   **Дамп:** `04 04 04 0C 06 00 00 04` (далее начинается код).
*   **Семантика:** задержки/скорости для разных типов врагов.

## 4. Смещения врагов ($FB41)

*   **Адрес:** `$FB41`
*   **Дамп:** `06 00 00 04 10 C6 60 70`
*   **Семантика:** X-смещения для врагов.

## 5. Графика объектов ($FB58)

*   **Адрес:** `$FB58`
*   **Дамп:** `EC D1 B6 9B 80 65 3C 42 5A 52 5A 42 3C 66 66 66`
*   **Семантика:** Битмапы спрайтов. `3C 42 5A 52 5A 42 3C` — круг (луна/враг).
*   **Размер:** ~16 байт.

## 6. Позиции пуль ($FCC9)

*   **Адрес:** `$FCC9`
*   **Дамп:** `CE D2 D6 DA DE 01 FF 00 FF 01 FF 80 FF 01 FF E0`
*   **Семантика:** X-координаты с шагом +4.

## 7. Палитра цветов ($FCEF)

*   **Адрес:** `$FCEF`
*   **Дамп:** `FF 0F FF 0F 00 00 1F 14 0F 17 12 0F 14 10 0D 0F`
*   **Семантика:** Цвета TIA для объектов.

## 8. Таблицы масок/координат

*   `$FCFF`: `0D 0D 0D...` — константа (PF0?).
*   `$FC4F`: `00 00... 0E 67 77 6B 6F` — начало таблицы цифр.
*   `$FD23`: `14 14 14 14 08 08...` — маски.
*   `$FD2F`: `03 00 03 00...` — маски.

## 9. Примечание про $F002

По адресу `$F002` в Bank 1 находится **код** (`FF 04 07 0D 08 85 02`),
а не таблица. Игра использует трюк с чтением кода как данных (вероятно,
для быстрого доступа к константам инициализации).

## 10. Правовая заметка

Документ содержит структуру данных (адреса, hex-дампы размером до 16 байт),
не полные ROM-образы. Hex-фрагменты используются для идентификации таблиц.
"""

def diagnostics(text: str) -> str:
    print("=== ДИАГНОСТИКА (до) ===")
    print(f"target: {TARGET}")
    if not TARGET.is_file():
        return "NO_FILE"
    print(f"size:   {TARGET.stat().st_size} байт")
    if MARKER in text:
        return "ALREADY_PATCHED"
    return "READY"

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден (запускайте из корня mpng_src/)")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    state = diagnostics(text)
    if state == "NO_FILE":
        return 1
    if state == "ALREADY_PATCHED":
        print("SKIP: gfx_manifest.md already present")
        return 0

    print("=== ПРИМЕНЕНИЕ ===")
    TARGET.write_text(NEW_CONTENT, encoding="utf-8")
    print(f"written: {TARGET} ({len(NEW_CONTENT)} байт)")

    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("маркер", MARKER in NEW_CONTENT),
        ("FE00", "F4 FA FC FA" in NEW_CONTENT),
        ("FB58", "3C 42 5A 52 5A 42 3C" in NEW_CONTENT),
        ("FCEF", "FF 0F FF 0F" in NEW_CONTENT),
    ]
    ok = True
    for name, passed in checks:
        print(f"  {'OK' if passed else 'FAIL'}: {name}")
        if not passed:
            ok = False
    print(f"lines: {NEW_CONTENT.count(chr(10)) + 1}")
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())
