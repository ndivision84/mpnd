# annotate/ — Инструменты аннотирования .asm

## Что здесь

| Файл | Назначение |
|------|------------|
| `extract_comments.py` | Извлекает комментарии из локальных `.asm` в JSON |
| `apply_comments.py` | Применяет JSON к чистым `.asm` (после восстановления из ROM) |
| `labels.json` | Словарь: `Lxxxx` → осмысленное имя |
| `comments_bank0.json` | Комментарии Bank 0 (по адресам) |
| `comments_bank1.json` | Комментарии Bank 1 (по адресам) |

## Workflow

### Ежедневная работа (локально)

1. Редактируем `bank0.asm` / `bank1.asm` (в родительской папке) — добавляем `; комментарий`.
2. Периодически проверяем сборку:

    bash
    ../build_rom.sh
    

   Ожидаем `✅ БАЙТ В БАЙТ СОВПАДАЕТ`.

3. После значимых правок извлекаем комментарии:

    bash
    python3 extract_comments.py
    

4. Коммитим только JSON:

    bash
    git add comments_bank0.json comments_bank1.json labels.json
    git commit -m "atari2600: annotations — session N (bank1: sprite kernel)"
    

### Восстановление (после перезагрузки / на другом компьютере)

1. Сгенерировать чистые `.asm` из ROM через Distella (или через `build_rom.sh`).
2. Применить аннотации:

    bash
    python3 apply_comments.py
    

3. Проверить сборку:

    bash
    ../build_rom.sh
    

## Правовая заметка

`bank0.asm` и `bank1.asm` содержат 100% код Atari/Irem.
Они **не коммитятся** (в `.gitignore`).
JSON содержит только адреса + тексты комментариев — наша интеллектуальная собственность.
