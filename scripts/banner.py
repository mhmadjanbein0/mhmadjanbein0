"""Draws assets/banner.svg. Edit the text below and run: python scripts/banner.py"""
from pathlib import Path

NAME = "Mohamad Janbein"
ROLE = "Electrical Engineering Student"
LINES = ["Hands-on engineering", "ESP32 | Electronics | Security"]
W, H, CW, STEP = 900, 280, 13.2, 5.0
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
total = STEP * len(LINES)

# Copper traces, left half; the right half is mirrored.
traces = ["M0 40H120L150 70H250", "M0 76H84L120 112H170", "M0 140H120", "M0 204H84L120 168H170", "M0 240H120L150 210H225"]
ends = [(250, 70), (170, 112), (120, 140), (170, 168), (225, 210)]

def side():
    o = []
    for i, (d, (x, y)) in enumerate(zip(traces, ends)):
        o.append(f'<path d="{d}" stroke="#8a5a3c" stroke-width="2" fill="none"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#0d1117" stroke="#d08b5b" stroke-width="2"/>')
        o.append(f'<circle r="3" fill="#5eead4"><animateMotion dur="{3 + i * .45}s" begin="{i * .5}s" repeatCount="indefinite" path="{d}"/></circle>')
    return "".join(o)

lines = ""
for i, text in enumerate(LINES):
    w = len(text) * CW
    x = (W - w) / 2
    n = len(text)
    a, z = i / len(LINES), (i + 1) / len(LINES)
    times, vals = [0.0], [0.0]
    for k in range(1, n + 1):
        times.append(a + (k / n) * (1.5 / total)); vals.append(k * CW)
    times.append(z - .2 / total); vals.append(0)
    kt = ";".join(f"{t:.4f}" for t in times)
    v = ";".join(f"{q:.1f}" for q in vals)
    cx = ";".join(f"{x + q:.1f}" for q in vals)
    op = [(0, 1 if i == 0 else 0)] + ([(a, 1)] if i else []) + ([(z, 0)] if z < 1 else [])
    ot, ov = ";".join(f"{t:.4f}" for t, _ in op), ";".join(str(q) for _, q in op)
    lines += (f'<clipPath id="c{i}"><rect x="{x:.1f}" y="190" height="40" width="0"><animate attributeName="width" calcMode="discrete" dur="{total}s" repeatCount="indefinite" keyTimes="{kt}" values="{v}"/></rect></clipPath>'
      f'<g opacity="0"><animate attributeName="opacity" calcMode="discrete" dur="{total}s" repeatCount="indefinite" keyTimes="{ot}" values="{ov}"/>'
      f'<text clip-path="url(#c{i})" x="{x:.1f}" y="217" textLength="{w:.1f}" font-size="22" fill="#5eead4">{text.replace("&", "&amp;")}</text>'
      f'<rect y="199" width="10" height="22" fill="#5eead4"><animate attributeName="x" calcMode="discrete" dur="{total}s" repeatCount="indefinite" keyTimes="{kt}" values="{cx}"/></rect></g>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME}, {ROLE.replace("&", "and")}" font-family="{MONO}">
<rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>
<g>{side()}</g><g transform="translate({W} 0) scale(-1 1)">{side()}</g>
<text x="450" y="132" text-anchor="middle" textLength="510" lengthAdjust="spacingAndGlyphs" font-size="58" font-weight="700" fill="#f0f6fc">{NAME}</text>
<text x="450" y="174" text-anchor="middle" font-size="21" fill="#e0a27a">{ROLE.replace("&", "&amp;")}</text>
{lines}</svg>'''
Path(__file__).parent.parent.joinpath("assets/banner.svg").write_text(svg, encoding="utf-8")
