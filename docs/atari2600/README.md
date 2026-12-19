# Atari 2600 — Moon Patrol Reversing (трек MP-2600)

Изолированный исследовательский трек: разбор версии Moon Patrol для Atari 2600
(`mp_u.a26` — USA, `mp_e.a26` — Europa). Не пересекается с аркадным
реверсом (MP-ARC) и разработкой (MP-DEV).

## Карта документов

| Документ | О чём |
|----------|-------|
| [rom_report.md](./rom_report.md) | структура ROM mp_u.a26: размер, векторы, $1FFx/$FFFx |
| [compare_eu_us.md](./compare_eu_us.md) | полный побайтовый diff EU vs US (31 блок, 1735 байт) |
| [euro_vs_usa.md](./euro_vs_usa.md) | статья: интерпретация diff, базовый ROM = mp_u |
| [disasm_notes.md](./disasm_notes.md) | карта кода/данных, hot-start, спрайт-таблицы |
| [gfx_manifest.md](./gfx_manifest.md) | манифест спрайтов: адреса, размеры, гипотезы |

## Инструменты (`tools/atari2600/`)

| Скрипт | Назначение |
|--------|------------|
| `dump_2600.py` | дамп ROM: размер, векторы, bank switching, hex |
| `compare_2600.py` | побайтовое сравнение двух ROM |
| `patch_100_2600_dump_fffx.py` | патч: расширение dump на $FFF4–$FFFB |

## Базовый ROM

**`mp_u.a26` (USA, NTSC, 8K, F8)** — эталон для реверса. EU — secondary
reference для PAL-специфики (тайминги, палитры).

## ROM — вне git

Файлы лежат в `~/Downloads/mpng/2600/` (в `.gitignore`: `orig_rom_2600/`).
SHA-256 зафиксированы в rom_report.md. В репозиторий не коммитятся.

## Правовая заметка

Moon Patrol © Atari / Irem. Документы содержат метаданные (адреса, размеры,
структуру), не ROM-данные. Hex-фрагменты — минимально необходимые.

- `book_toolchain_notes.md` — инструменты для будущей книги MP-BOOK-2600 (опыт из проекта Rogue).
