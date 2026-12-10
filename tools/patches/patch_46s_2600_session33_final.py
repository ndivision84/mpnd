#!/usr/bin/env python3
"""patch_46s_2600_session33_final.py — 100% финал MP-2600."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 33 сессии OK | 100% ЗАВЕРШЕН. 342 комментария (95%+). RESET = $F000 (Bank 1) / $D003 (Bank 0). | Передан в MP-BOOK. | - |"
        if "MP-BOOK-2600" in line and "|" in line:
            lines[i] = "| **MP-BOOK-2600** | Сессия 1 IN PROGRESS | Получены финальные материалы (33 сессии). Начато написание глав. | - |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md обновлён")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace(
        "- [ ] **MP-2600 (Gap Closure)**: Сессия 33 — блок-комментарии к 8 JSR-целям в Bank 0 (LDBAC, LDBB8, LDC1B, LDC57, LDC6C, LDC7A, LDCB3, LDCBE).\n",
        ""
    )
    c = c.replace(
        "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). 32 сессии, 334 комментария (90%). Исходники переданы в MP-BOOK-2600.",
        "- [x] **MP-2600** — **ПОЛНОСТЬЮ ЗАВЕРШЕН** (2026-12-10). 33 сессии, 342 комментария (95%+). Все JSR-цели покрыты. Передан в MP-BOOK-2600."
    )
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_46s применён успешно")
