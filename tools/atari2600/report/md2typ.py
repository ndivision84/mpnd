#!/usr/bin/env python3
"""md2typ.py — конвертер Markdown → Typst для отчёта MP-2600."""
import re
import sys
from pathlib import Path

TYPST_SPECIALS = list('\\#$%&_^~@[]')


def strip_html_comments(text: str) -> str:
    """Удаляет HTML-комментарии <!-- ... --> до конвертации."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def escape_typst(text: str) -> str:
    """Экранирует Typst-спецсимволы вне inline-кода."""
    parts = re.split(r'(`[^`]+`)', text)
    out = []
    for p in parts:
        if p.startswith('`') and p.endswith('`') and len(p) >= 2:
            out.append(p)  # inline code — не трогаем
        else:
            for ch in TYPST_SPECIALS:
                p = p.replace(ch, '\\' + ch)
            out.append(p)
    return ''.join(out)


def convert_table(lines: list) -> str:
    """Markdown pipe-table → #table(...)."""
    rows = []
    for line in lines:
        line = line.strip()
        if not line.startswith('|'):
            continue
        if re.match(r'^\|[\s\-\|:]+\|?$', line):
            continue  # separator
        cells = [c.strip() for c in line.strip('|').split('|')]
        rows.append(cells)
    if not rows:
        return ''
    ncols = max(len(r) for r in rows)
    out = ['#table(', f'  columns: {ncols},', '  table.header(']
    for c in rows[0]:
        out.append(f'    [{escape_typst(c)}],')
    out.append('  ),')
    for row in rows[1:]:
        for c in row:
            out.append(f'  [{escape_typst(c)}],')
    out.append(')')
    return '\n'.join(out)


def convert(text: str) -> str:
    text = strip_html_comments(text)
    lines = text.split('\n')
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]

        # Code block ``` ... ```
        if line.strip().startswith('```'):
            out.append('```')
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                out.append(lines[i])
                i += 1
            out.append('```')
            i += 1
            continue

        # Заголовки # → =, ## → ==, ...
        m = re.match(r'^(#{1,6})\s+(.+)$', line)
        if m:
            level = len(m.group(1))
            out.append('=' * level + ' ' + escape_typst(m.group(2)))
            i += 1
            continue

        # Таблица
        if (line.strip().startswith('|') and i + 1 < len(lines)
                and re.match(r'^\|[\s\-\|:]+\|?$', lines[i + 1].strip())):
            table_lines = [line]
            i += 1
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i])
                i += 1
            out.append(convert_table(table_lines))
            continue

        # Цитата > ...
        if line.strip().startswith('>'):
            q = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                q.append(re.sub(r'^\s*>\s?', '', lines[i]))
                i += 1
            out.append('#quote(block: true)[' + escape_typst('\n'.join(q)) + ']')
            continue

        # Пустая строка — как есть
        out.append(escape_typst(line))
        i += 1

    return '\n'.join(out)


def main(src: Path, dst: Path) -> int:
    if not src.exists():
        print(f'FAIL: {src} не найден', file=sys.stderr)
        return 1
    typ = convert(src.read_text(encoding='utf-8'))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(typ, encoding='utf-8')
    print(f'OK {src.name} → {dst.name} ({len(typ)} Б)')
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('Usage: md2typ.py <src.md> <dst.typ>', file=sys.stderr)
        sys.exit(1)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
