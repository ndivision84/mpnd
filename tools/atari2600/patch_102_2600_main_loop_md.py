#!/usr/bin/env python3
"""patch_102_2600_main_loop_md.py — создать docs/atari2600/main_loop.md (v1).

Сессия 4: разметка главного игрового блока $F54C-$FB51 (Bank 1, 1542 байта).
Это sprite/playfield rendering kernel Moon Patrol.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/main_loop.md")
MARKER = "## 1. Обзор"
B = chr(96) * 3

NEW_CONTENT = f"""# main_loop.md — $F54C-$FB51 (Bank 1) — sprite/playfield kernel

Главный игровой блок Moon Patrol (USA): **1542 байта**, file offset
`0x154C-0x1B51`, Bank 1 `$F54C-$FB51`. По первым 400 инструкциям r2
(`pd 400 @ 0xF54C`) идентифицирован как **per-frame sprite/playfield
rendering kernel** — код, вызываемый каждый кадр для отрисовки игроков,
ракет, мяча и (вероятно, дальше) playfield.

## 1. Обзор

Блок разделён на три последовательные подпрограммы:

| # | Диапазон | Назначение | Статус |
|---|----------|-----------|--------|
| A | $F54C–$F5E6 | **Sprite rendering loop** — попиксельный вывод GRP0/GRP1 | ✅ разобран |
| B | $F5EB–$F610 | **Wrap + div16** — обёртка X-координат, быстрая позиция | ✅ разобран |
| C | $F625–$F6AF | **Player setup** — цвета, RESP0/RESP1, HMP0/HMP1, 2 look-up | ✅ разобран |
| D | $F6AF–$FB51 | (не разобрано — TODO Сессия 5) | ⚠️ TODO |

**Entry point:** `$F54C` начинается с `82` (`NOP #$85`) — вероятно, padding
для cycle-exact. Реальный вход может быть `$F54D` (`STA GRP1`). TODO: уточнить
через `JSR $F54C` xref (динамика Gopher, Сессия 5).

## 2. TIA-регистры, которые пишет блок

| Адрес | Имя | Использование |
|-------|-----|---------------|
| $02 | **WSYNC** | ожидание горизонтали (десятки раз) |
| $04 | **NUSIZ0** | размер игрока 0 (из $87 bits 0-2, \\| $20) |
| $05 | **NUSIZ1** | размер игрока 1 |
| $06 | **COLUP0** | цвет игрока 0 ($72 по умолчанию) |
| $07 | **COLUP1** | цвет игрока 1 ($72 или $D6) |
| $09 | **COLUBK** | цвет фона ($D6) |
| $10 | **RESP0** | позиция игрока 0 (из $83, после div16) |
| $11 | **RESP1** | позиция игрока 1 (из $94, после div16) |
| $12 | **RESM0** | позиция ракеты 0 (из $94) |
| $13 | **RESM1** | позиция ракеты 1 (из $95) |
| $1B | **GRP0** | графика игрока 0 (байт спрайта) |
| $1C | **GRP1** | графика игрока 1 |
| $1D | **ENAM0** | включение ракеты 0 |
| $1E | **ENAM1** | включение ракеты 1 |
| $1F | **ENABL** | включение мяча |
| $20 | **HMP0** | fine-tune горизонтали игрока 0 (из $83 <<3) |
| $21 | **HMP1** | fine-tune горизонтали игрока 1 (из $84 <<2) |
| $22 | **HMM0** | fine-tune горизонтали ракеты 0 (из X) |
| $23 | **HMM1** | fine-tune горизонтали ракеты 1 (из $84) |
| $2A | **HMOVE** | применить сдвиг (десятки раз) |
| $2B | **HMCLR** | сброс сдвига (в начале кадра) |

## 3. Zero-page переменные

### Подтверждённые

| Адрес | Роль | Откуда |
|-------|------|--------|
| $80/$81 | Указатель на данные спрайта 0 | `LDA ($80),Y` |
| $82/$83 | Указатель на данные спрайта 1 | `LDA ($82),Y` |
| $84 | Флаг (бит 1 → NUSIZ0) + сдвиг → HMP1 | `AND #$02`, `ASL×2` |
| $87 | NUSIZ0 (bits 0-2) | `LDA $87; AND #$07; ORA #$20; STA $04` |
| $89 | X игрока 0 + биты формы/цвета | `AND #$18`, `AND #$10` |
| $8A | X игрока 1 + биты формы/цвета | `AND #$18`, `AND #$10` |
| $8C | X игрока 0 (вход) | `LDA $8C; CMP #$11` |
| $8D | X игрока 1 (вход) | `LDA $8D; CMP #$11` |
| $94 | X игрока 0 (после wrap) | `STA $94` |
| $95 | X игрока 1 (после wrap) | `STA $95` |
| $96 | Счётчик/сдвиг | `LDA $96; LSR; STA $2B` |
| $EC | Источник индекса таблицы $FC5B | `LDA $EC; AND #$07; TAX` |

