#!/usr/bin/env bash
# disasm_f54c_fb51.sh — дизассемблирует главный игровой блок Moon Patrol (2600)
# в диапазоне $F54C-$FB51 (Bank 1, 1542 байта) через Distella v3.02.
#
# Идемпотентен: если out/disasm_F54C_FB51.asm уже есть и новее ROM — SKIP.
# Defensive: если ROM нет или distella не найден — FAIL, exit 1.
# Pure bash + coreutils (dd, cmp, stat) — без внешних зависимостей.
#
# Использование:
#   ./disasm_f54c_fb51.sh [путь_к_ROM]
# По умолчанию ROM: ~/Downloads/mpng/2600/mp_u.a26

set -euo pipefail

ROM="${1:-$HOME/Downloads/mpng/2600/mp_u.a26}"
OUT_DIR="docs/atari2600/disasm_out"
BANK1="$OUT_DIR/mp_u_bank1.bin"
CFG="$OUT_DIR/mp_u_f54c_fb51.cfg"
ASM="$OUT_DIR/disasm_F54C_FB51.asm"

echo "=== ДИАГНОСТИКА ==="
echo "ROM: $ROM"
if [ ! -f "$ROM" ]; then
    echo "FAIL: ROM не найден: $ROM"
    exit 1
fi
ROM_SIZE=$(stat -f%z "$ROM" 2>/dev/null || stat -c%s "$ROM")
echo "OK: ROM найден, размер: $ROM_SIZE байт"
if [ "$ROM_SIZE" -ne 8192 ]; then
    echo "WARN: ожидался 8192 (8K F8), получен $ROM_SIZE — продолжаем"
fi

# Найти distella: PATH → ~/Downloads/git/distella/distella
if command -v distella >/dev/null 2>&1; then
    DISTELLA="$(command -v distella)"
elif [ -x "$HOME/Downloads/git/distella/distella" ]; then
    DISTELLA="$HOME/Downloads/git/distella/distella"
else
    echo "FAIL: distella не найден ни в PATH, ни в ~/Downloads/git/distella/distella"
    exit 1
fi
echo "OK: distella: $DISTELLA"

mkdir -p "$OUT_DIR"

# Идемпотентность: если ASM новее ROM — SKIP
if [ -f "$ASM" ] && [ "$ASM" -nt "$ROM" ]; then
    echo "SKIP: $ASM уже есть и новее ROM"
    echo "       Удалите его вручную, если нужно пересобрать."
    exit 0
fi

echo "=== ПРИМЕНЕНИЕ ==="

# Шаг 1. Вырезать Bank 1 (файловое смещение 0x1000, размер 4096)
echo "Шаг 1/4: извлекаю Bank 1 (0x1000..0x1FFF) → $BANK1"
dd if="$ROM" of="$BANK1" bs=4096 skip=1 count=1 2>/dev/null
echo "  OK: Bank 1, $(stat -f%z "$BANK1" 2>/dev/null || stat -c%s "$BANK1") байт"

# Шаг 2. Конфиг Distella: CODE-диапазон с $ (как в примерах README)
echo "Шаг 2/4: создаю конфиг $CFG"
cat > "$CFG" << 'CFGEOF'
CODE $F54C $FB51
CFGEOF
echo "  OK: CODE \$F54C \$FB51"

# Шаг 3. Запуск Distella
# -p: processor 6502 (DASM-совместимо)
# -f: force correct address length (4 hex-цифры для 4K ROM $F000-$FFFF)
# -c: конфиг (без пробела, как в примере -cpacman.cfg)
echo "Шаг 3/4: запускаю distella"
if ! "$DISTELLA" -pf -c"$CFG" "$BANK1" > "$ASM"; then
    echo "  FAIL: distella с конфигом \$F54C \$FB51"
    echo "  Пробую без \$ в конфиге..."
    cat > "$CFG" << 'CFGEOF'
CODE F54C FB51
CFGEOF
    "$DISTELLA" -pf -c"$CFG" "$BANK1" > "$ASM" || {
        echo "  FAIL: distella с конфигом без \$"
        exit 1
    }
fi
echo "  OK: $ASM ($(wc -l < "$ASM" | tr -d ' ') строк)"

# Шаг 4. Верификация
echo "Шаг 4/4: верификация"
if grep -qE 'F54C' "$ASM"; then
    echo "  OK: \$F54C присутствует в выводе"
else
    echo "  FAIL: \$F54C не найден — конфиг не применился"
    exit 1
fi
if grep -qE 'FB51' "$ASM"; then
    echo "  OK: \$FB51 присутствует в выводе"
else
    echo "  WARN: \$FB51 не найден — возможно, диапазон короче"
fi

echo "=== ВЕРИФИКАЦИЯ ==="
echo "Файл:  $ASM"
echo "Строк: $(wc -l < "$ASM" | tr -d ' ')"
echo "Байт:  $(stat -f%z "$ASM" 2>/dev/null || stat -c%s "$ASM")"
echo "Первые 30 строк:"
echo "---"
head -30 "$ASM"
echo "---"
echo "OK: disasm_f54c_fb51.sh применён успешно"
