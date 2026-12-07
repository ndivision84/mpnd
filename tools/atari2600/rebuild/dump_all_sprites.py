#!/usr/bin/env python3
"""dump_all_sprites.py — выводит ASCII-графику для ВСЕХ спрайтов в блоке $FB58-$FC4E."""
def show_sprite(data: bytes, offset: int, addr: int):
    print(f"\n--- Спрайт @ ${addr:04X} (offset 0x{offset:04X}) ---")
    for i in range(8):
        b = data[offset + i]
        print(f"  {b:02X} | {b:08b}".replace('1', '#').replace('0', '.'))

if __name__ == "__main__":
    data = open("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", "rb").read()
    
    # Блок $FB58 - $FC4E (каждый спрайт по 8 байт)
    start_addr = 0xFB58
    end_addr = 0xFC4F
    
    for addr in range(start_addr, end_addr, 8):
        off = addr - 0xF000
        show_sprite(data, off, addr)
