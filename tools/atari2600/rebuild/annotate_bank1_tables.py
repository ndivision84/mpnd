#!/usr/bin/env python3
"""annotate_bank1_tables.py — подписывает таблицы данных и векторы в Bank 1."""
from pathlib import Path
import re

def annotate_tables(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # Описания таблиц (ищем метки вида Lxxxx:)
    table_labels = {
        "LFB28": "Таблица громкости звука (AUDV0)",
        "LFB3D": "Таблица скоростей/таймеров врагов",
        "LFB41": "Таблица X-смещений врагов",
        "LFB58": "Графика спрайта НЛО (UFO)",
        "LFCC9": "Таблица Y-позиций пуль",
        "LFCEF": "Таблица частот звука (AUDF0)",
        "LFDD6": "Графика спрайта лунохода / взрывов",
        "LFE00": "Цвета игроков и конфигурация Playfield",
        "LFE04": "Палитра цветов (TIA hues)",
    }
    
    count = 0
    for label, comment in table_labels.items():
        # Ищем метку в начале строки
        pattern = rf"^({label}:)"
        if re.search(pattern, text, re.MULTILINE):
            # Вставляем комментарий перед меткой
            replacement = f"; {comment}\n\\1"
            text = re.sub(pattern, replacement, text, count=1, flags=re.MULTILINE)
            count += 1
            
    # Векторы прерываний (в самом конце файла, по адресам $FFFA-$FFFF)
    vector_comments = {
        "LFFFA": "Вектор NMI (Non-Maskable Interrupt)",
        "LFFFC": "Вектор RESET (Старт системы)",
        "LFFFE": "Вектор IRQ (Maskable Interrupt)",
    }
    
    for label, comment in vector_comments.items():
        pattern = rf"^({label}:)"
        if re.search(pattern, text, re.MULTILINE):
            replacement = f"; {comment}\n\\1"
            text = re.sub(pattern, replacement, text, count=1, flags=re.MULTILINE)
            count += 1
            
    p.write_text(text, encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} комментариев к таблицам и векторам")

if __name__ == "__main__":
    print("=== Table annotations for Bank 1 ===")
    annotate_tables("bank1.asm")
