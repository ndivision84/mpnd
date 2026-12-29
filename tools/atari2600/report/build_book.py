#!/usr/bin/env python3
"""build_book.py — сборка book2600.typ + typst compile → book2600.pdf."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / 'docs/atari2600/report'
BOOK = ROOT / 'book'
MD2TYP = Path(__file__).resolve().parent / 'md2typ.py'

FILES = [
    '01_intro.md',
    '02_context.md',
    '03_methodology.md',
    '04_architecture.md',
    '05_code_map.md',
    '06_graphics.md',
    '07_audio.md',
    '08_game_mechanics.md',
    '09_levels.md',
    '10_hidden_code.md',
    '11_verification.md',
    '12_future_work.md',
    'appendix_A_patches.md',
    'appendix_B_addresses.md',
    'glossary/glossary.md',
]

TITLE = 'Технический отчёт: Moon Patrol Atari 2600'

HEADER = f'''#set document(title: "{TITLE}", author: "ndivision84")
#set text(lang: "ru", font: "Libertinus Serif", size: 11pt)
#set page(paper: "a4", margin: 2cm, numbering: "1")
#set heading(numbering: "1.1")

#align(center)[
  #text(size: 20pt, weight: "bold")[{TITLE}]
  #v(1em)
  #text(size: 11pt)[Технический отчёт по реверс-инжинирингу ROM]
  #v(0.5em)
  #text(size: 10pt)[Moon Patrol (Atari 2600, USA, 8K, F8)]
]

#v(2em)
#outline(title: "Содержание", depth: 2)
#pagebreak()
'''


def main() -> int:
    BOOK.mkdir(exist_ok=True)

    typ_files = []
    for f in FILES:
        src = REPORT / f
        if not src.exists():
            print(f'WARN: {src} не найден — пропуск')
            continue
        dst = BOOK / (Path(f).stem + '.typ')
        r = subprocess.run([sys.executable, str(MD2TYP), str(src), str(dst)])
        if r.returncode != 0:
            print(f'FAIL: md2typ {f}', file=sys.stderr)
            return 1
        typ_files.append(dst)

    if not typ_files:
        print('FAIL: нет входных MD', file=sys.stderr)
        return 1

    book_typ = BOOK / 'book2600.typ'
    parts = [HEADER]
    for tf in typ_files:
        parts.append(f'#include "{tf.name}"')
    book_typ.write_text('\n'.join(parts), encoding='utf-8')
    print(f'OK {book_typ.name} ({book_typ.stat().st_size} Б)')

    pdf = BOOK / 'book2600.pdf'
    result = subprocess.run(
        ['typst', 'compile', str(book_typ), str(pdf)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print('FAIL typst:')
        print(result.stderr)
        return 1
    print(f'OK {pdf.name} ({pdf.stat().st_size} Б)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
