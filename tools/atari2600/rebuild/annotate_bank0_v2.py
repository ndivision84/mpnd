#!/usr/bin/env python3
"""annotate_bank0_v2.py — поиск опкодов и добавление комментариев."""
from pathlib import Path

def annotate(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    lines = p.read_text(encoding="utf-8").splitlines()
    count = 0
    
    for i, line in enumerate(lines):
        if ';' in line: # уже есть комментарий
            continue
            
        # Инициализация
        if "SEI" in line:
            lines[i] = line + " ; Отключить прерывания (начало init)"
            count += 1
        elif "SED" in line:
            lines[i] = line + " ; Включить десятичный режим (BCD)"
            count += 1
        elif "TXS" in line:
            lines[i] = line + " ; Установить указатель стека"
            count += 1
        # Аудио
        elif "JSR $DCA1" in line or "JSR init_audio" in line:
            lines[i] = line + " ; Инициализация звука"
            count += 1
        elif "JSR $DCC8" in line or "JSR clear_audio_buffer" in line:
            lines[i] = line + " ; Очистка буфера звука"
            count += 1
            
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} комментариев")

if __name__ == "__main__":
    print("=== Annotate Bank 0 (v2) ===")
    annotate("bank0.asm")
    print("Готово.")
