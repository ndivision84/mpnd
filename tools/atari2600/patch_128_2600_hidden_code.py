#!/usr/bin/env python3
"""patch_128_2600_hidden_code.py — блок-комментарий для скрытого кода LD80E."""
from pathlib import Path
import sys

TARGET = Path("tools/atari2600/rebuild/bank0.asm")
MARKER = "СЕССИЯ 34: СКРЫТЫЙ КОД LD80E"

COMMENT = """
; ============================================================================
; LD80E — СКРЫТЫЙ БЛОК ЛОГИКИ (Game Loop / VBLANK Update)
; ВНИМАНИЕ: Distella ошибочно пометила этот блок как .byte (данные),
; потому что не смогла отследить косвенный переход JMP.ind ($0080) из LD7FB.
; 
; Фактически здесь находится код (подтверждено дизассемблированием в radare2).
; 
; Что здесь находится:
; 1. Обработка ввода/состояния (LDA $F6, LDA $F5).
; 2. Расчет скроллинга и позиций (LSR $CE, ROR $CF — 16-битный сдвиг).
; 3. Проверка коллизий с использованием таблиц LDD58, LDD72 (хитбоксы).
; 4. Цикл обновления 6 объектов (LDX #$05, LDA $FA,X — проверка Y-координат).
; 5. Обновление таймеров ($CA, $CB, $D1, $D0).
; ============================================================================
"""

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1

    lines = TARGET.read_text(encoding="utf-8").split("\n")
    result = []
    count = 0

    for line in lines:
        if line.startswith("LD80E:"):
            if COMMENT.strip() not in "\n".join(result[-10:]):
                result.append(COMMENT.strip())
                count += 1
                print("  OK: Блок-комментарий добавлен перед LD80E")
        result.append(line)

    if count == 0:
        print("SKIP: LD80E не найден или комментарий уже есть")
        return 0

    text = "\n".join(result)
    if MARKER not in text:
        text = text.replace(
            "; Command Line:",
            f"; {MARKER}\n; Command Line:",
            1
        )

    TARGET.write_text(text, encoding="utf-8")
    print(f"\nИТОГО: добавлено {count} блок-комментариев")
    return 0

if __name__ == "__main__":
    sys.exit(main())
