#!/usr/bin/env python3
"""find_scoring.py — поиск BCD-констант начисления очков в ROM."""
import re

def find_patterns(data, patterns, base_addr):
    results = []
    for name, pattern in patterns.items():
        idx = 0
        hits = []
        while True:
            i = data.find(pattern, idx)
            if i < 0: break
            hits.append(i); idx = i + 1
        if hits:
            results.append((name, hits))
    return results

if __name__ == "__main__":
    # Bank 1 (главный код)
    data1 = open("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", "rb").read()
    # Bank 0 (возможно, там тоже есть подсчёт)
    data0 = open("/Users/abayrak/Downloads/mpng/work/2600/bank0.bin", "rb").read()
    
    # Ищем ADC #$XX (опкод 69)
    patterns_adc = {
        "50 (мин/бонус)": bytes([0x69, 0x50]),
        "80 (камень)":    bytes([0x69, 0x80]),
        "01 (100 очков)": bytes([0x69, 0x01]),
        "02 (200 очков)": bytes([0x69, 0x02]),
        "05 (500 очков)": bytes([0x69, 0x05]),
        "08 (800 очков)": bytes([0x69, 0x08]),
        "10 (1000 очков)":bytes([0x69, 0x10]),
    }
    
    print("=== BANK 1 (F000-F7FF) ===")
    for name, hits in find_patterns(data1, patterns_adc, 0xF000):
        print(f"  ADC #{name}: {len(hits)} — {['0x%04X' % (h+0xF000) for h in hits[:5]]}")
    
    print("\n=== BANK 0 (D000-D7FF) ===")
    for name, hits in find_patterns(data0, patterns_adc, 0xD000):
        print(f"  ADC #{name}: {len(hits)} — {['0x%04X' % (h+0xD000) for h in hits[:5]]}")
    
    # Дополнительно: ищем таблицы с BCD-значениями (50, 80, 01, 02, 05, 08, 10 подряд)
    print("\n=== Поиск возможных таблиц очков (последовательности BCD) ===")
    # Ищем пары: 50, 80 (очки за прыжок)
    for name, seq in [
        ("50 80", bytes([0x50, 0x80])),
        ("01 02 05", bytes([0x01, 0x02, 0x05])),
        ("10 50", bytes([0x10, 0x50])),
    ]:
        hits = []
        idx = 0
        while True:
            i = data1.find(seq, idx)
            if i < 0: break
            hits.append(i); idx = i + 1
        if hits:
            print(f"  Sequence {name}: {len(hits)} — {['0x%04X' % (h+0xF000) for h in hits[:3]]}")
