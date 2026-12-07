#!/usr/bin/env python3
"""annotate_playfield_final.py — финальный комментарий про камни и Playfield."""
from pathlib import Path

def annotate(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # Ищем метку LF2DE (Playfield Kernel) и вставляем перед ней блок
    block = """
; ============================================================================
; PLAYFIELD KERNEL И КАМНИ (Препятствия)
; ============================================================================
; Дорога, кратеры и камни рисуются через регистры PF0, PF1, PF2.
; 
; 1. КАМНИ: Это часть ландшафта (Playfield). Они не являются отдельными
;    спрайтами. Игрок уничтожает их выстрелом (проверка коллизий в логике).
; 
; 2. КРАТЕРЫ: После взрыва бомбы или уничтожения камня, игра модифицирует
;    байты в стеке/RAM, из которых рисуется дорога. Графика кратера ($FB58)
;    используется для отрисовки ямы.
; 
; 3. СКРОЛЛИНГ: Индексы $92 и $93 сдвигают ландшафт по мере движения.
; ============================================================================
"""
    
    if "PLAYFIELD KERNEL И КАМНИ" not in text:
        # Если есть метка LF2DE, вставляем перед ней. Иначе ищем начало блока.
        if "LF2DE:" in text:
            text = text.replace("LF2DE:", block + "\nLF2DE:", 1)
            print("OK: Блок 'PLAYFIELD KERNEL И КАМНИ' вставлен перед LF2DE.")
        else:
            # Если метки нет, ищем PLP или просто вставляем в начало
            text = block + text
            print("OK: Блок 'PLAYFIELD KERNEL И КАМНИ' вставлен в начало файла.")
    else:
        print("SKIP: Блок уже есть.")
        
    p.write_text(text, encoding="utf-8")

if __name__ == "__main__":
    print("=== Final Playfield Annotation ===")
    annotate("bank1.asm")
