import os
import re
import subprocess
import mistune

md_text = open("docs/report.md", encoding="utf-8").read()

lines = md_text.splitlines()
title = lines[0].lstrip("# ").strip()
author_lines = []
idx = 1
while idx < len(lines) and not lines[idx].startswith("## "):
    if lines[idx].strip():
        author_lines.append(lines[idx].strip())
    idx += 1

rest_md = re.sub(r"(?m)^---\s*$", "", "\n".join(lines[idx:]))
body_html = mistune.create_markdown(plugins=["table"])(rest_md)

body_html = re.sub(
    r"<h2>Abstract</h2>\s*<p>(.*?)</p>",
    r'<div class="abstract-block"><h2>Abstract</h2><p class="abstract">\1</p></div>',
    body_html,
    count=1,
    flags=re.S,
)

fig_num = [0]
def wrap_fig(m):
    fig_num[0] += 1
    src, alt = m.group(1), m.group(2)
    return (
        f'<figure class="ieee-fig">'
        f'<img src="{src}" alt="{alt}">'
        f'<figcaption>Fig. {fig_num[0]}. {alt}.</figcaption>'
        f'</figure>'
    )
body_html = re.sub(r'<p><img src="([^"]+)" alt="([^"]+)"\s*/?></p>', wrap_fig, body_html)

tbl_titles = [
    "TABLE I<br><span>Experimental Configurations</span>",
    "TABLE II<br><span>Evaluation Results Across All 342 Trials</span>",
]
tbl_idx = [0]
def wrap_table(m):
    i = tbl_idx[0]
    tbl_idx[0] += 1
    cap = tbl_titles[i] if i < len(tbl_titles) else f"TABLE {i+1}"
    wide = " wide-block" if i == 1 else ""
    return f'<div class="ieee-table{wide}"><div class="table-caption">{cap}</div>{m.group(0)}</div>'
body_html = re.sub(r"<table>.*?</table>", wrap_table, body_html, flags=re.S)

body_html = re.sub(
    r"(<h2>References</h2>\s*)<ol>(.*?)</ol>",
    r'\1<ol class="ieee-refs">\2</ol>',
    body_html,
    flags=re.S,
)

author_html = "<br>".join(author_lines)
base_uri = "file://" + os.path.abspath("docs") + "/"

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<base href="{base_uri}">
<style>
  @page {{
    size: letter;
    margin: 0.72in 0.65in 0.78in 0.65in;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Latin Modern Roman", "DejaVu Serif", Georgia, serif;
    font-size: 9.5pt;
    line-height: 1.28;
    color: #000;
    margin: 0;
  }}
  header.paper-header {{
    text-align: center;
    margin-bottom: 16pt;
    padding-bottom: 4pt;
  }}
  header.paper-header h1 {{
    font-size: 20pt;
    font-weight: normal;
    line-height: 1.18;
    margin: 0 0 10pt 0;
    letter-spacing: -0.2px;
  }}
  header.paper-header .author {{
    font-size: 10.5pt;
    line-height: 1.35;
    color: #111;
  }}
  main.two-col {{
    column-count: 2;
    column-gap: 0.24in;
    column-fill: balance;
  }}
  p {{
    margin: 0 0 5.5pt 0;
    text-align: justify;
    hyphens: auto;
    text-indent: 1.2em;
  }}
  h2 + p, h3 + p, .ieee-table + p, .ieee-fig + p, p.abstract, p.keywords {{
    text-indent: 0;
  }}
  .abstract-block {{
    margin-bottom: 10pt;
  }}
  .abstract-block h2 {{
    margin-top: 0;
  }}
  p.abstract {{
    font-size: 9pt;
    line-height: 1.26;
    font-style: italic;
    margin-bottom: 0;
  }}
  h2 {{
    font-size: 10pt;
    font-weight: normal;
    text-transform: uppercase;
    font-variant: small-caps;
    text-align: center;
    letter-spacing: 0.5px;
    margin: 12pt 0 5pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 9.5pt;
    font-weight: normal;
    font-style: italic;
    margin: 8pt 0 3.5pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  ul, ol {{
    margin: 3pt 0 6pt 0;
    padding-left: 14pt;
    text-align: justify;
  }}
  li {{ margin-bottom: 3pt; }}
  code {{
    font-family: "Latin Modern Mono", "DejaVu Sans Mono", monospace;
    font-size: 8.3pt;
    background: none;
    padding: 0;
  }}
  .wide-block {{
    column-span: all;
    margin: 10pt 0 10pt 0;
  }}
  .ieee-table {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin: 8pt 0 9pt 0;
  }}
  .table-caption {{
    text-align: center;
    font-size: 8.2pt;
    letter-spacing: 0.4px;
    margin-bottom: 4pt;
    line-height: 1.25;
  }}
  .table-caption span {{
    font-variant: small-caps;
    font-size: 8.8pt;
    letter-spacing: 0.2px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.2pt;
    line-height: 1.25;
    border-top: 1pt solid #000;
    border-bottom: 1pt solid #000;
  }}
  thead tr {{ border-bottom: 0.6pt solid #000; }}
  th, td {{ padding: 3pt 4pt; border: none; text-align: left; }}
  th {{ font-weight: bold; }}
  figure.ieee-fig {{
    margin: 7pt 0 8pt 0;
    text-align: center;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  figure.ieee-fig img {{
    display: block;
    width: 100%;
    max-height: 2.05in;
    object-fit: contain;
    margin: 0 auto 3pt auto;
  }}
  figure.ieee-fig figcaption {{
    font-size: 8pt;
    color: #111;
    line-height: 1.22;
    text-align: center;
  }}
  ol.ieee-refs {{
    list-style: none;
    padding-left: 0;
    counter-reset: ref;
    font-size: 8.3pt;
    line-height: 1.24;
  }}
  ol.ieee-refs li {{
    counter-increment: ref;
    padding-left: 18pt;
    text-indent: -18pt;
    margin-bottom: 3.5pt;
    text-align: left;
  }}
  ol.ieee-refs li::before {{ content: "[" counter(ref) "] "; }}
</style>
</head>
<body>
  <header class="paper-header">
    <h1>{title}</h1>
    <div class="author">{author_html}</div>
  </header>
  <main class="two-col">
    {body_html}
  </main>
</body>
</html>"""

html_path = "/tmp/runescale_report.html"
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

subprocess.run(
    [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--print-to-pdf=docs/report.pdf",
        html_path,
    ],
    check=True,
)
print("Built docs/report.pdf")
