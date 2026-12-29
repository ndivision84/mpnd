# Приложение A — Список патчей (100–133)

Патчи в `tools/atari2600/`. Нумерация с пропусками (109, 111, 114, 115, 122, 129 отсутствуют).

| № | Патч | Назначение |
|---|------|-----------|
| 100 | `patch_100_2600_dump_fffx.py` | Дамп `$FFFx` |
| 101 | `patch_101_2600_disasm_notes_v3.py` | disasm_notes.md, v3 |
| 102 | `patch_102_2600_main_loop_md.py` | main_loop.md |
| 103 | `patch_103_2600_main_loop_v2.py` | main_loop.md, v2 |
| 104 | `patch_104_2600_playfield_md.py` | playfield.md |
| 105 | `patch_105_2600_gfx_manifest.py` | gfx_manifest.md |
| 106 | `patch_106_2600_audio_gfx_update.py` | Обновление audio/gfx |
| 107 | `patch_107_2600_audio_manifest.py` | audio_manifest.md |
| 108 | `patch_108_2600_static_summary.py` | static_summary.md |
| 110 | `patch_110_2600_gfx_enemies.py` | Типы врагов (gfx) |
| 112 | `patch_112_2600_sprites_map.py` | Карта спрайтов |
| 113 | `patch_113_2600_extralife.py` | Extra Life |
| 116 | `patch_116_2600_game_mechanics_all.py` | game_mechanics.md (полный) |
| 117 | `patch_117_2600_game_variations.py` | Game variations |
| 118 | `patch_118_2600_course_map.py` | Карта курса |
| 119 | `patch_119_2600_subroutines.py` | Субрутины |
| 120 | `patch_120_2600_session27.py` | Session 27 |
| 121 | `patch_121_2600_session28.py` | Session 28 |
| 123 | `patch_123_2600_tables_safe.py` | Таблицы (safe-edit) |
| 124 | `patch_124_2600_ldd00.py` | `LD D00` / таблицы `$DD00` |
| 125 | `patch_125_2600_title_gameover.py` | Title / Game Over |
| 126 | `patch_126_2600_gfx_fix.py` | Gfx fix |
| 127 | `patch_127_2600_gaps.py` | Gaps |
| 128 | `patch_128_2600_hidden_code.py` | Hidden code (LD80E) |
| 130 | `patch_130_2600_hidden_md.py` | hidden_code_d80e.md |
| 131 | `patch_131_2600_add_labels.py` | Добавление меток |
| 132 | `patch_132_2600_audit_bank1_v2.py` | Аудит Bank 1, v2 |
| 133 | `patch_133_2600_level_data.py` | level_data.md |

**WIP (не включён):** `patch_134_2600_level_screens.py` — генерация §8 level_data.md (визуальная верификация), untracked.

## Правовая заметка

Патчи — инструменты аннотирования; ROM-байты в них не воспроизводятся. ROM © Atari / Irem.
