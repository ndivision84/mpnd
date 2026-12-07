#!/usr/bin/env python3
"""analyze_scoring.py — ищет полные паттерны начисления очков в ROM."""
import re

def find_scoring_patterns(data, base_addr):
    """Ищет ADC с последующей записью в Score (обычно $FA-$FF)."""
    results = []
    # Паттерн: ADC #$XX (69 XX) + STA $YY (85 YY) где YY в диапазоне $FA-$FF
    # Или: ADC $XX (65 XX) + STA $YY
    for i in range(len(data) - 4):
        if data[i] == 0x69:  # ADC #
            val = data[i+1]
            # Проверяем, есть ли STA $FA-$FF в следующих 4 байтах
            for j in range(i+2, min(i+6, len(data)-1)):
                if data[j] == 0x85 and 0xFA <= data[j+1] <= 0xFF:
                    results.append((i+base_addr, val, data[j+1]))
                    break
    return results

if __name__ == "__main__":
    for bank_name, path, base in [
        ("Bank0", "/Users/abayrak/Downloads/mpng/work/2600/bank0.bin", 0xD000),
        ("Bank1", "/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", 0xF000),
    ]:
        data = open(path, "rb").read()
        print(f"\n=== {bank_name} ===")
        results = find_scoring_patterns(data, base)
        if results:
            for addr, val, score_reg in results:
                bcd_val = f'{(val>>4)}{(val&0xF)}'
                print(f"  ${addr:04X}: ADC #${val:02X} (BCD={bcd_val}) → STA ${score_reg:02X}")
        else:
            print("  Паттернов не найдено.")
