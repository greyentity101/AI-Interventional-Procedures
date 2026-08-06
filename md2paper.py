#!/usr/bin/env python3
"""md2paper.py — Markdown -> styled HTML for headless-Edge print-to-pdf.

Usage:
    python md2paper.py --in paper.md --out paper.html [--template academic|resume]
    python md2paper.py --in resume.md --out resume.html --template resume

Converts known $$...$$ math blocks to static Unicode HTML (offline, no MathJax),
renders tables, and wraps the body in a print CSS template (A4).
"""
import argparse
import re
import html as html_mod

import markdown

# --- Known math blocks (paper section 7) -> static HTML ---------------------
MATH = {
    r"$$L = -\sum_{i=1}^{n} y_i \log(\hat{y}_i)$$":
        r'<div class="math">L = &#8722;&#8721;<sub>i=1</sub><sup>n</sup> y<sub>i</sub>&#183;log(&#375;i)</div>',
    r"$$\sigma(z_i) = \frac{e^{z_i}}{\sum_{j=1}^{n} e^{z_j}}$$":
        r'<div class="math">&#963;(z<sub>i</sub>) = e<sup>z<sub>i</sub></sup> / &#8721;<sub>j=1</sub><sup>n</sup> e<sup>z<sub>j</sub></sup></div>',
    r"$$\theta = \theta - \eta \nabla_\theta J(\theta)$$":
        r'<div class="math">&#952; &#8592; &#952; &#8722; &#951;&#183;&#8711;<sub>&#952;</sub>J(&#952;)</div>',
    r"$$\text{Attention}(Q, K, V) = \operatorname{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$":
        r'<div class="math">Attention(Q,K,V) = softmax(QK<sup>T</sup>/&#8730;d<sub>k</sub>)&#183;V</div>',
    r"$$P = \frac{1}{1 + e^{-(b_0 + b_1 x_1 + b_2 x_2 + \cdots + b_n x_n)}}$$":
        r'<div class="math">P = 1 / (1 + e<sup>&#8722;(b<sub>0</sub> + b<sub>1</sub>x<sub>1</sub> + b<sub>2</sub>x<sub>2</sub> + &#8230; + b<sub>n</sub>x<sub>n</sub>)</sup>)</div>',
}


def preprocess_math(text: str) -> str:
    for src, repl in MATH.items():
        text = text.replace(src, repl)
    # Any remaining $$...$$ blocks -> monospace fallback (strip delimiters).
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: '<div class="math">' + html_mod.escape(m.group(1)) + "</div>", text, flags=re.S)
    return text


ACADEMIC_CSS = """
@page { size: A4; margin: 20mm 18mm; }
* { box-sizing: border-box; }
body { font-family: Georgia, 'Times New Roman', serif; font-size: 11pt; line-height: 1.5; color: #111; max-width: 175mm; margin: 0 auto; }
h1 { font-size: 17pt; line-height: 1.25; margin: 0 0 2mm; }
h2 { font-size: 13pt; margin: 6mm 0 2.5mm; border-bottom: 0.4pt solid #444; padding-bottom: 1mm; }
h3 { font-size: 11.5pt; margin: 4mm 0 1.5mm; }
h4 { font-size: 11pt; font-style: italic; margin: 3mm 0 1mm; }
p { margin: 0 0 2.5mm; text-align: justify; }
blockquote { margin: 2mm 6mm; padding-left: 4mm; border-left: 2pt solid #888; color: #333; }
hr { border: none; border-top: 0.5pt solid #888; margin: 4mm 0; }
.math { font-family: 'Cambria Math', 'Times New Roman', serif; text-align: center; margin: 3mm 0; font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; font-size: 9pt; }
th, td { border: 0.4pt solid #999; padding: 1.2mm 2mm; text-align: left; vertical-align: top; }
thead th { background: #eef; }
tr { page-break-inside: avoid; }
ol.refs { font-size: 9.5pt; padding-left: 8mm; }
ol.refs li { margin-bottom: 1.6mm; }
ol.refs p { margin: 0; text-align: left; }
ul, ol { margin: 1mm 0 2.5mm; padding-left: 7mm; }
li { margin-bottom: 0.8mm; }
code { font-family: 'Courier New', monospace; font-size: 9pt; }
.byline { text-align: center; margin-bottom: 5mm; }
.byline .affil { font-size: 10.5pt; color: #333; margin-top: 1mm; }
"""

RESUME_CSS = """
@page { size: A4; margin: 14mm 16mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.35; color: #111; max-width: 178mm; margin: 0 auto; }
h1 { font-size: 20pt; margin: 0 0 1mm; letter-spacing: 0.5pt; }
h2 { font-size: 12pt; margin: 4mm 0 1.5mm; border-bottom: 1pt solid #222; padding-bottom: 0.6mm; text-transform: uppercase; letter-spacing: 0.4pt; }
h3 { font-size: 11pt; margin: 2.5mm 0 0.5mm; }
p { margin: 0 0 1.8mm; }
ul { margin: 0.5mm 0 2mm; padding-left: 5.5mm; }
li { margin-bottom: 0.7mm; }
.contact { font-size: 10pt; color: #222; margin-bottom: 1mm; }
.contact a { color: #222; text-decoration: none; }
.section { page-break-inside: auto; }
.jobhead { display: flex; justify-content: space-between; font-size: 10.5pt; }
.jobhead .role { font-weight: 600; }
.jobhead .org { font-style: italic; }
"""


def build(template: str, body: str) -> str:
    if template == "resume":
        css, container = RESUME_CSS, ""
    else:
        css, container = ACADEMIC_CSS, '<div class="byline"></div>'
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{args.title}</title>
<style>{css}</style></head>
<body>
{container}
{body}
</body></html>"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="infile", required=True)
    ap.add_argument("--out", dest="outfile", required=True)
    ap.add_argument("--template", choices=["academic", "resume"], default="academic")
    ap.add_argument("--title", default="")
    args = ap.parse_args()

    with open(args.infile, "r", encoding="utf-8") as f:
        raw = f.read()

    raw = preprocess_math(raw)
    body = markdown.markdown(raw, extensions=["tables", "fenced_code", "sane_lists"])
    html_out = build(args.template, body)

    with open(args.outfile, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"wrote {args.outfile} ({len(html_out)} bytes)")
