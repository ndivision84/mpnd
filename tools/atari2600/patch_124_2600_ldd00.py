#!/usr/bin/env python3
"""patch_124_2600_ldd00.py — inline-комментарий для $DD00 (карта уровня).

Карта $DD00 (26 байт) "спрятана" внутри продолжения таблицы LDCEC.
Первые 3 байта карты ($DD00-$DD02) находятся в строке
`.byte $01,$01,$01,$01,$01,$01,$01`, где:
  $DCFC-$DCFF — хвост LDCEC (маски)
  $DD00-$DD02 — начало карты уровня

Скрипт вставляет блок-комментарий ПЕРЕД этой строкой, не трогая данные.
"""
from pathlib import Path
import sys

TARGET = Path("tools/atari2600/rebuild/bank0.asm")
MARKER = "$DD00: КАРТА УРОВНЯ"

COMMENT_LINES = [
    "; === $DD00: КАРТА УРОВНЯ (26 байт, $DD00-$DD19). ===",
    ";     Типы сегментов: 00 = пусто, 01 = камень, 02 = кратер,",
    ";     03 = мина, 08 = танк/машина.",
    ";     ВАЖНО: карта начинается с 5-го байта строки ниже ($DD00).",
    ";     Первые 4 байта ($DCFC-$DCFF) — хвост таблицы масок LDCEC.",
    ";     Далее (LDD03, LDD05, ...) — фрагменты этой же карты,",
    ";     размеченные Distella по прямым ссылкам из кода. ===",
]

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1

    text = TARGET.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"SKIP: '{MARKER}' уже присутствует")
        return 0

    lines = text.split("\n")
    result = []
    inserted = False
    count = 0

    for i, line in enumerate(lines):
        # Проверяем: не является ли текущая строка началом LDD03:?
        # Если да — смотрим на предыдущую непустую строку в result
        if line.startswith("LDD03:"):
            # Ищем предыдущую непустую строку
            prev_idx = len(result) - 1
            while prev_idx >= 0 and not result[prev_idx].strip():
                prev_idx -= 1

            if prev_idx >= 0:
                prev_line = result[prev_idx]
                # Проверяем, что это продолжение LDCEC с нужными байтами
                if ".byte $01,$01,$01,$01,$01,$01,$01" in prev_line:
                    # Вставляем комментарий перед prev_idx
                    for c in reversed(COMMENT_LINES):
                        result.insert(prev_idx, c)
                    inserted = True
                    count += 1
                    print(f"  Вставлен комментарий перед строкой {i+1}: {prev_line.strip()[:50]}...")

        result.append(line)

    if not inserted:
        print("WARN: не найдена строка '.byte $01,$01,$01,$01,$01,$01,$01' перед LDD03:")
        print("      Возможно, файл уже был изменён или структура другая.")
        return 1

    new_text = "\n".join(result)
    TARGET.write_text(new_text, encoding="utf-8")
    print(f"\nИТОГО: вставлено {count} блок-комментариев")
    print(f"Маркер: {MARKER}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
