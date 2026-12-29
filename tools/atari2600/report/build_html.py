#!/usr/bin/env python3
"""build_html.py — сборка book2600.html из MD (Python markdown)."""
import re
import sys
from pathlib import Path

try:
    import markdown
except ImportError:
    print('FAIL: pip3 install markdown', file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / 'docs/atari2600/report'
BOOK = ROOT / 'book'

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

CSS = """
body { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
       max-width: 920px; margin: 2em auto; padding: 0 1em; line-height: 1.65; color: #222; }
h1, h2, h3 { font-family: Georgia, "Times New Roman", serif; line-height: 1.25; }
h1 { border-bottom: 2px solid #333; padding-bottom: 0.2em; }
h2 { border-bottom: 1px solid #ccc; padding-bottom: 0.15em; margin-top: 2em; }
table { border-collapse: collapse; margin: 1em 0; display: block; overflow-x: auto; max-width: 100%; }
th, td { border: 1px solid #ccc; padding: 6px 10px; text-align: left; vertical-align: top; }
th { background: #f0f0f0; }
code { background: #f5f5f5; padding: 1px 4px; border-radius: 3px;
       font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.92em; }
pre { background: #f5f5f5; padding: 1em; overflow-x: auto;
      border-radius: 4px; border: 1px solid #e0e0e0; }
pre code { background: transparent; padding: 0; }
blockquote { border-left: 3px solid #ccc; margin: 1em 0;
             padding-left: 1em; color: #555; }
nav.toc { background: #fafafa; padding: 1em 2em; border: 1px solid #ddd;
          border-radius: 4px; margin: 2em 0; }
nav.toc > div > ul { margin: 0.3em 0; }
nav.toc ul { margin: 0.15em 0; padding-left: 1.3em; }
nav.toc a { color: #0366d6; text-decoration: none; }
a { color: #0366d6; }
hr { border: none; border-top: 1px solid #ccc; margin: 2em 0; }
"""


def strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def main() -> int:
    BOOK.mkdir(exist_ok=True)
    texts = []
    for f in FILES:
        src = REPORT / f
        if not src.exists():
            print(f'WARN: {src} не найден — пропуск')
            continue
        texts.append(strip_html_comments(src.read_text(encoding='utf-8')))

    if not texts:
        print('FAIL: нет входных MD', file=sys.stderr)
        return 1

    combined = '\n\n'.join(texts)
    md = markdown.Markdown(extensions=['tables', 'toc', 'fenced_code'])
    body = md.convert(combined)
    toc = md.toc

    html = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<style>{CSS}</style>
</head>
<body>
<h1>{TITLE}</h1>
<nav class="toc">{toc}</nav>
<hr>
{body}
</body>
</html>
'''

    out = BOOK / 'book2600.html'
    out.write_text(html, encoding='utf-8')
    print(f'OK {out.name} ({out.stat().st_size} Б)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
