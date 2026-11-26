#!/usr/bin/env python3
"""patch_100_2600_dump_fffx.py — расширить dump_2600.py на поиск $FFF4–$FFFB.

Причина: реальный bank switching в mp_u.a26 идёт через mirror-адреса
$FFF8/$FFF9 (инструкции закодированы как 8D F8 FF), а не $1FF8/$1FF9.
Оригинальный dump_2600.py ищет только $1FF4–$1FFB, поэтому секция 3
в rom_report.md пустая. Патч добавляет $FFF4–$FFFB, сохраняя $1FFx.

Идемпотентен: повторный запуск → SKIP. Defensive: нет якоря → SKIP, не падает.
Pure stdlib: pathlib, re, sys, py_compile.

Правовая заметка: ROM © Atari / Irem. Патч меняет только инструмент.
"""
import re
import sys
from pathlib import Path

TARGET = Path("tools/atari2600/dump_2600.py")

MARKER = "# === PATCH_100: FFFx mirrors for bank switching ==="

OLD_BLOCK = '''    patterns = {}
    for low in range(0xF4, 0xFC):
        addr = 0x1F00 | low
        le = bytes([low, 0x1F])
        for opname, opcode in (("LDA", 0xAD), ("STA", 0x8D)):
            patterns[f"{opname} ${addr:04X}"] = bytes([opcode]) + le
    return patterns'''

NEW_BLOCK = '''    patterns = {}
    # PATCH_100: $1FF4-$1FFB (cart) + $FFF4-$FFFB (mirror, hot-start stubs)
    for high in (0x1F, 0xFF):
        for low in range(0xF4, 0xFC):
            addr = (high << 8) | low
            le = bytes([low, high])
            for opname, opcode in (("LDA", 0xAD), ("STA", 0x8D)):
                patterns[f"{opname} ${addr:04X}"] = bytes([opcode]) + le
    return patterns'''


def diagnostics(text: str) -> str:
    print("=== ДИАГНОСТИКА (до) ===")
    print(f"target: {TARGET}")
    if not TARGET.is_file():
        return "NO_FILE"
    print(f"size:   {TARGET.stat().st_size} байт")
    if MARKER in text:
        return "ALREADY_PATCHED"
    if OLD_BLOCK not in text:
        return "ANCHOR_NOT_FOUND"
    print("anchor: OK (build_bank_patterns со $1FFx найден)")
    return "READY"


def apply_patch(text: str) -> str:
    print("=== ПРИМЕНЕНИЕ ===")
    new_text = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    new_text = re.sub(
        r"(def build_bank_patterns\(\):)",
        MARKER + "\n" + r"\1",
        new_text,
        count=1,
    )
    TARGET.write_text(new_text, encoding="utf-8")
    print(f"written: {TARGET} ({len(new_text)} байт)")
    return new_text


def verify(new_text: str) -> bool:
    print("=== ВЕРИФИКАЦИЯ ===")
    if MARKER not in new_text:
        print("FAIL: маркер не найден")
        return False
    if "0xFF" not in new_text:
        print("FAIL: цикл по $FFFx не найден")
        return False
    if OLD_BLOCK in new_text:
        print("FAIL: старый блок остался")
        return False
    import py_compile
    try:
        py_compile.compile(str(TARGET), doraise=True)
    except py_compile.PyCompileError as e:
        print(f"FAIL: py_compile — {e}")
        return False
    print("OK: маркер, цикл, py_compile")
    return True


def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден (запускайте из корня mpng_src/)")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    state = diagnostics(text)
    if state == "NO_FILE":
        return 1
    if state == "ALREADY_PATCHED":
        print("SKIP: patch_100 already present")
        return 0
    if state == "ANCHOR_NOT_FOUND":
        print("SKIP: anchor not found in dump_2600.py")
        return 0
    new_text = apply_patch(text)
    ok = verify(new_text)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
