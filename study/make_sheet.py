"""
make_sheet.py — make a printable study sheet: code on the left, notes on the right.

In:  a script (e.g. scripts/extract.py) and its notes (study/extract.notes.txt)
Out: study/extract.html — open it and print, or turn it into a PDF.

Run: uv run --no-project --with pygments python study/make_sheet.py extract
     For an admin script add "plugin": ... make_sheet.py tree plugin
This is a study tool, not part of the project.
Pygments is the library that code editors and websites use to color code.
"""

import html
import sys

from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

STYLE = "vs"  # the light color theme of Visual Studio Code

name = sys.argv[1]
folder = "scripts"
if sys.argv[2:] == ["plugin"]:
    folder = "plugin"  # the plugin lives in plugin/
code = open(f"{folder}/{name}.py").read()

notes = {}
for line in open(f"study/{name}.notes.txt"):
    if line.startswith("#") or ":" not in line:
        continue
    number, text = line.split(":", 1)
    notes[int(number)] = text.strip()

# Cut the code into colored pieces ("tokens"). One token can cover several lines
# (e.g. a docstring), so we split each token at line ends and color each part.
formatter = HtmlFormatter(style=STYLE)
colored_lines = [""]
for token_type, value in PythonLexer().get_tokens(code):
    css_class = formatter._get_css_class(token_type)
    parts = value.split("\n")
    for index, part in enumerate(parts):
        if index > 0:
            colored_lines.append("")
        if part:
            colored_lines[-1] += f'<span class="{css_class}">{html.escape(part)}</span>'

rows = []
for number, colored in enumerate(colored_lines[:-1], start=1):
    note = notes.get(number, "")
    rows.append(f"<tr><td class=ln>{number}</td><td class=c>{colored}</td>"
                f"<td class=t>{html.escape(note)}</td></tr>")

page = f"""<!DOCTYPE html><html><head><meta charset=utf-8><title>{name}.py</title><style>
@page {{ size: A3 portrait; margin: 8mm; }}
* {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: Helvetica, sans-serif; font-size: 6.5pt; }}
table {{ border-collapse: collapse; width: 100%; }}
td {{ vertical-align: top; padding: 0.3px 5px; border-bottom: 0.3pt solid #ddd; }}
.ln {{ color: #999; text-align: right; width: 22px; }}
.c {{ font-family: Menlo, monospace; white-space: pre-wrap; width: 60%; background: #fafafa; }}
.t {{ width: 40%; }}
tr {{ break-inside: avoid; }}
.legend {{ margin: 0 0 6px; }} .legend .k {{ color: #0000ff; }} .legend .s {{ color: #a31515; }} .legend .c1 {{ color: #008000; }}
{formatter.get_style_defs('.c')}
</style></head><body><h3>{folder}/{name}.py</h3><p class=legend><span class=k>blue = Python words (def, for, if)</span> · <span class=s>red = text (strings)</span> · <span class=c1>green = comments</span> · black = names we chose</p><table>{''.join(rows)}</table></body></html>"""

open(f"study/{name}.html", "w").write(page)
print(f"Saved study/{name}.html")
