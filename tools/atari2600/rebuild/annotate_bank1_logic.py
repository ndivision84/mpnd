#!/usr/bin/env python3
"""annotate_bank1_logic.py — комментарии для игровой логики в Bank 1."""
from pathlib import Path

def annotate_logic(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    lines = p.read_text(encoding="utf-8").splitlines()
    count = 0
    
    for i, line in enumerate(lines):
        # Пропускаем строки, где уже есть комментарии или это пустая строка
        if ';' in line or not line.strip():
            continue
            
        # 1. Обработка ввода
        if "LDA $F8" in line or "LDA $f8" in line:
            lines[i] = line + " ; Чтение ввода (кнопка огня / джойстик)"
            count += 1
        elif "LDA $F9" in line or "LDA $f9" in line:
            lines[i] = line + " ; Чтение ввода (переключатели / кнопки)"
            count += 1
        elif "BIT $0282" in line:
            lines[i] = line + " ; Проверка переключателей консоли (SWCHB)"
            count += 1
            
        # 2. Проверка коллизий (TIA)
        elif "LDA CXM0P" in line or "LDA $30" in line:
            lines[i] = line + " ; Коллизия: Ракета 0 - Игрок 1"
            count += 1
        elif "LDA CXM1P" in line or "LDA $31" in line:
            lines[i] = line + " ; Коллизия: Ракета 1 - Игрок 0"
            count += 1
        elif "LDA CXP0FB" in line or "LDA $32" in line:
            lines[i] = line + " ; Коллизия: Игрок 0 - Мяч/Плейфилд"
            count += 1
        elif "LDA CXP1FB" in line or "LDA $33" in line:
            lines[i] = line + " ; Коллизия: Игрок 1 - Мяч/Плейфилд"
            count += 1
        elif "LDA CXPPMM" in line or "LDA $37" in line:
            lines[i] = line + " ; Коллизия: Игрок 0 - Игрок 1 (Враг!)"
            count += 1
            
        # 3. BCD (Счет и таймер)
        elif "SED" in line:
            lines[i] = line + " ; Включение BCD-режима (подсчет очков)"
            count += 1
        elif "CLD" in line:
            lines[i] = line + " ; Выключение BCD-режима"
            count += 1
            
        # 4. Логика врагов (из анализа главного цикла)
        elif "LDA $E9" in line:
            lines[i] = line + " ; Загрузка таймера/скорости врага"
            count += 1
        elif "CMP $FB3D,Y" in line:
            lines[i] = line + " ; Сравнение с таблицей скоростей"
            count += 1
            
        # 5. Логика звука (вызовы AUDF0/AUDV0)
        elif "LDA $FCEF,X" in line:
            lines[i] = line + " ; Загрузка частоты звука (AUDF0)"
            count += 1
        elif "STA $17" in line:
            lines[i] = line + " ; Запись в AUDF0 (частота)"
            count += 1
        elif "LDA $FB28,X" in line:
            lines[i] = line + " ; Загрузка громкости звука (AUDV0)"
            count += 1
        elif "STA $19" in line:
            lines[i] = line + " ; Запись в AUDV0 (громкость)"
            count += 1
            
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} комментариев логики")

if __name__ == "__main__":
    print("=== Logic annotations for Bank 1 ===")
    annotate_logic("bank1.asm")
