#!/usr/bin/env python3
"""compare_2600.py — побайтовое сравнение двух ROM Atari 2600 (pure stdlib).

Группирует близкие различия, разбивает по 4K-банкам и 512B-блокам,
печатает hex-дампы обеих версий по каждому диапазону различий.
Правовая заметка: ROM © Atari / Irem. Не распространять.
"""
import argparse
import hashlib
import sys
from pathlib import Path


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def diff_ranges(a: bytes, b: bytes):
    """Список (start, end) — [start, end) — где байты различаются."""
    out, n = [], min(len(a), len(b))
    i = 0
    while i < n:
        if a[i] != b[i]:
            s = i
            while i < n and a[i] != b[i]:
                i += 1
            out.append((s, i))
        else:
            i += 1
    return out


def merge_ranges(ranges, gap: int):
    """Склеить диапазоны, между которыми <= gap байт."""
    if not ranges:
        return []
    out = [list(ranges[0])]
    for s, e in ranges[1:]:
        if s - out[-1][1] <= gap:
            out[-1][1] = e
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def hexline(data: bytes, off: int, width: int = 16) -> str:
    chunk = data[off:off + width]
    hexs = " ".join(f"{x:02x}" for x in chunk)
    return f"{off:08x}  {hexs}"


def dump_range(a: bytes, b: bytes, start: int, end: int, max_lines: int = 8) -> list:
    """Бок-о-бок дамп [start, end), с капом по строкам."""
    lines = []
    for off in range(start, end, 16):
        lines.append("  E  " + hexline(a, off))
        lines.append("  U  " + hexline(b, off))
        if len(lines) >= max_lines * 2:
            lines.append(f"  … ({end - off} байт ещё)")
            break
    return lines


def per_block_counts(a: bytes, b: bytes, block: int = 512) -> dict:
    out = {}
    n = min(len(a), len(b))
    for base in range(0, n, block):
        end = min(base + block, n)
        cnt = sum(1 for i in range(base, end) if a[i] != b[i])
        if cnt:
            out[base] = (cnt, end - base)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Побайтовое сравнение двух ROM Atari 2600.")
    ap.add_argument("a", type=Path)
    ap.add_argument("b", type=Path)
    ap.add_argument("--gap", type=int, default=8, help="склеивать диапазоны через N байт")
    ap.add_argument("--out", type=Path, help="сохранить отчёт в markdown")
    args = ap.parse_args()

    if not args.a.is_file() or not args.b.is_file():
        print("ERROR: один из файлов не найден", file=sys.stderr)
        return 1

    A, B = args.a.read_bytes(), args.b.read_bytes()
    ha, hb = sha256(args.a), sha256(args.b)

    L = []
    L.append(f"# Compare: `{args.a.name}` vs `{args.b.name}`")
    L.append("")
    L.append("## 1. Хэши и размеры")
    L.append("")
    L.append(f"- A: `{args.a.name}` — {len(A)} байт, sha256 `{ha}`")
    L.append(f"- B: `{args.b.name}` — {len(B)} байт, sha256 `{hb}`")
    L.append(f"- Идентичны: **{'да' if ha == hb else 'нет'}**")
    if len(A) != len(B):
        L.append(f"- ⚠️ Разная длина! Сравниваем только общий префикс {min(len(A), len(B))} байт.")
    L.append("")

    raw = diff_ranges(A, B)
    if not raw:
        L.append("Различий нет.")
    else:
        total = sum(e - s for s, e in raw)
        merged = merge_ranges(raw, args.gap)
        L.append("## 2. Сводка различий")
        L.append("")
        L.append(f"- Всего различающихся байт: **{total}** ({100 * total / min(len(A), len(B)):.1f}%)")
        L.append(f"- Сырых диапазонов: {len(raw)}")
        L.append(f"- Сгруппировано (gap={args.gap}): **{len(merged)}** блоков")
        L.append("")

        L.append("## 3. Разбивка по 4K-банкам (F8: банк 0 = $F000, банк 1 = $F000 после switch)")
        L.append("")
        for base in range(0, min(len(A), len(B)), 0x1000):
            end = min(base + 0x1000, min(len(A), len(B)))
            cnt = sum(1 for i in range(base, end) if A[i] != B[i])
            L.append(f"- bank@{base:#06x} ({base // 0x1000}): {cnt} байт различий из {end - base}")
        L.append("")

        L.append("## 4. Разбивка по 512B-блокам (только непустые)")
        L.append("")
        for base, (cnt, size) in per_block_counts(A, B).items():
            L.append(f"- 0x{base:04X}–0x{base + size - 1:04X}: {cnt}/{size} ({100*cnt/size:.0f}%)")
        L.append("")

        L.append("## 5. Сгруппированные блоки различий")
        L.append("")
        for s, e in merged:
            L.append(f"### 0x{s:04X}–0x{e-1:04X} ({e - s} байт)")
            L.append("")
            L.append("```")
            L.extend(dump_range(A, B, s, e))
            L.append("```")
            L.append("")

    L.append("## 6. Правовая заметка")
    L.append("")
    L.append("ROM © Atari / Irem. Отчёт содержит структуру и фрагменты hex-дампа для отладки;")
    L.append("в репозиторий не коммитить. Хэши безопасны для публикации.")

    report = "\n".join(L)
    print(report)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
        print(f"\n[OK] {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
