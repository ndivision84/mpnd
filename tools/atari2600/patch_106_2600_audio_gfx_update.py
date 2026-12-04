#!/usr/bin/env python3
"""patch_106_2600_audio_gfx_update.py — обновить gfx_manifest.md (Сессия 8).

Добавляет:
- Уточнение: $FB58 — графика НЛО (UFO), а не луны.
- Уточнение: $DBCC — BCD-арифметика, не звук.
- Блок данных $FB28-$FB70 (единый кусок данных).
Идемпотентен: если маркер v2 → SKIP.
"""
from pathlib import Path
import sys

TARGET = Path("docs/atari2600/gfx_manifest.md")
MARKER = "## 11. Уточнения Сессии 8"

def main() -> int:
    if not TARGET.is_file():
        print(f"ERROR: {TARGET} не найден")
        return 1
    text = TARGET.read_text(encoding="utf-8")
    if MARKER in text:
        print("SKIP: gfx_manifest.md already updated")
        return 0

    print("=== ПРИМЕНЕНИЕ ===")
    addition = f"""
{MARKER}

### Графика НЛО ($FB58)
Визуальная сверка в Gopher2600 показала, что байты `3C 42 5A 52 5A 42 3C` —
это **летающая тарелка (UFO)**, которая атакует игрока. В игре нет "луны"
в небе, небо просто чёрное. Таблица `$FB58` содержит спрайты врагов.

### Единый блок данных ($FB28–$FB70)
Таблицы `$FB28` (типы), `$FB3D` (скорости) и `$FB41` (смещения) плавно
переходят в графику `$FB58`. Это **единый блок данных** размером ~72 байта,
который заканчивается перед следующим блоком кода.

### Аудио-арифметика ($DBCC)
Подпрограмма `$DBCC` использует `SED` (Decimal Mode) и `ADC`. Это **BCD-арифметика**
для подсчёта очков (счёт `400` и таймер `015` на экране отображаются в
десятичном виде). Звук формируется в других подпрограммах (VBLANK / главный цикл).
"""
    TARGET.write_text(text + addition, encoding="utf-8")
    print(f"written: {TARGET} (+{len(addition)} байт)")

    print("=== ВЕРИФИКАЦИЯ ===")
    checks = [
        ("маркер v2", MARKER in TARGET.read_text(encoding="utf-8")),
        ("UFO", "летающая тарелка (UFO)" in TARGET.read_text(encoding="utf-8")),
        ("BCD", "BCD-арифметика" in TARGET.read_text(encoding="utf-8")),
    ]
    ok = all(p for _, p in checks)
    for name, passed in checks:
        print(f"  {'OK' if passed else 'FAIL'}: {name}")
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())
