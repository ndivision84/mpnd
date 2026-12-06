#!/usr/bin/env python3
"""annotate_bank1_logic_v2.py — точечные комментарии для логики Bank 1."""
from pathlib import Path
import re

def annotate_logic(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # Словарь: (Метка или инструкция, Комментарий)
    # Комментарии вставляются ПЕРЕД указанной строкой
    annotations = {
        # Логика врагов
        "LF92D:": "; --- ОСНОВНАЯ ЛОГИКА КАДРА ---\n; Таймеры, анимация, выбор врага и проверка коллизий.",
        "LF941:": "; Анимация: счетчик $E5 (0-$BF), циклический сдвиг.",
        "LF94C:": "; Выбор врага: $E8 — индекс типа, $E9 — таймер.",
        "LF950:": "; Сравнение таймера с таблицей скоростей $FB3D,Y.",
        "LF965:": "; Загрузка цвета из таблицы $FCEF,X (для звука/графики).",
        "LF96F:": "; Загрузка типа врага из таблицы $FB28,X.",
        "LF976:": "; Проверка ввода игрока: биты $F8 (кнопка огня).",
        "LF97C:": "; Проверка переключателей консоли (SWCHB): B&W / Select / Reset.",
        
        # Коллизии (CX-регистры)
        "LDA $30": "; Проверка коллизии: Ракета 0 - Игрок 1",
        "LDA $31": "; Проверка коллизии: Ракета 1 - Игрок 0",
        "LDA $32": "; Проверка коллизии: Игрок 0 - Мяч/Поле",
        "LDA $33": "; Проверка коллизии: Игрок 1 - Мяч/Поле",
        "LDA $37": "; Проверка коллизии: Игрок 0 - Игрок 1 (Враг!)",
        
        # Звук
        "STA $17": "; Запись частоты в AUDF0 (звук канала 0)",
        "STA $19": "; Запись громкости в AUDV0 (звук канала 0)",
        
        # Таблицы
        "LFB58:": "; ТАБЛИЦА: Графика кратера (ямы после бомб)",
        "LFB60:": "; ТАБЛИЦА: Графика Жёлтого НЛО (истребитель)",
        "LFB28:": "; ТАБЛИЦА: Типы/громкость врагов",
        "LFB3D:": "; ТАБЛИЦА: Скорости/таймеры врагов",
    }
    
    count = 0
    for pattern, comment in annotations.items():
        # Экранируем спецсимволы для regex, но ищем как подстроку в начале строки
        regex_pattern = rf"^(\s*{re.escape(pattern)})"
        if re.search(regex_pattern, text, re.MULTILINE):
            text = re.sub(regex_pattern, rf"{comment}\n\1", text, count=1, flags=re.MULTILINE)
            count += 1
            
    p.write_text(text, encoding="utf-8")
    print(f"OK: {file_path} — добавлено {count} новых комментариев.")

if __name__ == "__main__":
    print("=== Deep Logic Annotations for Bank 1 ===")
    annotate_logic("bank1.asm")
