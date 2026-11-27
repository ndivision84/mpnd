#!/usr/bin/env python3
"""patch_101_2600_disasm_notes_v3.py — обновить disasm_notes.md до v3.

Сессия 3: исправлены §1 (IRQ Bank 0 = $FFF0), §2 (boot flow — power-on
= Bank 0, init $F003-$F052, JMP $D0CB → $F0CB), §3 (полная карта bank
switch: 0x1000 / 0x1FF2 / 0x0FF2), §4 (расширен init, $F0CB), §8 (TODO
Сессия 4 — разметка $F54C-$FB51).

Идемпотентен: маркер v3 в файле → SKIP. Defensive: файла нет → SKIP.
Pure stdlib: pathlib, sys.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/disasm_notes.md")
MARKER = "## 1. Банки и векторы (исправлено в Сессии 3)"

NEW_CONTENT = """# disasm_notes.md — mp_u.a26 (USA, 8K, F8)

Статус: статика завершена + динамика (Gopher2600, Сессия 3).
Boot flow исправлен, bank switch карта полная.

## 1. Банки и векторы (исправлено в Сессии 3)

| Банк | File offset | NMI | RESET | IRQ |
|------|-------------|-----|-------|-----|
| Bank 0 | 0x0000–0x0FFF | $0000 | $D003 (Gopher) = $F003 (r2, **валиден**) | $FFF0 (BRK-loop) |
| Bank 1 | 0x1000–0x1FFF | $0000 | $F000 (гипотеза для железа) | $D803 (unmapped) |

**Поправка:** в Сессии 2 IRQ Bank 0 был записан как `$F000`. Реально
`$FFFE-$FFFF` = `F0 FF` = `$FFF0`, где лежит `00` (BRK) — безопасный
IRQ-обработчик.

## 2. Boot flow (исправлено — динамика Gopher2600)

1. **Power-on → Bank 0** (стандарт F8, подтверждено Gopher).
2. PC = RESET Bank 0 = `$F003` (r2; в Gopher отображается как `$D003`
   — сдвиг −0x2000, размер ROM).
3. Init: `SEI; CLD; LDX #$FF; LDA #$00; STA $02,X; ...` — до `$F04E`.
4. `$F04E` (Bank 0): `LDA #$80; STA $AB; JMP $D0CB`.
5. `$D0CB` в Gopher = **`$F0CB` в r2 Bank 0** — это **продолжение init**,
   НЕ switch:
   - `$F0CB JSR $DCC8` → `STA $AD; STY $19/$1A/$C8; AND #$40;
     BEQ $F0E6; STY $EF; LDA #$4A; STA $D2; ...`
   - Дальше — работа с портами ($EE, $F9), `JSR $DC0D`, zero-page init.
6. Где-то **позже** игра переключается в Bank 1 — **точка ещё не найдена**.
   Возможно, `JSR $FFF2` из Bank 0 (reverse-switch) — TODO Сессия 4.

**Опровергнуто динамикой:** гипотеза «power-on = Bank 1 → hot-start stub
`STA $FFF8` на `$F000`». Gopher стартует в Bank 0, init идёт без switch.
Для реального железа — гипотеза остаётся (проверить в Stella, не блокер).

## 3. Bank switching — полная карта

| Сайт | File | Банк | Код | Смысл |
|------|------|------|-----|-------|
| 1 | 0x1000 | Bank 1 `$F000` | `STA $FFF8` | switch → Bank 0 |
| 2 | 0x1FF2 | Bank 1 `$FFF2` | `STA $FFF8; JMP $F9A9` | forward → Bank 0 |
| 3 | 0x0FF2 | Bank 0 `$FFF2` | `STA $FFF9; JMP $D01F` | reverse → Bank 1 |

**Симметрия:** обе подпрограммы switch на `$FFF2` в своих банках —
стандартный long-call pattern F8.

**Неясность (TODO Сессия 4):** `JMP $F9A9` из forward-switch ведёт на
`$F9A9` в Bank 0, где r2 показывает **данные** (`A1 06 83 26 82 ...`),
не код. Гипотеза: либо misalignment (нужно `pd 32 @ 0xF9A0`), либо
`$F9A9` — не точка входа, а таблица.

## 4. Bank 0 — init (fcn.0000f000, 1159 байт + $F0CB продолжение)

