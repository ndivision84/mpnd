#!/usr/bin/env python3
"""patch_104_2600_playfield_md.py — обновить main_loop.md до v3 (playfield).

Сессия 6: найден playfield kernel $F2E0-$F43F (3× PF0/PF1/PF2 + CTRLPF).
Добавлена секция N, обновлена таблица секций в §1.
Идемпотентен: маркер v3 → SKIP.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/main_loop.md")
MARKER = "## 1. Обзор (v3)"
B = chr(96) * 3

def diagnostics(text: str) -> str:
    print("=== ДИАГНОСТИКА (до) ===")
    print(f"target: {TARGET}")
    if not TARGET.is_file():
        return "NO_FILE"
    print(f"size:   {TARGET.stat().st_size} байт")
    if MARKER in text:
        return "ALREADY_PATCHED"
    return "READY"

def apply_patch(text: str) -> str:
    print("=== ПРИМЕНЕНИЕ ===")
    # Меняем маркер v2 → v3
    text = text.replace("## 1. Обзор (v2)", "## 1. Обзор (v3)", 1)

    # Добавляем секцию N в таблицу §1
    old_table = "| M | $FD4D–$FD7F | **Core kernel** (параметризованный рендер) | ✅ |"
    new_table = (
        "| M | $FD4D–$FD7F | **Core kernel** (параметризованный рендер) | ✅ |\n"
        "| N | $F2E0–$F43F | **Playfield kernel** (ландшафт, 3× PF0/PF1/PF2) | ✅ |"
    )
    if old_table not in text:
        print("FAIL: таблица §1 не найдена — не могу добавить N")
        return text
    text = text.replace(old_table, new_table, 1)

    # Добавляем раздел N перед §9 (Правовая заметка)
    section_n = f"""## 10. Playfield kernel ($F2E0–$F43F)

Найден **3-копийный playfield kernel** для отрисовки ландшафта (дорога/холмы).
Расположен **вне главного блока** (`$F54C–$F9A6`), это отдельная подпрограмма
в Bank 1.

### Структура

| Адрес | Код | Смысл |
|-------|-----|-------|
| $F2E0 | `STY GRP1` | сброс |
| $F2E2 | `LDA #$FC; STA COLUP0` | цвет |
| $F2E6 | `LDX #$AD; TXS` | стек = $01AD (для PF) |
| $F2EB | `LDA #$72; STA COLUPF` | **цвет playfield = $72** |
| $F2F1 | `STY REFP0; STY REFP1` | без отражения |
| $F2F9 | `PLA; STA PF0` | **PF0 со стека** |
| $F2FC | `PLA; STA PF1` | **PF1** |
| $F2FF | `PLA; STA PF2` | **PF2** |
| $F306 | `ASL $99; BCS ...` | сдвиг / ветвление |
| $F310 | `INC $93; LDA ($80),Y` | **сдвиг ландшафта** |
| $F332 | `PLA; STA PF0` | 2-я копия PF0 |
| $F33D | `ASL $98; BCC ...` | второй сдвиг |
| $F343 | `INC $92; LDA ($80),Y` | второй сдвиг |
| $F36F | `PLA; STA PF0` | 3-я копия PF0 |

### CTRLPF ($F43B)

{B}text
$F439  LDA #$20
$F43B  STA CTRLPF   ; $20 = SCORE priority, 8px width, no reflection
$F445  LDA $FE00,Y  ; таблица (8 байт)
{B}

**Значение $20 = 0010 0000:**
- Бит 5 = **SCORE** (счёт поверх playfield).
- Бит 4 = 0 (без отражения).
- Биты 1-0 = 00 (ширина 8 px).

### Переменные

| Адрес | Роль |
|-------|------|
| $92, $93 | **индексы сдвига ландшафта** (скроллинг) |
| $98, $99 | битовые счётчики / флаги (ASL) |
| $FE00 | таблица (8 байт) |

### Что это значит

- **Ландшафт (дорога/холмы)** рисуется через playfield (PF0/PF1/PF2).
- **Скроллинг** — через `INC $92/$93` (сдвиг по X при движении).
- **Счёт** имеет приоритет над playfield (CTRLPF = $20).
- **3 копии** PF — стандарт для 192 сканлайнов.

## 11. Правовая заметка

"""
    # Вставляем перед последним разделом (Правовая заметка)
    text = text.replace("## 9. Правовая заметка", section_n, 1)

    TARGET.write_text(text, encoding="utf-8")
    print(f"written: {TARGET} ({len(text)} байт)")
    return text

def verify(text: str) -> bool:
    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("маркер v3", "## 1. Обзор (v3)" in text),
        ("секция N в §1", "| N | $F2E0–$F43F" in text),
        ("раздел 10 Playfield", "## 10. Playfield kernel" in text),
        ("CTRLPF = $20", "CTRLPF = $20" in text),
        ("$FE00 таблица", "$FE00" in text),
    ]
    ok = True
    for name, passed in checks:
        print(f"  {'OK' if passed else 'FAIL'}: {name}")
        if not passed:
            ok = False
    print(f"lines: {text.count(chr(10)) + 1}")
    return ok

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    state = diagnostics(text)
    if state == "NO_FILE":
        return 1
    if state == "ALREADY_PATCHED":
        print("SKIP: main_loop.md v3 already present")
        return 0

    new_text = apply_patch(text)
    ok = verify(new_text)
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())
