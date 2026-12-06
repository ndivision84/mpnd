#!/usr/bin/env python3
"""annotate_bank1_zp.py — подписывает переменные Zero-Page в Bank 1."""
from pathlib import Path

def annotate_zp(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    lines = p.read_text(encoding="utf-8").splitlines()
    
    # Словарь: (Адрес, Комментарий)
    zp_rules = [
        (" $80", " ; Указатель на данные спрайта 0"),
        (" $82", " ; Указатель на данные спрайта 1"),
        (" $84", " ; Флаг / состояние"),
        (" $89", " ; X-координата игрока 0"),
        (" $8A", " ; X-координата игрока 1"),
        (" $94", " ; X-координата (после обертки)"),
        (" $95", " ; Y-координата (после обертки)"),
        (" $96", " ; Счетчик / сдвиг"),
    ]
    
    count = 0
    for i, line in enumerate(lines):
        if ';' in line: # уже есть комментарий
            continue
            
        for addr_str, comment in zp_rules:
            if addr_str in line:
                lines[i] = line + comment
                count += 1
                break # нашли правило для этой строки, переходим к следующей
                
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} комментариев Zero-Page")

if __name__ == "__main__":
    print("=== Zero-Page annotations for Bank 1 ===")
    annotate_zp("bank1.asm")
