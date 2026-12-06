#!/usr/bin/env python3
"""sprite_viewer.py — визуализация спрайтов (ASCII-safe)."""

def show_sprite(data: bytes, offset: int, name: str, height: int = 8, width: int = 8):
    print(f"\n--- {name} (offset 0x{offset:04X}) ---")
    for i in range(height):
        if width == 16:
            b1 = data[offset + i*2]
            b2 = data[offset + i*2 + 1]
            binary = f"{b1:08b}{b2:08b}"
            hexs = f"{b1:02X} {b2:02X}"
        else:
            b1 = data[offset + i]
            binary = f"{b1:08b}"
            hexs = f"{b1:02X}"
            
        # Используем # и . (терминал точно отобразит)
        art = binary.replace('1', '#').replace('0', '.')
        print(f"  {hexs} | {art}")

if __name__ == "__main__":
    data = open("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin", "rb").read()
    print("=== SPRITE VIEWER (ASCII-safe) ===")
    
    show_sprite(data, 0x0B58, "Big UFO ($FB58) 16x8", height=8, width=16)
    show_sprite(data, 0x0DDB, "Lunar Rover ($FDDB) 8x8", height=8, width=8)
    show_sprite(data, 0x0B60, "Small UFO ($FB60) 8x8", height=8, width=8)
