#!/usr/bin/env python3
"""annotate_logic_deep.py — глубокие inline-комментарии к логике игры."""
from pathlib import Path
import re

def annotate_deep(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # Словарь: (паттерн для поиска, комментарий)
    # Паттерны ищем строго по началу строки и коду
    rules = {
        # Логика кадров и анимации
        r"(\s+LDX \$E5)": " ; Загружаем счетчик анимации",
        r"(\s+INX)": " ; Увеличиваем анимацию",
        r"(\s+CPX #\$C0)": " ; Достигли конца цикла (192 кадра)?",
        r"(\s+STX \$E5)": " ; Сохраняем обновленный счетчик анимации",
        
        # Логика врагов (Спавн и таймеры)
        r"(\s+LDY \$E8)": " ; Загружаем индекс типа врага (0, 1, 2)",
        r"(\s+LDA \$E9)": " ; Загружаем таймер текущего врага",
        r"(\s+INC \$E9)": " ; Увеличиваем таймер",
        r"(\s+CMP \$FB3D,Y)": " ; Сравниваем с таблицей скоростей для этого врага",
        r"(\s+ADC \$FB41,Y)": " ; Добавляем смещение X для этого врага",
        r"(\s+LDA \$FB28,X)": " ; Загружаем тип/громкость врага из таблицы",
        
        # Ввод (Игрок)
        r"(\s+LDA \$F8)": " ; Читаем ввод кнопки огня",
        r"(\s+AND #\$F0)": " ; Проверяем нажатие (биты 4-7)",
        
        # Звук (вызовы AUDF0/AUDV0)
        r"(\s+LDA \$FCEF,X)": " ; Частота звука (AUDF0)",
        r"(\s+STA \$17)": " ; Записываем частоту в AUDF0",
        r"(\s+LDA \$FB28,X)": " ; Громкость звука (AUDV0)",
        r"(\s+STA \$19)": " ; Записываем громкость в AUDV0",
    }
    
    count = 0
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if ';' in line: # Пропускаем, если уже есть комментарий
            continue
            
        for pattern, comment in rules.items():
            # Ищем паттерн в строке (с учетом отступов)
            if re.search(pattern, line, re.IGNORECASE):
                # Добавляем комментарий, выравнивая по 40 символу для красоты
                code_part = line.split(';')[0].rstrip()
                if len(code_part) < 40:
                    padded = code_part.ljust(40)
                else:
                    padded = code_part + " "
                lines[i] = f"{padded}; {comment}"
                count += 1
                break # Переходим к следующей строке
                
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} глубоких inline-комментариев.")

if __name__ == "__main__":
    print("=== Deep Logic Annotations (v2) ===")
    annotate_deep("bank1.asm")
