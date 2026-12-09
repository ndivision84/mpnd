#!/usr/bin/env python3
"""patch_46l_2600_session26.py — фиксирует сессию 26 (субрутины)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 26 сессий 🔄 | **Аннотирование**. Добавлены блок-комментарии к 13 субрутинам. Оценка: 35-40 ч. | Продолжение (Сессия 27). | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 26 сессий)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [ ] **MP-2600 (Verification)**: Финальная проверка (25 сессий). Найдена карта уровня (26 сегментов). В работе.", "- [ ] **MP-2600 (Annotation)**: Аннотирование субрутин (26 сессий). Оценка: 35-40 часов. В работе.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (MP-2600 -> Annotation 26)")

print("OK: patch_46l применён успешно")
