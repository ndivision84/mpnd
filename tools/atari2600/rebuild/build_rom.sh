#!/usr/bin/env bash
# build_rom.sh — Сборка ROM из дизассемблированных исходников.
# Требует: dasm, python3, radiff2 (опционально).
set -euo pipefail

echo "=== [1/4] Компиляция Bank 0 ==="
dasm bank0.asm -f3 -obank0_raw.bin

echo "=== [2/4] Компиляция Bank 1 ==="
dasm bank1.asm -f3 -obank1_raw.bin

echo "=== [3/4] Паддинг банков до 4096 байт и склейка ==="
python3 - <<'PY'
def pad_to_4096(filename):
    with open(filename, "rb") as f:
        data = f.read()
    if len(data) < 4096:
        # Дополняем нулями (или FF, если так надо)
        data += b'\x00' * (4096 - len(data))
    elif len(data) > 4096:
        print(f"WARN: {filename} больше 4096 байт ({len(data)}), обрезаем")
        data = data[:4096]
    with open(filename, "wb") as f:
        f.write(data)
    return data

b0 = pad_to_4096("bank0_raw.bin")
b1 = pad_to_4096("bank1_raw.bin")

with open("mp_u_rebuilt.a26", "wb") as f:
    f.write(b0 + b1)
print("OK: mp_u_rebuilt.a26 собран (8192 байт)")
PY

echo "=== [4/4] Сравнение с оригиналом ==="
ORIG="$HOME/Downloads/mpng/2600/mp_u.a26"
cmp -s mp_u_rebuilt.a26 "$ORIG" && echo "✅ БАЙТ В БАЙТ СОВПАДАЕТ!" || {
    echo "❌ Есть расхождения. Запускаем radiff2 для деталей:"
    radiff2 "$ORIG" mp_u_rebuilt.a26 | head -50
}

ls -l mp_u_rebuilt.a26
