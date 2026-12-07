#!/usr/bin/env python3
"""patch_112_2600_sprites_map.py — полная карта спрайтов ($FB58-$FC4E)."""
from pathlib import Path
import sys

BANK1_ASM = Path("tools/atari2600/rebuild/bank1.asm")
BANK1_BIN = Path("/Users/abayrak/Downloads/mpng/work/2600/bank1.bin")
GFX_MANIFEST = Path("docs/atari2600/gfx_manifest.md")
MARKER = "## 15. Полная карта спрайтов"

SPRITE_NAMES = {
    0xFB58: "UFO (кадр 1)",
    0xFB60: "UFO (кадр 2)",
    0xFB68: "UFO (кадр 3)",
    0xFB70: "UFO (кадр 4)",
    0xFB78: "UFO / Танк (фрагмент)",
    0xFB80: "Танк (левая часть)",
    0xFB88: "Танк (правая часть)",
    0xFB90: "Танк / Машина (фрагмент)",
    0xFB98: "Танк / Машина (фрагмент)",
    0xFBA0: "Танк (корпус)",
    0xFBA8: "Танк (гусеницы)",
    0xFBB0: "Танк / Машина (деталь)",
    0xFBB8: "Машина (левая часть)",
    0xFBC0: "Машина (правая часть)",
    0xFBC8: "Машина (деталь)",
    0xFBD0: "Машина (колёса)",
    0xFBD8: "Машина (колёса)",
    0xFBE0: "Машина (деталь)",
    0xFBE8: "Машина (деталь)",
    0xFBF0: "Кратер (воронка)",
    0xFBF8: "Кратер (продолжение)",
    0xFC00: "Мина (круг)",
    0xFC08: "Ракета (стрелка)",
    0xFC10: "Цифра 0",
    0xFC18: "Цифра 5",
    0xFC20: "Цифра 1",
    0xFC28: "Цифра 7",
    0xFC30: "Цифра 8",
    0xFC38: "Цифра 9",
    0xFC40: "Цифра 3",
    0xFC48: "Цифра 2",
}

def ascii_sprite(data, offset):
    lines = []
    for i in range(8):
        b = data[offset + i]
        lines.append(f"{b:08b}".replace('1', '#').replace('0', '.'))
    return "\n".join(lines)

def main():
    data = BANK1_BIN.read_bytes()
    text = GFX_MANIFEST.read_text(encoding="utf-8")
    if MARKER in text:
        print("SKIP: раздел 15 уже есть")
        return 0
    
    section = "\n## 15. Полная карта спрайтов ($FB58-$FC4E)\n\n"
    section += "Блок спрайтов в Bank 1 содержит графику для всех объектов: UFO, танк, машина, мина, ракета, кратер, цифры.\n\n"
    
    for addr in sorted(SPRITE_NAMES.keys()):
        off = addr - 0xF000
        name = SPRITE_NAMES[addr]
        sprite = ascii_sprite(data, off)
        section += f"### {name} (${addr:04X})\n\n```text\n{sprite}\n```\n\n"
    
    GFX_MANIFEST.write_text(text + section, encoding="utf-8")
    print(f"OK: gfx_manifest.md обновлён (+{len(section)} байт)")
    
    asm_text = BANK1_ASM.read_text(encoding="utf-8")
    if "БЛОК СПРАЙТОВ:" not in asm_text:
        comment = "; БЛОК СПРАЙТОВ: UFO, танк, машина, мина, ракета, кратер, цифры (адреса $FB58-$FC4E)\n"
        asm_text = asm_text.replace("LFB58:", comment + "LFB58:", 1)
        BANK1_ASM.write_text(asm_text, encoding="utf-8")
        print("OK: bank1.asm — добавлен комментарий-заголовок перед LFB58")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
