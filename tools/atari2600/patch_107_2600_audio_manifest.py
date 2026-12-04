#!/usr/bin/env python3
"""patch_107_2600_audio_manifest.py — создать audio_manifest.md (Сессия 8).

Документирует звуковой движок TIA:
- Channel 0 (Bank 1): $F960, таблицы $FCEF, $F002, $FB28.
- Channel 1 (Bank 0): $D200, таблицы $DF35, $DF78, $DF6D.
- BCD-арифметика ($DBCC) для счёта.
Идемпотентен.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/audio_manifest.md")
MARKER = "# audio_manifest.md — Звуковой движок (TIA Audio)"
B = chr(96) * 3

NEW_CONTENT = f"""{MARKER}

Результат Сессии 8: идентифицирован звуковой движок Moon Patrol (USA).
Игра использует оба звуковых канала TIA (Channel 0 и Channel 1).

## 1. TIA Audio Регистры

| Адрес | Имя | Назначение |
|-------|-----|-----------|
| $15 | **AUDC0** | Тип сигнала (0=тишина, 1-15=тон/шум) |
| $16 | **AUDC1** | Тип сигнала для канала 1 |
| $17 | **AUDF0** | Частота канала 0 |
| $18 | **AUDF1** | Частота канала 1 |
| $19 | **AUDV0** | Громкость канала 0 (0-15) |
| $1A | **AUDV1** | Громкость канала 1 (0-15) |

## 2. Channel 0 (Основной) — Bank 1 ($F960)

Вызывается из главного цикла. Определяет звук мотора и выстрелов.
{B}text
$F960: LDA $FCEF,X   ; Частота (AUDF0)
$F968: STA $17
$F96A: LDA $F002,Y   ; Тип сигнала (AUDC0)
$F96D: STA $15
$F96F: LDA $FB28,X   ; Громкость (AUDV0)
$F972: STA $19
{B}

### Таблицы Channel 0
*   **`$FCEF`** — Таблица частот (ранее ошибочно считалась палитрой).
*   **`$F002`** — Таблица типов сигналов (ранее считалась кодом, но это self-modifying data block).
*   **`$FB28`** — Таблица громкости (ранее считалась типами врагов). Значения `00 06 00 06` — это 4-битная громкость.

## 3. Channel 1 (Эффекты) — Bank 0 ($D200)

Вызывается из подпрограмм Bank 0. Отвечает за дополнительные эффекты.
{B}text
$D213: STA $1A   ; Громкость (AUDV1) из $DF35
$D218: STA $18   ; Частота (AUDF1) из $DF78
$D21D: STA $16   ; Тип сигнала (AUDC1) из $DF6D
{B}

### Таблицы Channel 1 (Bank 0)
*   **`$DF35`** — Громкость.
*   **`$DF78`** — Частота.
*   **`$DF6D`** — Тип сигнала.
*   **`$DFA6`** — Частота для `$D02B` (вероятно, звук мотора или сирены).

## 4. BCD-арифметика ($DBCC)

Подпрограмма `$DBCC` использует `SED` (Decimal Mode).
{B}text
$DBCC: SED
       CLC
       ADC $EB
       STA $EB
       ...
       CLD
       RTS
{B}
Это не звук, а **счётчик очков и таймера**. Он обеспечивает вывод цифр в десятичном виде (счёт `400`, таймер `015` на экране).

## 5. Правовая заметка

Документ содержит структуру кода (адреса, таблицы, назначение). Hex-фрагменты
минимальны (<=16 байт). ROM © Atari / Irem.
"""

def main() -> int:
    print("=== ДИАГНОСТИКА (до) ===")
    print(f"target: {TARGET}")
    if TARGET.is_file():
        text = TARGET.read_text(encoding="utf-8")
        if MARKER in text:
            print("SKIP: audio_manifest.md already present")
            return 0
        print(f"size:   {len(text)} байт (будет перезаписан)")

    print("=== ПРИМЕНЕНИЕ ===")
    TARGET.write_text(NEW_CONTENT, encoding="utf-8")
    print(f"written: {TARGET} ({len(NEW_CONTENT)} байт)")

    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("маркер", MARKER in NEW_CONTENT),
        ("TIA таблица", "AUDC0" in NEW_CONTENT),
        ("Channel 0", "$FCEF" in NEW_CONTENT),
        ("Channel 1", "$DF35" in NEW_CONTENT),
        ("BCD", "SED" in NEW_CONTENT),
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
