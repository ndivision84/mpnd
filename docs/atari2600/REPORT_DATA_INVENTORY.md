# Инвентарь данных для технического отчёта MP-2600

**Назначение:** карта «глава → исходный MD → статус → что дописать».
**Формат:** русский, один `book2600.html` + один `book2600.pdf`.
**Публикация:** https://darkthrone.mooo.com/mpnd/book2600.html · .../book2600.pdf
**Дата:** 28.12.2026.

## 0. Общий статус

| Показатель | Значение |
|------------|----------|
| MD-файлов в `docs/atari2600/` | **13** |
| Каталогов (не для отчёта) | 1 (`disasm_out/`) |
| Глав (копирование + редактура) | 10 |
| Глав нужно написать с нуля | 2 (Введение, Future Work) |
| Приложений (генерируются) | 3 (A, B, C) |
| Язык | русский |
| Артефакты | `book/book2600.html`, `book/book2600.pdf` |
| SHA-256 ROM | `da012153f38b49a69abd65dd39bbcb0aa9697d323b413186f02ba628486ecb88` |
| MD5 ROM | `515046e3061b7b18aa3a551c3ae12673` |

## 1. Карта глав

| # | Глава | Источник | Статус |
|---|-------|----------|--------|
| 1 | Введение | — | 🟡 NEW |
| 2 | Контекст | `euro_vs_usa.md`, `compare_eu_us.md` | 🟢 |
| 3 | Методология и инструменты | `static_summary.md` (часть), `book_toolchain_notes.md` (кратко) | 🟢 |
| 4 | Архитектура ROM | `static_summary.md`, `main_loop.md`, **`rom_report.md`** | 🟢 |
| 5 | Карта кода | `disasm_notes.md` | 🟢 |
| 6 | Графика | `gfx_manifest.md` | 🟢 |
| 7 | Звук (TIA) | `audio_manifest.md` | 🟢 |
| 8 | Игровая механика | `game_mechanics.md` | 🟢 |
| 9 | Данные уровней | `level_data.md` (§1–7) | 🟢 |
| 10 | Скрытый код LD80E | `hidden_code_d80e.md` | 🟢 |
| 11 | Верификация | `static_summary.md` (часть), `rebuild/build_report.md`, **`rom_report.md`** (SHA/MD5) | 🟢 |
| 12 | Future Work | — | 🟡 NEW |

## 2. Приложения

| # | Приложение | Источник | Статус |
|---|-----------|----------|--------|
| A | Список патчей 100–133 | `tools/atari2600/patch_*.py` | 🟢 генерируется |
| B | Таблица адресов $DD00–$DFFF + векторы | `level_data.md`, **`rom_report.md`** | 🟢 генерируется |
| C | Глоссарий | собрать вручную | 🟡 NEW |

## 3. Доп. источники (не главы)

| Файл | Что | Использование |
|------|-----|---------------|
| `rom_report.md` | Хеши ROM, векторы 6502, карта секций, bank switching, hex-дамп | Главы 4, 11; прил. B. **Hex-дамп в отчёт не тащить** (правовая чистота) |
| `disasm_out/` | Листинги Distella (`disasm_F54C_FB51.asm`, `.bin`, `.cfg`) | **НЕ для отчёта** — рабочий материал |
| `book_toolchain_notes.md` | Опыт Rogue (инструменты PDF/HTML) | В главу 3 — кратко; целиком не публиковать |

## 4. Написать с нуля

### 4.1. Глава 1 — Введение (≈1 стр.)
- Объект: Moon Patrol (Atari 2600, USA, 8K, F8 mapper).
- ROM: SHA-256 `da012153…`, размер 8192 байта.
- Цель: полный реверс ROM + доказательство корректности.
- Метод: дизасм → аннотация → сборка → byte-for-byte proof.
- Результат: 100% статики доказано (сборка совпадает байт в байт).
- Структура отчёта: 11 глав + 3 приложения.

