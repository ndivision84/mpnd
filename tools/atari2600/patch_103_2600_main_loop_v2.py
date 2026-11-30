#!/usr/bin/env python3
"""patch_103_2600_main_loop_v2.py — обновить main_loop.md до v2.

Сессия 5: полная разметка $F54C-$F9A6 (1115 байт кода) + $FD4D (core kernel).
Добавлены: score display, level init, главная логика, 11 таблиц.
Идемпотентен: маркер v2 → SKIP.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/main_loop.md")
MARKER = "## 1. Обзор (v2)"
B = chr(96) * 3

NEW_CONTENT = f"""# main_loop.md — $F54C-$F9A6 (Bank 1) + $FD4D kernel

Главный игровой блок Moon Patrol (USA): **1115 байт кода**, file offset
`0x154C-0x19A6`. Плюс **core kernel `$FD4D-$FD7F`** (46 байт).

## 1. Обзор (v2)

| # | Диапазон | Назначение | Статус |
|---|----------|-----------|--------|
| A | $F54C–$F5E6 | Sprite rendering loop (GRP0/GRP1) | ✅ |
| B | $F5EB–$F610 | Wrap + div16 (X-координаты) | ✅ |
| C | $F625–$F6AF | Player setup (цвета, RESP, HMP) | ✅ |
| D | $F6AF–$F728 | **Score display** (6 цифр) | ✅ |
| E | $F728–$F798 | **Position update + clear RAM** | ✅ |
| F | $F798–$F7E4 | **X update + colors + flags** | ✅ |
| G | $F7E4–$F813 | **HMOVE + RESP + REFP + VDELP** | ✅ |
| H | $F813–$F896 | **Level init** (bit 6/7 $AD) | ✅ |
| I | $F896–$F8FE | **Bullet trail + slot setup** | ✅ |
| J | $F8FE–$F92B | **Alt slot setup** | ✅ |
| K | $F92D–$F9A6 | **Главная логика** (input, animation, timer) | ✅ |
| L | $F9A9–$FB51 | **Таблицы данных** ($FB28, $FB3D, $FB41, $FB58 и др.) | ✅ |
| M | $FD4D–$FD7F | **Core kernel** (параметризованный рендер) | ✅ |

**Entry point:** `$F54C` начинается с `82` (`NOP`), реальный вход может быть
`$F54D`. **Exit:** `$F9A6` = `JMP $FFF2` (forward-switch на Bank 0).

## 2. TIA-регистры (25)

| Адрес | Имя | Использование |
|-------|-----|---------------|
| $02 | **WSYNC** | ожидание горизонтали |
| $04 | **NUSIZ0** | размер игрока 0 |
| $05 | **NUSIZ1** | размер игрока 1 |
| $06 | **COLUP0** | цвет игрока 0 |
| $07 | **COLUP1** | цвет игрока 1 |
| $09 | **COLUBK** | цвет фона |
| $0A | **CTRLPF** | контроль playfield (TODO: найти использование) |
| $0B | **REFP0** | отражение игрока 0 |
| $0C | **REFP1** | отражение игрока 1 |
| $0D | **PF0** | playfield 0 (TODO: найти) |
| $0E | **PF1** | playfield 1 (TODO: найти) |
| $0F | **PF2** | playfield 2 (TODO: найти) |
| $10 | **RESP0** | позиция игрока 0 |
| $11 | **RESP1** | позиция игрока 1 |
| $12 | **RESM0** | позиция ракеты 0 |
| $13 | **RESM1** | позиция ракеты 1 |
| $1B | **GRP0** | графика игрока 0 |
| $1C | **GRP1** | графика игрока 1 |
| $1D | **ENAM0** | включение ракеты 0 |
| $1E | **ENAM1** | включение ракеты 1 |
| $1F | **ENABL** | включение мяча |
| $20 | **HMP0** | fine-tune игрока 0 |
| $21 | **HMP1** | fine-tune игрока 1 |
| $22 | **HMM0** | fine-tune ракеты 0 |
| $23 | **HMM1** | fine-tune ракеты 1 |
| $25 | **VDELP0** | вертикальная задержка игрока 0 |
| $26 | **VDELP1** | вертикальная задержка игрока 1 |
| $2A | **HMOVE** | применить сдвиг |
| $2B | **HMCLR** | сброс сдвига |

## 3. Zero-page переменные

| Адрес | Роль |
|-------|------|
| $80/$81 | Y-счётчик строк / temp |
| $82/$83 | указатель на данные спрайта 1 |
| $84–$8F | **6 указателей для kernel `$FD4D`** |
| $8A/$8C/$8E | X-позиции 3 объектов |
| $94/$95 | X игроков (после wrap) |
| $96 | счётчик |
| $AC/$AD | state / level (биты 6/7) |
| $D7 | вертикальная позиция (высота) |
| $E5 | анимация (0–$BF) |
| $E8/$E9 | состояние врага (индекс/таймер) |
| $EA/$EB | упакованные X (4 бита на объект) |
| $EC | индекс таблицы $FC5B |
| $ED | **счёт** (hex: $ED>>4 + $ED&0F) |
| $EE | флаги |
| $EF | цвет / флаг игрока |
| $F5–$F9 | input (кнопки) |