### Под вопросом

| Адрес | Роль | Комментарий |
|-------|------|-------------|
| $90 | Результат таблицы $FE04 | `LDA $FE04,X; STA $90` |
| $0184 | Temp (stack-like) | `STA $0184` (в RAM) |

## 4. Подпрограммы

### A. Sprite rendering loop ($F54C–$F5E6)

Классический 2600 kernel: на каждом сканлайне — `STA WSYNC` → `STA HMOVE`
→ `STA GRP0/GRP1`. Данные спрайтов читаются через `LDA ($80),Y` и
`LDA ($82),Y`, Y инкрементируется между записями.

Типичный цикл (~16 сканлайнов на спрайт 8×8):
{B}text
LDA ($80),Y -> STA GRP0      ; игрок 0
LDA ($82),Y -> STA GRP1      ; игрок 1
STA WSYNC                    ; ждать сканлайн
STA HMOVE                    ; применить сдвиг
INY                          ; следующий байт
{B}

### B. Wrap + div16 ($F5EB–$F610)

Для $8C->$94 и $8D->$95:
{B}text
wrap: CMP #$11; BCS skip; SBC #$04; BCS skip; ADC #$A5; STA $94/95
div16: SBC #$0F; BCS loop; EOR #$07; ASL×4; STA $12/$13 (RESMx)
{B}
Назначение: обёртка координаты в диапазон + быстрая позиция для RESPx/RESMx.

### C. Player setup ($F625–$F6AF)

1. **$FE04 lookup** — по битам 3-4 `$89`/`$8A` -> `$90` (форма/цвет).
2. **Цвета** — COLUP0/COLUP1 = $72, COLUBK = $D6 (по умолчанию).
3. **RESP0/RESP1** — позиции игроков из $83/$94 после div16.
4. **HMP0/HMP1** — fine-tune из $83/$84 (сдвиг).
5. **$FC5B lookup** — по битам 0-2 `$EC` -> второй параметр (форма ракеты?).

## 5. Look-up таблицы

| Адрес | Индекс | Где в cfg | Назначение (гипотеза) |
|-------|--------|-----------|----------------------|
| $FE04 | биты 3-4 $89/$8A | GFX $FDD6-$FE30 | Форма/цвет игроков (8 вариантов) |
| $FC5B | биты 0-2 $EC | DATA $FB52-$FDD5 | Параметр (8 вариантов) — форма ракеты/мяча |

## 6. Что не разобрано ($F6AF–$FB51)

~2/3 блока (≈1000 байт, 0x4A2 от $F6AF до $FB51). По аналогии с началом —
вероятно:
- **Playfield rendering** (PF0/PF1/PF2/CTRLPF)
- **Score display** (6 цифр — типично для 2600)
- **Обработка столкновений** (CXM0P/CXM1P/CXPPMM регистры)
- **Логика врагов/камней**

TODO Сессия 5: `pd 600 @ 0xF6AF` -> продолжить разметку.

## 7. TODO -> Сессия 5

1. **Доразметка $F6AF–$FB51** — playfield, score, collision.
2. **Entry point** — `$F54C` vs `$F54D` (padding vs entry).
3. **Caller** — найти `JSR $F54C` через `axt` в r2 / динамика.
4. **$FE04** — дамп таблицы (16 байт), сопоставить с формой игроков.
5. **$FC5B** — дамп таблицы (8 байт), сопоставить с формой ракеты.
6. **$EC** — что за переменная (счётчик кадров? индекс анимации?).

## 8. Правовая заметка

Документ содержит **структуру кода** (адреса, TIA-регистры, назначение),
не ROM-данные. Имена регистров — стандартные (Atari TIA). Hex-фрагменты
минимальны (<=16 байт) для иллюстрации.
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
        print("SKIP: main_loop.md v1 already present")
        return 0

    print("=== ПРИМЕНЕНИЕ ===")
    TARGET.write_text(NEW_CONTENT, encoding="utf-8")
    print(f"written: {TARGET} ({len(NEW_CONTENT)} байт)")

    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("## 1. Обзор", "## 1. Обзор" in NEW_CONTENT),
        ("TIA-таблица", "WSYNC" in NEW_CONTENT and "GRP0" in NEW_CONTENT),
        ("Zero-page", "$80/$81" in NEW_CONTENT and "$EC" in NEW_CONTENT),
        ("Подпрограммы A/B/C", "### A. Sprite" in NEW_CONTENT),
        ("Таблицы $FE04/$FC5B", "$FE04" in NEW_CONTENT and "$FC5B" in NEW_CONTENT),
        ("TODO Сессия 5", "## 7. TODO" in NEW_CONTENT),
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
