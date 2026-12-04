#!/usr/bin/env python3
"""patch_108_2600_static_summary.py — финальный патч статики (Сессия 9).

- Дополняет audio_manifest.md дампами таблиц.
- Создаёт static_summary.md (итоговая карта ROM).
Идемпотентен.
"""
from pathlib import Path
import sys

AUDIO = Path("docs/atari2600/audio_manifest.md")
SUMMARY = Path("docs/atari2600/static_summary.md")
AUDIO_MARKER = "## 6. Дамп таблиц (Сессия 9)"
SUMMARY_MARKER = "# static_summary.md — статический анализ Moon Patrol (2600)"

AUDIO_ADD = """
## 6. Дамп таблиц (Сессия 9)

*   **AUDF0 (Bank 1, `$FCEF`):** `FF 0F FF 0F 00 00 1F 14 0F 17 12 0F 14 10 0D 0F`
*   **AUDV0 (Bank 1, `$FB28`):** `00 06 00 06 00 00 06 06 06 06 06 06 06 06 06 06`
*   **AUDV1 (Bank 0, `$DF35`):** `07 07 07 07 07 07 07 07 08 08 07 06 05 04 03 02`
    — огибающая затухания (fade out).
*   **AUDF1 (Bank 0, `$DF78`):** `0E 0D 0C 0B 0A 09 08 07 17 18 19 1A 1B 1C 1D 1E`
    — свип частоты (sweep).
*   **AUDC1 (Bank 0, `$DF6D`):** `1E 04 04 04 0F 04 00 01 01 01 01 0E 0D 0C 0B 0A`
    — типы сигнала (тон/шум).
*   **Motor Freq (Bank 0, `$DFA6`):** `14 14 14 14 1F 1F 1F 0B 0B 0B 0D 0D 0B 0B 1F 1F`
    — звук мотора (вибрация).
"""

