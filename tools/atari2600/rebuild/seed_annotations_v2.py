#!/usr/bin/env python3
"""seed_annotations_v2.py — надежно добавляет базовые комментарии по инструкциям.

Ищет ключевые инструкции (TIA-регистры, init-код) и добавляет к ним
комментарии на русском, если их еще нет.
"""
import re
from pathlib import Path

# Словарь: (что ищем, что добавляем)
RULES = {
    # Инициализация
    r'\bSEI\b': 'Запретить прерывания',
    r'\bCLD\b': 'Сбросить десятичный режим',
    r'\bTXS\b': 'Инициализация стека',
    r'\bLDX\s+#\$FF\b': 'X = 255',
    
    # Синхронизация
    r'\bSTA\s+WSYNC\b': 'Ожидание сканлайна (горизонтальная синхронизация)',
    r'\bSTA\s+HMOVE\b': 'Применить горизонтальный сдвиг',
    r'\bSTA\s+HMCLR\b': 'Сбросить горизонтальный сдвиг',
    
    # Графика
    r'\bSTA\s+GRP0\b': 'GRP0 (графика игрока 0)',
    r'\bSTA\s+GRP1\b': 'GRP1 (графика игрока 1)',
    r'\bSTA\s+COLUP0\b': 'COLUP0 (цвет игрока 0)',
    r'\bSTA\s+COLUP1\b': 'COLUP1 (цвет игрока 1)',
    r'\bSTA\s+COLUBK\b': 'COLUBK (цвет фона)',
    r'\bSTA\s+PF0\b': 'PF0 (playfield 0)',
    r'\bSTA\s+PF1\b': 'PF1 (playfield 1)',
    r'\bSTA\s+PF2\b': 'PF2 (playfield 2)',
    
    # Звук
    r'\bSTA\s+AUDF0\b': 'AUDF0 (частота канала 0)',
    r'\bSTA\s+AUDV0\b': 'AUDV0 (громкость канала 0)',
    r'\bSTA\s+AUDC0\b': 'AUDC0 (тип сигнала канала 0)',
}

def apply_rules(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
        
    lines = p.read_text(encoding="utf-8").splitlines()
    modified_count = 0
    
    for i, line in enumerate(lines):
        # Пропускаем строки, где уже есть комментарий, и пустые строки
        if ';' in line or not line.strip():
            continue
            
        for pattern, comment in RULES.items():
            if re.search(pattern, line, re.IGNORECASE):
                # Добавляем комментарий с выравниванием
                # Ищем место, чтобы вставить комментарий красиво (примерно 30-й символ)
                parts = line.split(';')
                code_part = parts[0].rstrip()
                
                # Выравниваем до 32 символов
                if len(code_part) < 32:
                    padded = code_part.ljust(32)
                else:
                    padded = code_part + " "
                    
                lines[i] = f"{padded}; {comment}"
                modified_count += 1
                break # Переходим к следующей строке, если добавили комментарий
                
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {modified_count} комментариев")

if __name__ == "__main__":
    print("=== Seed annotations v2 ===")
    apply_rules("bank0.asm")
    apply_rules("bank1.asm")
    print("Готово.")
