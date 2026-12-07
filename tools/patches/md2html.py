#!/usr/bin/env python3
"""md2html.py — Markdown -> HTML фрагмент. Pure stdlib."""
import re, sys
from pathlib import Path
from html import escape

def fmt(text):
    text = re.sub(r"`([^`]+)`", lambda m: f"<code>{escape(m.group(1))}</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<a href=\"\2\">\1</a>", text)
    return text

def md_to_html(md):
    out, in_code, code_buf, in_list = [], False, [], False
    for line in md.split("\n"):
        if line.strip().startswith("```"):
            if in_code:
                out.append("<pre><code>" + escape("\n".join(code_buf)) + "</code></pre>")
                code_buf, in_code = [], False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line); continue
        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            lvl = len(m.group(1)); out.append(f"<h{lvl}>{fmt(m.group(2))}</h{lvl}>"); in_list = False; continue
        m = re.match(r"^[-*]\s+(.+)$", line)
        if m:
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{fmt(m.group(1))}</li>"); continue
        if in_list: out.append("</ul>"); in_list = False
        if not line.strip(): continue
        if line.strip().startswith("|") and line.strip().endswith("|"):
            if re.match(r"^\|[\s\-:|]+\|$", line.strip()): continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not out or not out[-1].startswith("<table"):
                out.append("<table>")
                out.append("<tr>" + "".join(f"<th>{fmt(c)}</th>" for c in cells) + "</tr>")
            else:
                out.append("<tr>" + "".join(f"<td>{fmt(c)}</td>" for c in cells) + "</tr>")
            continue
        if out and out[-1].startswith("<tr>"):
            out.append("</table>")
        out.append(f"<p>{fmt(line)}</p>")
    if in_list: out.append("</ul>")
    if in_code: out.append("<pre><code>" + escape("\n".join(code_buf)) + "</code></pre>")
    if out and out[-1].startswith("<tr>"): out.append("</table>")
    return "\n".join(out)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python3 md2html.py input.md template.html output.html")
        sys.exit(1)
    md = Path(sys.argv[1]).read_text(encoding="utf-8")
    template = Path(sys.argv[2]).read_text(encoding="utf-8")
    body = md_to_html(md)
    head = template.split("<body>")[0] + "<body>\n"
    tail = "\n</body>\n</html>"
    head = head.replace("<title>Moon Patrol (Irem, 1982) — Технический отчёт</title>", "<title>Moon Patrol (Atari 2600) — Технический отчёт</title>")
    final = head + "<main style=\"max-width:900px;margin:0 auto;padding:20px;\">\n" + body + "\n</main>" + tail
    Path(sys.argv[3]).write_text(final, encoding="utf-8")
    print(f"OK: {sys.argv[3]} ({Path(sys.argv[3]).stat().st_size} bytes)")
