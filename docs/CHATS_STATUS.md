# Статус чатов (на 2026-12-04, v20261204)

| Чат | Последняя сессия | Готово | В работе | Блокеры |
|---|---|---|---|---|
| **MP-DEV** | v20261105 | patch_44, patch_45 | patch_46 (TOP-10), 47 (JSON), 48 (GAME_OVER) | patch_50 (спрайты) |
| **MP-ARC** | сессия 1 ✅ | extract_patterns.py, 255 PNG | Сессия 2 (кратер/камень/яма, C1-C6) | mp-s1.1a не проверен |
| **MP-2600** | 28 сессий 🔄 | **Аннотирование**. Bank 0 разобран на 55%. Добавлены Init, Audio, BCD, таблицы. | Финальная вычистка (Сессия 29). | — |
| **MP-5200** | не начата | — | Сессия 1 (ROM recon) | — |
| **MP-MSX** | не начата | — | Сессия 1 (ROM recon) | — |
| **MP-C64** | не начата | — | Сессия 1 (ROM recon) | — |
| **MP-VIC20** | не начата | — | Сессия 1 (ROM recon) | — |
| **MP-DOS** | не начата | — | Сессия 1 (Disk recon) | — |
| **MP-APPLEII** | не начата | — | Сессия 1 (Source + Disk recon) | — |
| **MP-A8B** | не начата | — | Сессия 1 (ROM recon + compare 5200) | — |
| **MP-ST** | не начата | — | Сессия 1 (Existence check) | — |
| **MP-SORDM5** | не начата | — | Сессия 1 (ROM recon + compare MSX) | — |
| **MP-TI99** | не начата | — | Сессия 1 (ROM recon + tri-compare VDP) | — |
| **MP-ZX** | TASK-UNREALNG | Эталонный кейс (Unreal-NG) | Интеграция окружения | — |
| **MP-PORT-DENDY** | Сессия 1 | FCEUX 2.7.0 | ROM-каркас, базовый геймплей | — |
| **MP-PORT-UKNC** | Сессия 1 | eCat 4.5.0, gfour | Skeleton, изучение libppu | — |
| **MP-SND** | сессия 0 ✅ | audio_design, sounds_manifest | patch_49 (skeleton) | C1-C6 (MP-ARC) |
| **MP-MNG** | сессия 1 | VERSION v20261204, NEWS, ROADMAP | WORKFLOW.md | — |

## Завершённые треки
- **MP-2600** — статический анализ завершён (2026-12-04).

## Кросс-зависимости
- MP-ARC → MP-DEV (спрайты, C1-C6)
- MP-SND → MP-DEV (patch_51, аудио)

## Решения
- MP-2600 закрыт. `static_summary.md` передан в MP-DEV.
