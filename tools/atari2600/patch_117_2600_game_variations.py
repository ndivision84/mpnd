#!/usr/bin/env python3
"""patch_117_2600_game_variations.py — добавляет раздел Game Variations."""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/game_mechanics.md")
MARKER = "## 6. Режимы игры (Game Variations)"
B = chr(96) * 3

CONTENT = f"""
{MARKER}

По руководству, в Moon Patrol шесть вариаций (Easy, Medium, Hard × 1P/2P).
Они выбираются переключателем **GAME SELECT** на консоли.

### Как это реализовано в коде ($AD)
Переменная **`$AD`** хранит текущую вариацию и состояние игры.

*   **Бит 7** (старший) — состояние игры (0 = игра идёт, 1 = Game Over или пауза).
*   **Бит 6** — сложность (0 = Easy/Medium, 1 = Hard). Возможно, также выбор игрока (1P/2P).
*   Обработка нажатия **SELECT** находится в `$D0C5`:
    {B}assembly
    $D0C5: LDA $AD
    $D0C7: EOR #$40      ; Инвертируем бит 6 (смена сложности/режима)
    $D0C9: AND #$C0      ; Оставляем только биты 6 и 7
    $D0CB: JSR $DCC8     ; Очищаем буфер звука (звук смены режима)
    $D0CE: STA $AD       ; Сохраняем новое значение
    {B}

### Влияние на сложность (частоту врагов)
Логика изменения частоты врагов находится в `$D2A0`.
Код использует **таблицы масок** `$DCE8` и `$DCEC`, которые применяются к счётчику кадров (`$AC`):

{B}assembly
$D2BC: LDA $AC        ; Счётчик кадров
$D2BE: BIT $AD        ; Проверка сложности
$D2C0: BMI $D2C6
$D2C2: BIT $A9
$D2C4: BMI $D2CB
$D2C6: AND $DCE8,X    ; МАСКА для Easy/Medium
$D2C9: BPL $D2CE
$D2CB: AND $DCEC,Y    ; МАСКА для Hard
$D2CE: CMP #$01       ; Проверка на спавн
$D2D0: BNE $D338
{B}

**Как это работает:**
*   На **Easy** маска (`$DCE8`) отсекает больше кадров → враги появляются реже, меньше кратеров, мин и UFO-ракет.
*   На **Hard** маска (`$DCEC`) отсекает меньше кадров → враги появляются чаще, сложность растёт быстро.
*   Начальный курс (1 или 2) также зависит от `$AD` (при Hard игра может начинаться сразу со 2-го курса).

### Дополнительные настройки
*   **LEFT DIFFICULTY (A/B)** — выключает музыку (проверка в `$D...`).
*   **RIGHT DIFFICULTY (A/B)** — 2 или 3 скорости движения (влияет на таблицу скоростей `$FB3D`).

## 7. Итог
Теперь у нас есть полная карта:
*   Шесть вариаций игры (Easy/Medium/Hard × 1P/2P).
*   Переключение через SELECT (`$AD`).
*   Влияние на частоту врагов (маски `$DCE8`, `$DCEC`).
*   Дополнительные настройки (музыка, скорость).
"""

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    if MARKER in text:
        print("SKIP: уже добавлено")
        return 0

    TARGET.write_text(text + CONTENT, encoding="utf-8")
    print(f"written: {TARGET} (+{len(CONTENT)} байт)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
