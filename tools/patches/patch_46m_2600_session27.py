#!/usr/bin/env python3
"""patch_46m_2600_session27.py — фиксирует сессию 27 (полный банк 1)."""
from pathlib import Path

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | 27 сессий 🔄 | **Аннотирование**. Bank 1 полностью разобран (54 блока). Осталось ~20-25 ч. | Переход к Bank 0 (Сессия 28). | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> 27 сессий)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    c = c.replace("- [ ] **MP-2600 (Annotation)**: Аннотирование субрутин (26 сессий). Оценка: 35-40 часов. В работе.", "- [ ] **MP-2600 (Annotation)**: Bank 1 готов (27 сессий). Осталось: Bank 0 + таблицы. Оценка: 20-25 часов.")
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md (MP-2600 -> Annotation 27)")

print("OK: patch_46m применён успешно")
