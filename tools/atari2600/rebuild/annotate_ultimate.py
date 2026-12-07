#!/usr/bin/env python3
"""annotate_ultimate.py — тотальная аннотация bank1.asm (карта, данные, код)."""
import re
from pathlib import Path

def annotate(file_path: str):
    p = Path(file_path)
    if not p.is_file():
        print(f"SKIP: {file_path} не найден")
        return
    
    text = p.read_text(encoding="utf-8")
    
    # 1. ДОБАВЛЯЕМ ПОЛНУЮ КАРТУ АССЕТОВ В НАЧАЛО
    asset_map = """
; ============================================================================
; КАРТА АССЕТОВ (СПРАЙТЫ И ТАБЛИЦЫ)
; ============================================================================
; --- ГРАФИКА (SPRITES) ---
; $FB58 : Спрайт кратера (ямы от бомб) / 16 байт
; $FB60 : Спрайт НЛО (Жёлтая тарелка) / 8 байт
; $FDD6 : Спрайт Лунохода (игрок) / 8 байт
; $FC5B : Спрайт цифр счёта (0-9, A-F) / 16 байт
; $FE00 : Цвета игроков и конфигурация Playfield / 16 байт
;
; --- ТАБЛИЦЫ ДАННЫХ ---
; $FB28 : Громкость звука (AUDV0) для разных событий / 16 байт
; $FB3D : Скорости и таймеры врагов / 16 байт
; $FB41 : Смещения врагов по X / 16 байт
; $FCC9 : Y-позиции пуль / 16 байт
; $FCEF : Частоты звука (AUDF0) / 16 байт
; $F002 : Типы сигналов (AUDC0) / 16 байт
; $FCFF, $FC4F, $FD23, $FD2F : Маски и координаты для отрисовки / 16 байт
; ============================================================================

"""
    if "КАРТА АССЕТОВ" not in text:
        text = asset_map + text
        print("OK: Добавлена карта ассетов в начало файла.")

    # 2. INLINE-КОММЕНТАРИИ ДЛЯ ДАННЫХ
    data_comments = {
        "LFB58:": " ; СПРАЙТ: Кратер (16 байт, графика ямы)",
        "LFB60:": " ; СПРАЙТ: НЛО (8 байт, жёлтая тарелка)",
        "LFDD6:": " ; СПРАЙТ: Луноход (8 байт, игрок)",
        "LFC5B:": " ; СПРАЙТ: Цифры счёта (16 байт)",
        "LFB28:": " ; ТАБЛИЦА: Громкость звука (AUDV0)",
        "LFB3D:": " ; ТАБЛИЦА: Скорости врагов",
        "LFB41:": " ; ТАБЛИЦА: Смещения врагов по X",
        "LFCC9:": " ; ТАБЛИЦА: Y-позиции пуль",
        "LFCEF:": " ; ТАБЛИЦА: Частоты звука (AUDF0)",
        "LFE00:": " ; ТАБЛИЦА: Цвета игроков и Playfield",
    }
    
    count_data = 0
    lines = text.splitlines()
    for i, line in enumerate(lines):
        for label, comment in data_comments.items():
            if line.startswith(label) and ';' not in line:
                # Добавляем комментарий в конец строки (или сверху)
                lines[i] = line + comment
                count_data += 1
                break
    text = "\n".join(lines) + "\n"
    print(f"OK: Добавлено {count_data} inline-комментариев к данным.")

    # 3. ПОШАГОВЫЕ КОММЕНТАРИИ ДЛЯ ЛОГИКИ (ВРАГИ)
    enemy_logic = """
; --- ЛОГИКА ВРАГОВ: ВЫБОР ТИПА ---
; Загружаем индекс врага в E8 (0=Серый, 1=Жёлтый, 2=Фиолетовый)
"""
    if "ЛОГИКА ВРАГОВ: ВЫБОР ТИПА" not in text:
        # Ищем LDY $E8 и вставляем комментарий перед ним
        pattern = r"^(\s*LDY\s+\$?E8\b.*)$"
        if re.search(pattern, text, re.MULTILINE):
            text = re.sub(pattern, enemy_logic + r"\n\1", text, count=1, flags=re.MULTILINE)
            print("OK: Добавлен комментарий к LDY $E8 (выбор врага).")

    # 4. ПОШАГОВЫЕ КОММЕНТАРИИ ДЛЯ ФИЗИКИ (ТАЙМЕРЫ)
    timer_logic = """
; --- ТАЙМЕРЫ ВРАГОВ: E9 ---
; Увеличиваем таймер врага и сравниваем с таблицей скоростей (FB3D)
"""
    if "ТАЙМЕРЫ ВРАГОВ: E9" not in text:
        pattern = r"^(\s*LDA\s+\$?E9\b.*)$"
        if re.search(pattern, text, re.MULTILINE):
            text = re.sub(pattern, timer_logic + r"\n\1", text, count=1, flags=re.MULTILINE)
            print("OK: Добавлен комментарий к LDA $E9 (таймер).")

    p.write_text(text, encoding="utf-8")
    print("Готово.")

if __name__ == "__main__":
    print("=== Ultimate Annotation for Bank 1 ===")
    annotate("bank1.asm")
