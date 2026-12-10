#!/usr/bin/env python3
"""patch_130_2600_hidden_md.py — создаёт docs/atari2600/hidden_code_d80e.md.

Генерирует полный дизасм блока LD80E (из radare2) с метками и комментариями.
Не трогает bank0.asm — сборка остаётся стабильной.
"""
import subprocess
import re
import sys
from pathlib import Path

BIN = Path("/Users/abayrak/Downloads/mpng/work/2600/bank0.bin")
TARGET = Path("docs/atari2600/hidden_code_d80e.md")
MARKER = "# hidden_code_d80e.md"

BRANCH_OPS = {'BMI', 'BNE', 'BEQ', 'BCS', 'BCC', 'BPL', 'BVC', 'BVS', 'JMP', 'JSR'}
ACC_OPS = {'ASL', 'LSR', 'ROL', 'ROR', 'INC', 'DEC'}

def get_r2_disasm():
    print("Запуск radare2 для LD80E...")
    cmd = [
        "r2", "-a", "6502", "-b", "8", "-m", "0xD000", "-q",
        "-c", "e scr.color=0; pd 500 @ 0xD80E; q",
        str(BIN)
    ]
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def parse_line(line: str):
    line = ''.join(c if c.isascii() else ' ' for c in line)
    idx = line.find('0x00')
    if idx < 0:
        return None
    rest = line[idx:].strip()
    parts = rest.split()
    if len(parts) < 3:
        return None
    try:
        addr = int(parts[0][2:], 16)
    except ValueError:
        return None
    op = parts[2].upper()
    args = ' '.join(parts[3:]) if len(parts) > 3 else ''
    return addr, op, args

def convert_args_md(op: str, args: str) -> str:
    """Для MD-файла: используем метки LXXXX для всех адресов."""
    if op in ACC_OPS:
        if args.upper() == 'A':
            return ''
        return args.strip()
    
    if op in BRANCH_OPS:
        targets = re.findall(r'0x([0-9a-f]+)', args)
        if targets:
            target = int(targets[-1], 16)
            return f"L{target:04X}"
        return args
    
    def replace_hex(m):
        val = int(m.group(1), 16)
        if val < 0x100:
            return f"${val:02X}"
        return f"L{val:04X}"
    
    args = re.sub(r'0x([0-9a-f]+)', replace_hex, args)
    args = re.sub(r',\s*x', ',X', args, flags=re.IGNORECASE)
    args = re.sub(r',\s*y', ',Y', args, flags=re.IGNORECASE)
    return args

def main() -> int:
    if not BIN.is_file():
        print(f"ERROR: {BIN} не найден")
        return 1

    r2_out = get_r2_disasm()
    if not r2_out.strip():
        print("ERROR: radare2 не выдал результат")
        return 1

    instructions = []
    for line in r2_out.splitlines():
        parsed = parse_line(line)
        if parsed:
            instructions.append(parsed)

    if not instructions:
        print("ERROR: не удалось распарсить ни одной инструкции")
        return 1

    print(f"  Парсинг: {len(instructions)} инструкций")

    # Собираем все цели (для меток)
    targets = set()
    for addr, op, args in instructions:
        if op in BRANCH_OPS or op in ('JMP', 'JSR'):
            m = re.search(r'0x([0-9a-f]+)', args)
            if m:
                target = int(m.group(1), 16)
                if 0xD80E <= target < 0xDBAC:
                    targets.add(target)
        # Также добавляем адреса из операндов (LDD20, LDD40 и т.д.)
        for m in re.finditer(r'0x([0-9a-f]+)', args):
            val = int(m.group(1), 16)
            if 0xD80E <= val < 0xDBAC:
                targets.add(val)

    # Генерируем MD
    md_lines = [
        "# Скрытый код LD80E (Bank 0)",
        "",
        "Этот блок был ошибочно помечен Distella как `.byte` (данные),",
        "потому что не удалось отследить косвенный переход `JMP.ind ($0080)` из `LD7FB`.",
        "",
        "**Дизассемблировано через radare2** (рекурсивный анализ).",
        "",
        "## Структура блока",
        "",
        "- **Адрес:** `$D80E` – `$DBAB` (~926 байт)",
        "- **Назначение:** Game Loop / VBLANK Update (обработка ввода, скроллинг, коллизии, обновление объектов).",
        "",
        "## Код",
        "",
        "```assembly",
    ]

    for addr, op, args in instructions:
        if addr >= 0xDBAC:
            break
        if addr in targets:
            md_lines.append(f"L{addr:04X}:")
        new_args = convert_args_md(op, args)
        if new_args:
            md_lines.append(f"       {op:<3} {new_args}")
        else:
            md_lines.append(f"       {op}")

    md_lines.append("```")
    md_lines.append("")
    md_lines.append("## Примечание")
    md_lines.append("")
    md_lines.append("Для сборки `bank0.asm` этот блок **остаётся** как `.byte`.")
    md_lines.append("Этот MD-файл — **документация для книги**, а не код для сборки.")

    TARGET.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"OK: {TARGET} создан ({len(md_lines)} строк)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