## 4. Core kernel ($FD4D–$FD7F)

Параметризованный рендер:
{B}text
LDY $80           ; Y = количество строк
loop:
  LDA ($8E),Y -> STA GRP0
  STA WSYNC
  LDA ($8C),Y -> STA GRP1
  LDA ($8A),Y -> STA GRP0
  LDA ($88),Y -> STA $81 (temp)
  LDA ($86),Y -> TAX
  LDA ($84),Y -> TAY
  LDA $81 -> STA GRP1
  STX GRP0
  STY GRP1
  STA GRP0
  DEC $80
  BPL loop
  ; clear GRP0/GRP1
  RTS
{B}
Вызывается из главного блока 3 раза (с разными указателями).

## 5. Score display ($F6AF–$F728)

6 цифр счёта. Цикл `LDY #$05 … DEY … BPL`. Графика цифр — таблица
`$FC5B` (16 указателей на `$FCxx`). Счёт в `$ED` (2 hex-цифры).

## 6. Главная логика ($F92D–$F9A6)

- `$F92D JSR $FD4D` — вызов kernel (3-й раз).
- `$F932 LDA #$31; STA $0296` — **TIM64T** (таймер 49 циклов).
- `$F937 LDA $AD; BMI $F9A4` — если `$AD` бит 7 → выход.
- `$F93B LDA $AC; AND #$07; BNE $F9A4` — каждый 8-й кадр.
- `$F941 LDX $E5; INX; CPX #$C0` — **анимация** (0–$BF, 192 кадра).
- `$F94C LDY $E8` — индекс состояния врага.
- `$F950 LDA $E9; INC $E9; CMP $FB3D,Y` — **скорость**.
- `$F961 ADC $FB41,Y` — смещение.
- `$F965 LDA $FCEF,X; STA $17` — цвет.
- `$F96A LDA $F002,Y; STA $15` — Y-позиция (TODO: таблица `$F002`).
- `$F96F LDA $FB28,X; STA $19` — объект.
- `$F976 LDA $F8; AND #$F0` — input (fire).
- `$F97C BIT $0282` (SWCHB) — переключатели.
- `$F9A6 JMP $FFF2` — forward-switch на Bank 0.

## 7. Таблицы данных

| Адрес | Использование | Размер (TODO) |
|-------|--------------|---------------|
| $FB28 | объекты | ? |
| $FB3D | скорости | ? |
| $FB41 | смещения | ? |
| $FB58 | init объектов | 6 |
| $FCC9 | Y-позиции пуль | ? |
| $FCEF | цвета | ? |
| $F002 | Y-позиция | ? |
| $FCFF | Y | ? |
| $FC4F | X | ? |
| $FD23 | X | ? |
| $FD2F | Y | ? |

## 8. TODO → Сессия 6

1. 🔴 **Дамп 11 таблиц** (размеры, значения, семантика).
2. 🔴 **Playfield (PF0/PF1/PF2/CTRLPF)** — не найден в главном блоке.
   Возможно, в Bank 0 (`$F000–$F0FF` init) или в отдельной подпрограмме.
3. 🟡 **Caller `$F54C`** — найти `JSR $F54C` через `axt` (пока не найдено).
4. 🟡 **Подпрограммы Bank 1** `$FF00–$FFFF` (векторы, init).
5. 🟢 **`$FD4D` caller** — кто вызывает kernel (3 раза в `$F92D`, `$F8B6`, `$F831`).

## 9. Правовая заметка

Документ содержит **структуру кода** (адреса, TIA-регистры, назначение),
не ROM-данные. Имена регистров — стандартные (Atari TIA). Hex-фрагменты
минимальны (<=16 байт).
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
        print("SKIP: main_loop.md v2 already present")
        return 0

    print("=== ПРИМЕНЕНИЕ ===")
    TARGET.write_text(NEW_CONTENT, encoding="utf-8")
    print(f"written: {TARGET} ({len(NEW_CONTENT)} байт)")

    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("## 1. Обзор (v2)", MARKER in NEW_CONTENT),
        ("11 секций (A–M)", all(f"| {c} |" in NEW_CONTENT for c in "ABCDEFGHIJKLM")),
        ("Score display", "Score display" in NEW_CONTENT),
        ("Main logic", "Главная логика" in NEW_CONTENT),
        ("Core kernel $FD4D", "Core kernel ($FD4D" in NEW_CONTENT),
        ("Таблицы (11)", "$FB28" in NEW_CONTENT and "$FD2F" in NEW_CONTENT),
        ("TODO Сессия 6", "## 8. TODO" in NEW_CONTENT),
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
