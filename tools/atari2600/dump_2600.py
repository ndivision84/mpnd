#!/usr/bin/env python3
"""dump_2600.py — дамп и первичная разведка ROM Atari 2600 (pure stdlib).

Определяет размер ROM, стартовый вектор RESET (из последнего 4K-банка),
признаки bank switching (обращения к $1FF4–$1FFB), подозрение на заголовок,
строит карту секций 4K и печатает hex-дамп. ROM-байты не распространяет.

Использование:
    python3 dump_2600.py path/to/rom.a26 --out docs/atari2600/rom_report.md

Правовая заметка: ROM © Atari / Irem. Отчёт содержит метаданные и структуру,
hex-дамп — фрагмент для отладки, не для распространения.
"""
import argparse
import hashlib
import sys
from pathlib import Path


KNOWN_SIZES = {
    2048:  "2K (без bank switching)",
    4096:  "4K (без bank switching)",
    8192:  "8K (F8: 2 банка по 4K)",
    12288: "12K (FA: 3 банка по 4K)",
    16384: "16K (F6: 4 банка по 4K)",
    32768: "32K (F4: 8 банков по 4K)",
    65536: "64K",
}

VECTOR_OFFSETS = {"NMI": 0x0FFA, "RESET": 0x0FFC, "IRQ": 0x0FFE}


# === PATCH_100: FFFx mirrors for bank switching ===
def build_bank_patterns():
    """LDA (AD) / STA (8D) с абсолютной адресацией к $1FF4–$1FFB."""
    patterns = {}
    # PATCH_100: $1FF4-$1FFB (cart) + $FFF4-$FFFB (mirror, hot-start stubs)
    for high in (0x1F, 0xFF):
        for low in range(0xF4, 0xFC):
            addr = (high << 8) | low
            le = bytes([low, high])
            for opname, opcode in (("LDA", 0xAD), ("STA", 0x8D)):
                patterns[f"{opname} ${addr:04X}"] = bytes([opcode]) + le
    return patterns


def analyze_size(data: bytes) -> dict:
    size = len(data)
    info = {
        "size": size,
        "size_known": KNOWN_SIZES.get(size, "неизвестный/нестандартный"),
        "is_power_of_two": (size & (size - 1)) == 0,
        "sha256": hashlib.sha256(data).hexdigest(),
        "md5": hashlib.md5(data).hexdigest(),
        "suspected_header": None,
    }
    if size not in KNOWN_SIZES:
        if size > 128 and (size - 128) in KNOWN_SIZES:
            info["suspected_header"] = "128 байт (copier header?) — ROM = size - 128"
        elif size > 16 and (size - 16) in KNOWN_SIZES:
            info["suspected_header"] = "16 байт (заголовок?) — ROM = size - 16"
    return info


def analyze_vectors(data: bytes) -> dict:
    """Векторы из последнего 4K-банка (активен при power-on)."""
    if len(data) < 0x1000:
        return {"error": "ROM < 4K, векторы не найдены"}
    last = data[-0x1000:]
    out = {}
    for name, off in VECTOR_OFFSETS.items():
        lo = last[off]
        hi = last[off + 1]
        out[name] = lo | (hi << 8)
    return out


def find_bank_refs(data: bytes) -> dict:
    """{addr: [(offset, opname), ...]} для LDA/STA к $1FF4–$1FFB."""
    hits = {}
    for label, pat in build_bank_patterns().items():
        start = 0
        while True:
            idx = data.find(pat, start)
            if idx < 0:
                break
            addr = int(label.split("$")[1], 16)
            opname = label.split()[0]
            hits.setdefault(addr, []).append((idx, opname))
            start = idx + 1
    return hits


def hexdump(data: bytes, limit: int) -> str:
    out = []
    n = min(len(data), limit)
    for i in range(0, n, 16):
        chunk = data[i:i + 16]
        hexs = " ".join(f"{b:02x}" for b in chunk)
        asci = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        out.append(f"{i:08x}  {hexs:<48}  {asci}")
    if len(data) > limit:
        out.append(f"... ({len(data) - limit} байт опущено)")
    return "\n".join(out)


