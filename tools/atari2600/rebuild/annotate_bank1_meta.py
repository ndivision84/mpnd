#!/usr/bin/env python3
"""annotate_bank1_meta.py — добавляет блочные комментарии к меткам в Bank 1."""
from pathlib import Path
import re

def annotate_meta(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    meta_blocks = {
        "LF54C": "\n; ==========================================\n; ГЛАВНЫЙ ИГРОВОЙ ЦИКЛ (Sprite Kernel)\n; Отрисовка спрайтов, обработка счета, логика кадра.\n; ==========================================",
        "LF2DE": "\n; ==========================================\n; PLAYFIELD KERNEL\n; Отрисовка ландшафта (дороги/холмов) через PF0/PF1/PF2.\n; ==========================================",
        "LFD4D": "\n; ==========================================\n; CORE RENDER KERNEL\n; Универсальный цикл отрисовки (6 указателей из Zero-Page).\n; ==========================================",
        "LF92D": "\n; ==========================================\n; ЛОГИКА КАДРА\n; Таймеры, анимация, проверка столкновений.\n; ==========================================",
    }
    
    count = 0
    for label, comment in meta_blocks.items():
        pattern = rf"^({label}:)"
        if re.search(pattern, text, re.MULTILINE):
            text = re.sub(pattern, rf"{comment}\n\1", text, count=1, flags=re.MULTILINE)
            count += 1
            
    p.write_text(text, encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} блочных комментариев")

if __name__ == "__main__":
    print("=== Meta annotations for Bank 1 ===")
    annotate_meta("bank1.asm")
