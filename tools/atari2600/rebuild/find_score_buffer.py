#!/usr/bin/env python3
"""find_score_buffer.py — ищем запись в буфер счёта $FA-$FF через индексацию."""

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
    # 1. STA $FA,X (запись в буфер счёта с индексом)
    indexed_writes = {}
    for addr in [0xFA, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF]:
        indexed_writes[f"STA ${addr:02X},X"] = bytes([0x95, addr])
        indexed_writes[f"STA (${addr:02X}),Y"] = bytes([0x91, addr])  # indirect
    search_both(indexed_writes, "STA в буфер счёта ($FA-$FF)")
    
    # 2. Все SED + STA $ED (наши кандидаты)
    print("\n" + "=" * 60)
    print("Ищем контекст STA $ED в Bank 0")
    print("=" * 60)
    data = open("/Users/abayrak/Downloads/mpng/work/2600/bank0.bin", "rb").read()
    for addr in [0xD1E6, 0xD243]:
        off = addr - 0xD000
        print(f"\n--- ${addr:04X} (окружение 8 байт) ---")
        for i in range(max(0, off-8), min(len(data), off+8)):
            b = data[i]
            marker = " <<<" if i == off else ""
            print(f"  ${i+0xD000:04X}: {b:02X}{marker}")