def build_report(rom_path: Path, data: bytes, max_bytes: int) -> str:
    size_info = analyze_size(data)
    vectors = analyze_vectors(data)
    bank_refs = find_bank_refs(data)

    L = []
    L.append(f"# ROM report: {rom_path.name}")
    L.append("")
    L.append("## 1. Общие сведения")
    L.append("")
    L.append(f"- **Файл:** `{rom_path.name}`")
    L.append(f"- **Размер:** {size_info['size']} байт ({size_info['size'] // 1024}K)")
    L.append(f"- **Класс размера:** {size_info['size_known']}")
    L.append(f"- **Степень двойки:** {'да' if size_info['is_power_of_two'] else 'нет'}")
    if size_info["suspected_header"]:
        L.append(f"- **Подозрение на заголовок:** {size_info['suspected_header']}")
    L.append(f"- **SHA-256:** `{size_info['sha256']}`")
    L.append(f"- **MD5:** `{size_info['md5']}`")
    L.append("")
    L.append("## 2. Векторы 6502 (из последнего 4K-банка)")
    L.append("")
    if "error" in vectors:
        L.append(f"- {vectors['error']}")
    else:
        for name in ("NMI", "RESET", "IRQ"):
            addr = vectors[name]
            L.append(f"- **{name}:** `${addr:04X}`")
        reset = vectors["RESET"]
        if 0xF000 <= reset <= 0xFFFF:
            L.append(f"- RESET `${reset:04X}` в $F000–$FFFF — норма.")
        else:
            L.append(f"- RESET `${reset:04X}` вне $F000–$FFFF — подозрительно, проверить вручную.")
    L.append("")
    L.append("## 3. Обращения к $1FFx (bank switching, эвристика)")
    L.append("")
    if not bank_refs:
        L.append("- Совпадений LDA/STA к $1FF4–$1FFB не найдено.")
        L.append("  Возможно: ROM 4K (без банков), либо косвенная адресация (`LDA ($xx),Y`),")
        L.append("  либо переключение через `STA $FFF8`/`STA $FFF9` (схема 3F/3E — редко).")
        L.append("  Точный ответ даст Distella/Stella.")
    else:
        for addr in sorted(bank_refs):
            hits = bank_refs[addr]
            sample = ", ".join(f"`0x{off:04X}` ({op})" for off, op in hits[:6])
            more = f" … (+{len(hits) - 6})" if len(hits) > 6 else ""
            L.append(f"- **${addr:04X}:** {len(hits)} — {sample}{more}")
    L.append("")
    L.append("## 4. Карта секций 4K (эвристика)")
    L.append("")
    L.append("- `$F000–$F0FF` — инициализация / zero-page setup (типично)")
    L.append("- `$F100–$FEFF` — код + данные (эвристика; точная карта — Distella)")
    L.append("- `$FF00–$FFF9` — таблицы / графика / звук (часто ближе к концу банка)")
    L.append("- `$FFFA–$FFFF` — векторы 6502 (NMI/RESET/IRQ)")
    L.append("")
    L.append(f"## 5. Hex-дамп (первые {max_bytes} байт)")
    L.append("")
    L.append("```")
    L.append(hexdump(data, max_bytes))
    L.append("```")
    L.append("")
    L.append("## 6. Правовая заметка")
    L.append("")
    L.append("ROM © Atari / Irem. Отчёт содержит метаданные и структуру; ROM-байты")
    L.append("в репозиторий не коммитятся. Hex-дамп — фрагмент для отладки.")
    L.append("")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description="Дамп и разведка ROM Atari 2600 (pure stdlib).")
    ap.add_argument("rom", type=Path, help="путь к ROM (.a26/.bin)")
    ap.add_argument("--out", type=Path, help="записать отчёт в markdown")
    ap.add_argument("--max-bytes", type=int, default=64, help="байт в hex-дампе (default 64)")
    args = ap.parse_args()

    if not args.rom.is_file():
        print(f"ERROR: файл не найден: {args.rom}", file=sys.stderr)
        return 1

    data = args.rom.read_bytes()
    report = build_report(args.rom, data, args.max_bytes)
    print(report)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
        print(f"\n[OK] отчёт записан: {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