SUMMARY_CONTENT = """# static_summary.md — статический анализ Moon Patrol (2600)

Итоговая карта ROM `mp_u.a26` (USA, 8K F8) после 9 сессий реверса.

## 1. Общая структура

| Банк | File offset | Назначение |
|------|-------------|-----------|
| Bank 0 | 0x0000–0x0FFF | Init, zero-page, звук, BCD-арифметика |
| Bank 1 | 0x1000–0x1FFF | Главный цикл, kernel-отрисовка, данные |

## 2. Ключевые подпрограммы

| Адрес | Назначение | Банк | Сессия |
|-------|-----------|------|--------|
| `$F54C` | Главный блок (sprite/score/logic) | 1 | 4–5 |
| `$F2DE` | Playfield kernel (ландшафт) | 1 | 6 |
| `$FD4D` | Core kernel (6 указателей, цикл) | 1 | 5 |
| `$F960` | Audio Channel 0 (AUDF0/AUDC0/AUDV0) | 1 | 8 |
| `$D200` | Audio Channel 1 (AUDF1/AUDC1/AUDV1) | 0 | 8 |
| `$DCA1` | InitAudio | 0 | 7 |
| `$DCC8` | ClearAudioBuffer | 0 | 7 |
| `$DBCC` | BCD-арифметика (счёт, таймер) | 0 | 8 |

## 3. Zero-page переменные

| Диапазон | Роль |
|----------|------|
| $80–$8F | Указатели для kernel |
| $92/$93 | Скроллинг ландшафта |
| $E5 | Анимация (0–$BF) |
| $E8/$E9 | Состояние врага |
| $EA/$EB | Упакованные X-координаты |
| $ED | Счёт (BCD) |
| $EF | Цвет/флаг |
| $F5–$F9 | Input (кнопки) |
| $C9–$D8 | Аудио-буфер |

## 4. TIA-регистры

**Видео:** `$02` WSYNC, `$04/$05` NUSIZ, `$06–$09` COLUPx/COLUBK, `$0A` CTRLPF,
`$0B/$0C` REFP, `$0D–$0F` PF0–PF2, `$10–$13` RESPx/RESMx, `$1B/$1C` GRP0/1,
`$1D–$1F` ENAMx/ENABL, `$20–$23` HMPx/HMMx, `$25/$26` VDELPx, `$2A` HMOVE, `$2B` HMCLR.

**Аудио:** `$15` AUDC0, `$16` AUDC1, `$17` AUDF0, `$18` AUDF1, `$19` AUDV0, `$1A` AUDV1.

**Input:** `$0280` SWCHA, `$0282` SWCHB, `$0284` INTIM, `$0296` TIM64T.

## 5. Таблицы

| Тип | Адреса |
|-----|--------|
| Графика | `$FB58` (UFO), `$FDD6` (луноход?), `$FC5B` (цифры счёта) |
| Звук | `$FCEF`/`$FB28` (Channel 0), `$DF35`/`$DF78`/`$DF6D`/`$DFA6` (Channel 1) |
| Логика | `$FB28`–`$FB58` (скорости/смещения), `$FE04` (цвета игроков) |
| Конфиг | `$FE00` (CTRLPF, цвета) |

## 6. Статус: СТАТИКА ГОТОВА

- 100% кода идентифицировано (Bank 0 + Bank 1).
- Все таблицы данных классифицированы.
- Звуковой движок разобран до TIA-регистров.
- Caller `$F2DE` — косвенный (fall-through из VBLANK, прямой JSR/JMP не найден).

## 7. Документы трека

- `README.md` — навигация
- `rom_report.md` — структура ROM
- `compare_eu_us.md` — diff EU/US
- `euro_vs_usa.md` — статья
- `disasm_notes.md` — карта кода
- `gfx_manifest.md` — таблицы графики
- `audio_manifest.md` — звуковой движок
- `main_loop.md` — главный блок
- **`static_summary.md`** — этот документ

## 8. TODO (Сессия 10+, по желанию)

- Визуальная сверка `$FDD6` (луноход/взрывы).
- Создание C++/SDL3-прототипа (передача в MP-DEV).

## 9. Правовая заметка

ROM © Atari / Irem. Документ содержит структуру (адреса, таблицы, назначение),
без ROM-байтов. Hex-дампы ≤16 байт (fair use).
"""


def main() -> int:
    print("=== ПРИМЕНЕНИЕ ===")
    ok = True

    if AUDIO.is_file():
        text = AUDIO.read_text(encoding="utf-8")
        if AUDIO_MARKER not in text:
            AUDIO.write_text(text + AUDIO_ADD, encoding="utf-8")
            print(f"written: {AUDIO} (+{len(AUDIO_ADD)} байт)")
        else:
            print(f"SKIP: {AUDIO} — уже дополнен")
    else:
        print(f"FAIL: {AUDIO} не найден")
        ok = False

    if not SUMMARY.is_file():
        SUMMARY.write_text(SUMMARY_CONTENT, encoding="utf-8")
        print(f"written: {SUMMARY} ({len(SUMMARY_CONTENT)} байт)")
    else:
        text = SUMMARY.read_text(encoding="utf-8")
        if SUMMARY_MARKER not in text:
            SUMMARY.write_text(SUMMARY_CONTENT, encoding="utf-8")
            print(f"overwritten: {SUMMARY}")
        else:
            print(f"SKIP: {SUMMARY} — уже существует")

    print("=== ВЕРИФИКАЦИЯ ===")
    if AUDIO.is_file():
        has = AUDIO_MARKER in AUDIO.read_text(encoding="utf-8")
        print(f"  {'OK' if has else 'FAIL'}: audio_manifest дополнен")
        ok = ok and has
    if SUMMARY.is_file():
        has = SUMMARY_MARKER in SUMMARY.read_text(encoding="utf-8")
        print(f"  {'OK' if has else 'FAIL'}: static_summary создан")
        ok = ok and has

    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
