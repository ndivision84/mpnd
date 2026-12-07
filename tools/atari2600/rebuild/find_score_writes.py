#!/usr/bin/env python3
"""find_score_writes.py — ищем запись в счёт и BCD-режим."""
import sys

def search_both(opcode_map, title):
    print(f"\n=== {title} ===")
    for bank_name, path, base in [
        ("Bank0", "/Users/abayrak/Downloads/mpng/work/2600/bank0.bin", 0xD000),
        ("Bank1", "/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", 0xF000),
    ]:
        data = open(path, "rb").read()
        for name, pat in opcode_map.items():
            idx = 0; hits = []
            while True:
                i = data.find(pat, idx)
                if i < 0: break
                hits.append(i); idx = i + 1
            if hits:
                print(f"  {bank_name} {name}: {len(hits)} — {['0x%04X' % (h+base) for h in hits[:6]]}")

if __name__ == "__main__":
    # 1. Запись в счёт (STA $FA-$FF и STA $ED)
    print("=" * 60)
    print("ПОИСК: где записывается счёт?")
    print("=" * 60)
    score_writes = {}
    for addr in [0xED, 0xFA, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF]:
        score_writes[f"STA ${addr:02X}"] = bytes([0x85, addr])
    search_both(score_writes, "STA (запись в счёт)")
    
    # 2. SED / CLD (десятичная арифметика)
    print("\n" + "=" * 60)
    print("ПОИСК: SED (начало BCD) и CLD (конец BCD)")
    print("=" * 60)
    for bank_name, path, base in [
        ("Bank0", "/Users/abayrak/Downloads/mpng/work/2600/bank0.bin", 0xD000),
        ("Bank1", "/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", 0xF000),
    ]:
        data = open(path, "rb").read()
        for name, opcode in [("SED", 0xF8), ("CLD", 0xD8)]:
            idx = 0; hits = []
            while True:
                i = data.find(bytes([opcode]), idx)
                if i < 0: break
                hits.append(i); idx = i + 1
            if hits:
                print(f"  {bank_name} {name}: {len(hits)} — {['0x%04X' % (h+base) for h in hits[:6]]}")
