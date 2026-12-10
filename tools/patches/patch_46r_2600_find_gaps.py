#!/usr/bin/env python3
"""patch_46r_2600_find_gaps.py — фиксирует найденные пробелы (8 JSR)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 32 сессии 🔄 | **90%**. Найдено 8 JSR-целей без комментария (RNG, коллизии, счёт, звук). | Сессия 33: закрыть пробелы. | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 90%, 8 gaps)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    if "Сессия 33" not in c:
        c = c.replace("## В работе\n", "## В работе\n- [ ] **MP-2600 (Gap Closure)**: Сессия 33 — блок-комментарии к 8 JSR-целям в Bank 0 (LDBAC, LDBB8, LDC1B, LDC57, LDC6C, LDC7A, LDCB3, LDCBE).\n")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (Сессия 33 добавлена)")

print("OK: patch_46r применён успешно")
