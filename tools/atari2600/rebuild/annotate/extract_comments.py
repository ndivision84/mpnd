#!/usr/bin/env python3
"""extract_comments.py — извлекает комментарии из .asm в JSON.

Ищет строки вида `LF54C:  LDA $80  ; комментарий`
и сохраняет в JSON: { "0xF54C": ["комментарий"], ... }
Также сохраняет метки в labels.json.

Использование:
    python3 extract_comments.py [bank0.asm] [bank1.asm]

Правовая заметка: JSON содержит только адреса и тексты комментариев,
без опкодов ROM. Безопасно для git.
"""
import json
import re
import sys
from pathlib import Path

LABEL_RE = re.compile(r'^L([0-9A-Fa-f]{4}):\s+(.*)$')
COMMENT_RE = re.compile(r';\s*(.+)$')


def parse_asm(path: Path) -> dict:
    """Извлекает { addr_hex: [comments] } и { label: name }."""
    comments = {}
    labels = {}
    if not path.is_file():
        print(f"WARN: {path} не найден", file=sys.stderr)
        return {"comments": comments, "labels": labels}

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LABEL_RE.match(line)
        if not m:
            continue
        addr_str, rest = m.groups()
        addr = f"0x{addr_str.upper()}"
        cm = COMMENT_RE.search(rest)
        if cm:
            text = cm.group(1).strip()
            comments.setdefault(addr, []).append(text)
        # метка: Lxxxx → имя (если пользователь переименовал в .asm)
        # Distella обычно пишет "LF54C:" — если уже переименовано, берём как есть
        labels[addr_str.upper()] = addr_str.upper()  # base

    return {"comments": comments, "labels": labels}


def main() -> int:
    base = Path(__file__).resolve().parent.parent  # rebuild/
    out = Path(__file__).resolve().parent          # annotate/

    bank0 = base / "bank0.asm"
    bank1 = base / "bank1.asm"

    print("=== extract_comments.py ===")
    print(f"bank0: {bank0} (exists={bank0.is_file()})")
    print(f"bank1: {bank1.is_file() and str(bank1) or '(нет)'}")

    data0 = parse_asm(bank0)
    data1 = parse_asm(bank1)

    (out / "comments_bank0.json").write_text(
        json.dumps(data0["comments"], ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (out / "comments_bank1.json").write_text(
        json.dumps(data1["comments"], ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    merged_labels = {**data0["labels"], **data1["labels"]}
    (out / "labels.json").write_text(
        json.dumps(merged_labels, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    print(f"OK: comments_bank0.json ({len(data0['comments'])} адресов)")
    print(f"OK: comments_bank1.json ({len(data1['comments'])} адресов)")
    print(f"OK: labels.json ({len(merged_labels)} меток)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