### 4.2. Глава 12 — Future Work (≈0.5 стр.)
- Одна строка: визуальная верификация уровней (сессия 39) — в работе.
- `MP-2600-GFX-EXTRACT` — спрайты и шрифты в PNG.
- `MP-2600-POKE-REFERENCE` — справочник POKE.
- `MP-BOOK-2600` — книга по итогам разбора.

### 4.3. Приложение C — Глоссарий (20–30 терминов)
TIA, Playfield, Kernel, Bank, F8 mapper, ROM, POKE, RORG, DASM, Distella,
byte-for-byte, ZP, NTSC/PAL, scanline, VSYNC, VBLANK, HMOVE, sprite,
missile, ball, AUDV/AUDC/AUDF, LD80E, NMI/RESET/IRQ, 6502, zero-page.

## 5. Правила редактуры «сухого» стиля

- Убрать «мы попробовали», «не получилось», «оказалось».
- Убрать процессные ссылки («в сессии N», «в чате»).
- Оставить ссылки на артефакты как источники.
- Проверить: нет тройных бэктиков, нет WIP-пометок.
- Заголовки — единый стиль, без эмодзи.
- **Hex-дамп ROM не включать** (правовая чистота).

Проверки:

    grep -n '```' docs/atari2600/report/*.md
    grep -nE 'WIP|TODO|FIXME|попробовали|не получилось' docs/atari2600/report/*.md

## 6. Пайплайн сборки

    docs/atari2600/report/*.md ─┐
    glossary/                   ─┼─► tools/atari2600/report/md2typ.py ─► book/*.typ ─┐
    appendices (генерация)      ─┘                                                    ├─► typst compile ─► book/book2600.pdf
                                        tools/atari2600/report/build_book.py ────────┘

    report/*.md + glossary ─► tools/atari2600/report/build_html.py ─► book/book2600.html

Инструменты: **Typst 0.15.1**, **Python + markdown 3.11.4** (tables, toc).
Pandoc **не используем**.

## 7. Структура каталогов

    docs/atari2600/                — исходные MD (13) + этот инвентарь
    docs/atari2600/report/         — главы отчёта (12 MD, копии/адаптации)
    docs/atari2600/report/glossary — глоссарий (C)
    tools/atari2600/report/        — md2typ.py, build_book.py, build_html.py
    book/                          — book2600.html, book2600.pdf
    book/.gitignore                — book/*.typ игнорируется

## 8. Git-политика

- Коммитим: `docs/atari2600/report/*.md`, `tools/atari2600/report/*.py`,
  `book/book2600.html`, `book/book2600.pdf`.
- `.gitignore`: `book/*.typ`, `__pycache__/`, `*.pyc`, `.DS_Store`.
- Промежуточные `.typ` не коммитятся.
- ROM-байты и hex-дампы ROM в отчёт не включаются.

## 9. Публикация

1. Собрать: `python3 tools/atari2600/report/build_book.py && python3 tools/atari2600/report/build_html.py`.
2. Проверить: `git status --short book/`, `shasum -a 256 book/book2600.pdf book/book2600.html`.
3. Hand-off в MNG tech: имена, коммит, SHA-256, отличия.
4. Проверка: `curl` + `shasum` → хеши совпадают.
5. Ссылки с главной: `/mpnd/book2600.html`, `/mpnd/book2600.pdf`.

## 10. Порядок работы

1. **Инвентарь** — этот файл (готов).
2. **Каркас отчёта:** 12 заглушек в `docs/atari2600/report/` + glossary (следующий шаг).
3. **Скрипты:** `md2typ.py`, `build_book.py`, `build_html.py`.
4. **Наполнение:** главы 2–11 (копировать + редактировать), главы 1, 12 (написать), приложения A–C (сгенерировать).
5. **Сборка:** `book2600.html` + `book2600.pdf`.
6. **Публикация:** hand-off + проверка SHA-256.
