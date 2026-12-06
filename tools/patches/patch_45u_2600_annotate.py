#!/usr/bin/env python3
"""patch_45u_2600_annotate.py — обновляет статусы MP-2600 (Аннотирование)."""
from pathlib import Path
import sys

STATUS = Path("docs/CHATS_STATUS.md")
ROADMAP = Path("docs/PROJECT_ROADMAP.md")

print("=== ПРИМЕНЕНИЕ ===")

if STATUS.exists():
    c = STATUS.read_text(encoding="utf-8")
    lines = c.split("\n")
    for i, line in enumerate(lines):
        if "MP-2600" in line and "|" in line:
            lines[i] = "| **MP-2600** | сессия 10 ✅ | 100% статика + BYTE-PERFECT REBUILD. | Фаза аннотирования (Сессия 1 ✅, 259 комментариев). | — |"
    STATUS.write_text("\n".join(lines), encoding="utf-8")
    print("OK: CHATS_STATUS.md (MP-2600 -> Аннотирование)")

if ROADMAP.exists():
    c = ROADMAP.read_text(encoding="utf-8")
    # Добавляем новый пункт в "В работе"
    if "Аннотирование" not in c:
        c = c.replace("## В работе\n", "## В работе\n- [ ] **MP-2600 (Annotation)**: Перевод исходников на русский, семантические метки. Первый автопроход 259 комментариев ✅.\n")
    # В завершенных оставляем как есть, т.к. байт-перфект никуда не делся
    ROADMAP.write_text(c, encoding="utf-8")
    print("OK: PROJECT_ROADMAP.md обновлён")

print("OK: patch_45u применён успешно")
