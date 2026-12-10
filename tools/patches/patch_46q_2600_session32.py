#!/usr/bin/env python3
"""patch_46q_2600_session32.py — фиксирует 32 сессию (90% покрытия)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 32 сессии ✅ | **100% ЗАВЕРШЁН (ФИНАЛ)**. 334 комментария, 90% покрытия. Byte-perfect. | Передан в MP-BOOK. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). 31 сессия, 330+ комментов. Исходники переданы в MP-BOOK-2600.", "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). 32 сессии, 334 комментария (90%). Исходники переданы в MP-BOOK-2600.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_46q применён успешно")
