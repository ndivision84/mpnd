#!/usr/bin/env python3
"""apply_comments.py — применяет комментарии из JSON к чистому .asm.

Читает bank0.asm/bank1.asm, добавляет `; комментарий` к строкам
с метками LF54C: и т.п., используя comments_bankN.json.
Также применяет переименования меток из labels.json (если задано).

Использование:
    python3 apply_comments.py

Правовая заметка: чистый .asm генерируется из ROM (локально).
JSON — наша интеллектуальная собственность.
"""
import json
import re
import sys
from pathlib import Path

LABEL_RE = re.compile(r'^(L[0-9A-Fa-f]{4}):(\s+.*)?$')


def apply_one(asm_path: Path, json_path: Path, labels_path: Path) -> None:
    if not asm_path.is_file():
        print(f"SKIP: {asm_path} не найден")
        return
    comments = json.loads(json_path.read_text(encoding="utf-8")) if json_path.is_file() else {}
    labels = json.loads(labels_path.read_text(encoding="utf-8")) if labels_path.is_file() else {}

    out_lines = []
    for line in asm_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LABEL_RE.match(line)
        if m:
            addr_str, rest = m.groups()
            addr = f"0x{addr_str.upper()}"
            new_name = labels.get(addr_str.upper())
            if new_name and new_name != addr_str.upper():
                # переименование: LF54C → main_game_loop
                line = f"{new_name}:{rest or ''}"
            if addr in comments:
                existing = rest or ""
                existing = re.sub(r';\s*.*$', '', existing).rstrip()
                comment_text = " | ".join(comments[addr])
                line = f"{line.rstrip()}" if not existing else f"{new_name or addr_str}:{existing}  ; {comment_text}"
                if not existing:
                    line = f"{new_name or addr_str}:  ; {comment_text}"
        out_lines.append(line)

    asm_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"OK: {asm_path}")


def main() -> int:
    base = Path(__file__).resolve().parent.parent  # rebuild/
    out = Path(__file__).resolve().parent          # annotate/
    labels = out / "labels.json"

    print("=== apply_comments.py ===")
    apply_one(base / "bank0.asm", out / "comments_bank0.json", labels)
    apply_one(base / "bank1.asm", out / "comments_bank1.json", labels)
    return 0


if __name__ == "__main__":
    sys.exit(main())
