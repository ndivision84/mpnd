#!/usr/bin/env python3
"""patch_132_2600_audit_bank1_v2.py — аудит bank1.asm (ANSI-fix + aaaa)."""
import subprocess
import re
import sys
from pathlib import Path

BANK1 = Path("tools/atari2600/rebuild/bank1.asm")
BIN = Path("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin")

def get_r2_functions():
    print("Запуск radare2 для анализа bank1 (aaaa, без цветов)...")
    cmd = [
        "r2", "-a", "6502", "-b", "8", "-m", "0xF000", "-q",
        "-e", "scr.color=0",
        "-c", "aaaa; afl; q",
        str(BIN)
    ]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    addrs = set()
    for line in out.splitlines():
        m = re.match(r'0x0000([0-9a-f]{4})', line.strip())
        if m:
            addrs.add(int(m.group(1), 16))
    return addrs

def get_byte_blocks():
    lines = BANK1.read_text(encoding="utf-8").split("\n")
    blocks = []
    current_addr = None
    current_label = None
    in_byte_block = False
    
    for line in lines:
        m = re.match(r'^(L[0-9A-F]{4}):', line)
        if m:
            current_label = m.group(1)
            current_addr = int(current_label[1:], 16)
        
        if ".byte" in line:
            if not in_byte_block:
                in_byte_block = True
                if current_addr is not None:
                    blocks.append((current_addr, current_label, line.strip()[:60]))
        else:
            in_byte_block = False
    
    return blocks

def main() -> int:
    if not BANK1.is_file() or not BIN.is_file():
        print("ERROR: файлы не найдены")
        return 1

    r2_funcs = get_r2_functions()
    print(f"  r2 нашёл {len(r2_funcs)} функций/кода")
    if r2_funcs:
        # Показать первые 10 для контроля
        print(f"  Примеры: {[hex(a) for a in sorted(r2_funcs)[:10]]}")

    byte_blocks = get_byte_blocks()
    print(f"  В bank1.asm найдено {len(byte_blocks)} .byte-блоков")

    suspicious = []
    for addr, label, snippet in byte_blocks:
        if addr in r2_funcs:
            suspicious.append((addr, label, snippet))

    if suspicious:
        print("\n⚠️ ВНИМАНИЕ: найдены .byte-блоки, которые r2 считает кодом:")
        for addr, label, snippet in suspicious:
            print(f"  ${addr:04X} ({label}): {snippet}")
    else:
        print("\n✅ Скрытого кода в bank1.asm не найдено (по данным r2).")

    return 0

if __name__ == "__main__":
    sys.exit(main())
