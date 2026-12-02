#!/usr/bin/env bash
# prep_banks.sh — подготовить 4K-банки ROM для r2/Distella.
# Идемпотентен: если банки есть и новее ROM — SKIP.

set -euo pipefail

ROM="${1:-$HOME/Downloads/mpng/2600/mp_u.a26}"
OUT="${2:-$HOME/Downloads/mpng/work/2600}"

if [ ! -f "$ROM" ]; then
    echo "FAIL: ROM не найден: $ROM"
    exit 1
fi

ROM_SIZE=$(stat -f%z "$ROM" 2>/dev/null || stat -c%s "$ROM")
if [ "$ROM_SIZE" -ne 8192 ]; then
    echo "WARN: ожидался 8192 (8K F8), получен $ROM_SIZE"
fi

mkdir -p "$OUT"
B0="$OUT/bank0.bin"
B1="$OUT/bank1.bin"

if [ -f "$B0" ] && [ -f "$B1" ] && [ "$B0" -nt "$ROM" ] && [ "$B1" -nt "$ROM" ]; then
    echo "SKIP: банки уже есть и новее ROM"
    exit 0
fi

dd if="$ROM" of="$B0" bs=4096 count=1 2>/dev/null
dd if="$ROM" of="$B1" bs=4096 skip=1 count=1 2>/dev/null

echo "OK: банки в $OUT"
ls -l "$B0" "$B1"
