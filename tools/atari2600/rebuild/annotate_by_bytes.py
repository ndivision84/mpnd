#!/usr/bin/env python3
"""annotate_by_bytes.py — поиск таблиц по уникальным байтам и добавление комментариев."""
import re
from pathlib import Path

def annotate_by_bytes(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # Уникальные последовательности байтов для поиска
    signatures = {
        "18, FC, 18, 7E": " ; СПРАЙТ: Луноход (игрок)",
        "5A, 52, 5A, 42, 3C": " ; СПРАЙТ: НЛО (жёлтая тарелка)",
        "EC, D1, B6, 9B": " ; СПРАЙТ: Кратер (яма)",
        "FF, 0F, FF, 0F": " ; ТАБЛИЦА: Частоты звука (AUDF0)",
        "00, 06, 00, 06": " ; ТАБЛИЦА: Громкость звука (AUDV0)",
        "44, 0E, 72, D6": " ; ТАБЛИЦА: Цвета игроков и Playfield",
    }
    
    count = 0
    lines = text.splitlines()
    
    for i, line in enumerate(lines):
        # Пропускаем, если комментарий уже есть
        if ';' in line:
            continue
            
        # Ищем сигнатуры в строке (игнорируя пробелы и формат)
        # Distella пишет .byte $18,$FC... или .byte 18,FC...
        for sig, comment in signatures.items():
            # Создаём регулярное выражение, которое ищет байты в любом регистре и с $ или без
            pattern = r'\$?' + r',\s*\$?'.join(sig.split(', '))
            if re.search(pattern, line, re.IGNORECASE):
                # Добавляем комментарий
                lines[i] = line + comment
                count += 1
                break
                
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} комментариев к таблицам по байтам.")

if __name__ == "__main__":
    print("=== Annotate by Bytes ===")
    annotate_by_bytes("bank1.asm")
