#!/usr/bin/env python3
"""sprite_viewer_v3.py — разделяет 16-байтовую таблицу на два 8x8 спрайта."""
def show_sprite(data: bytes, offset: int, name: str):
    print(f"\n--- {name} (offset 0x{offset:04X}) ---")
    for i in range(8):
        b = data[offset + i]
        binary = f"{b:08b}"
        art = binary.replace('1', '#').replace('0', '.')
        print(f"  {b:02X} | {art}")

if __name__ == "__main__":
    data = open("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", "rb").read()
    
    # Разделяем 16 байт по $FB58 на две половинки по 8 байт
    show_sprite(data, 0x0B58, "Left Half / Frame 1 ($FB58)")
    show_sprite(data, 0x0B60, "Right Half / Frame 2 ($FB60)")