| Адрес | Инструкция | Комментарий |
|-------|-----------|-------------|
| $F000 | `01 01` | Мусор/данные (не код) |
| $F003 | `SEI` | реальный вход |
| $F005 | `LDX #$FF` | |
| $F007 | `LDA #$00` | |
| $F009 | `STA $02,X` | zp clear, X=$FF..$01 |
| $F00E | `LDX #$99; TXS` | стек = $0199 |
| $F011 | `LDX #$11; STX $9A` | счётчик $9A = $11 |
| $F015 | `LDA $DDB3,X; STA $AE,X` | копия 17 байт в $AE..$C0 |
| $F01D | `BEQ $F04E` | (в Gopher `$D01D BEQ $2F`) |
| $F01F | `BMI $F02F` | (в Gopher `$D01F BMI $0E`) — если A отрицательный, ветка |
| $F021 | `LDA $DFE4,X; CLC; ADC $80; TAX; LDA $DFA6,X; STA $17; STY $19` | (звук/аудио? AUDF0/AUDV0 ниже) |
| $F02F | `LDX #$99; TXS; LDA SWCHB; AND #$02; BNE $F055` | проверка switch B |
| $F04E | `LDA #$80; STA $AB; JMP $D0CB` | → $F0CB (продолжение) |
| $F0CB | `JSR $DCC8; STA $AD; ...` | продолжение init (Сессия 3) |

## 5. Bank 1 — main code (fcn.0000f009, 2855 байт)

- `$F000–$F002`: `STA $FFF8` (подпрограмма switch → Bank 0, entry?)
- `$F003–$F008`: мусор/данные (не исполняется)
- `$F009+`: реальный код (точка входа пока не снята)
- `$F54C–$FB51`: **главный игровой блок** (1542 байта)
- `$F9A9`: данные (r2 misalignment? TODO Сессия 4)
- `$FFF2–$FFF7`: `STA $FFF8; JMP $F9A9` (forward-switch)
- ~25 подфункций `$FD4D–$FFEC`

## 6. Доступ к спрайт-таблицам — косвенный

Чтение через `LDA ($80),Y` и `LDA ($82),Y` в `$F54F+`. Инициализация
$80/$82 — TODO Сессия 4 (`trapread $80`).

## 7. Zero-page (предварительно)

| Адрес | Назначение (гипотеза) |
|-------|-----------------------|
| $02 | Boot-флаг (не очищается init) |
| $06 | Текущий спрайт-указатель (низкий?) |
| $19, $1A | Temp-coords (init в $F0D0) |
| $80, $82 | Указатели спрайт-данных |
| $84 | Флаг |
| $8C, $8D | Координаты X |
| $94, $95 | Координаты Y |
| $9A | Счётчик (init = $11) |
| $AB | Init = $80 |
| $AD | State (init в $F0CE) |
| $C8 | Temp |
| $D2, $EE, $EF, $F4, $F9 | Порты / флаги |

## 8. TODO → Сессия 4

1. **Разметка $F54C–$FB51** (главный игровой блок, 1542 байта) в Distella
   с config-файлом — это **настоящий реверс логики**.
2. `pd 32 @ 0xF9A0` (Bank 0) — контекст вокруг `$F9A9`, разрешить misalignment.
3. `trapread $80` / `$82` (Gopher) — инициализация спрайт-указателей.
4. `pd 32 @ 0xF0CB+32` — продолжение init после `JSR $DCC8` / `$DC0D`.
5. Визуальная сверка тайлов в Gopher (скриншот + таблица).
"""


def diagnostics(text: str) -> str:
    print("=== ДИАГНОСТИКА (до) ===")
    print(f"target: {TARGET}")
    if not TARGET.is_file():
        return "NO_FILE"
    print(f"size:   {TARGET.stat().st_size} байт")
    print(f"lines:  {text.count(chr(10)) + 1}")
    if MARKER in text:
        return "ALREADY_PATCHED"
    print("anchor: OK (v2 найден, заменяем на v3)")
    return "READY"


def apply_patch() -> None:
    print("=== ПРИМЕНЕНИЕ ===")
    TARGET.write_text(NEW_CONTENT, encoding="utf-8")
    print(f"written: {TARGET} ({len(NEW_CONTENT)} байт)")


def verify() -> bool:
    print("=== ВЕРИФИКАЦИЯ ===")
    if not TARGET.is_file():
        print("FAIL: файл не создан")
        return False
    text = TARGET.read_text(encoding="utf-8")
    checks = [
        ("маркер v3 (§1 исправлено)", MARKER in text),
        ("IRQ Bank 0 = $FFF0", "$FFF0" in text),
        ("$F0CB (продолжение init)", "$F0CB" in text),
        ("0x0FF2 (reverse-switch)", "0x0FF2" in text),
        ("§8 TODO Сессия 4", "## 8. TODO → Сессия 4" in text),
        ("$F54C и $FB51 в §5", "$F54C" in text and "$FB51" in text),
        ("power-on = Bank 0", "Power-on → Bank 0" in text),
    ]
    ok = True
    for name, passed in checks:
        print(f"  {'OK' if passed else 'FAIL'}: {name}")
        if not passed:
            ok = False
    print(f"lines:  {text.count(chr(10)) + 1}")
    return ok


def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден (запускайте из корня mpng_src/)")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    state = diagnostics(text)
    if state == "NO_FILE":
        return 1
    if state == "ALREADY_PATCHED":
        print("SKIP: disasm_notes.md v3 already present")
        return 0
    apply_patch()
    ok = verify()
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
