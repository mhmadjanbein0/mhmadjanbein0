"""Turns the GitHub contribution graph into a looping breakout animation.

Usage: GITHUB_TOKEN=... python scripts/breakout.py <username>
Standard library only. Writes assets/breakout.svg.
"""
import json, math, os, random, sys, urllib.request
from pathlib import Path

PITCH, CELL, LEFT, TOP = 15, 12, 18, 34
PADDLE_Y, PADDLE_W, SPEED, MAX_HITS = 196, 84, 330, 60
COLORS = {"NONE": "#1b222c", "FIRST_QUARTILE": "#0f5c53", "SECOND_QUARTILE": "#14877a",
          "THIRD_QUARTILE": "#2bb8a6", "FOURTH_QUARTILE": "#5eead4"}

def fetch(user):
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      weeks{contributionDays{date weekday contributionLevel}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": user}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "breakout-svg"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(str(data["errors"]))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def play(bricks, width):
    """Lowest row first, so the ball never passes through a standing brick."""
    path, hits, t = [(0.0, width / 2, PADDLE_Y - 6)], {}, 0.0
    rows = {}
    for b in bricks:
        rows.setdefault(b[1], []).append(b)
    order = [b for r in sorted(rows, reverse=True) for b in random.Random(r).sample(rows[r], len(rows[r]))]
    x = width / 2
    for c, r in order[:MAX_HITS]:
        bx, by = LEFT + c * PITCH + CELL / 2, TOP + r * PITCH + CELL + 5
        t += math.hypot(bx - x, PADDLE_Y - 6 - by) / SPEED
        path.append((t, bx, by)); hits[(c, r)] = t
        land = min(max(bx + max(-130, min(130, bx - x)), 50), width - 50)
        t += math.hypot(land - bx, PADDLE_Y - 6 - by) / SPEED
        path.append((t, land, PADDLE_Y - 6)); x = land
    return path, hits, t + 1.5

def render(weeks):
    width, height = LEFT * 2 + len(weeks) * PITCH - 3, 216
    days = [(c, d["weekday"], d["contributionLevel"]) for c, w in enumerate(weeks) for d in w["contributionDays"]]
    path, hits, dur = play([(c, r) for c, r, lv in days if lv != "NONE"], width)
    loop = f'dur="{dur:.2f}s" repeatCount="indefinite"'
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Contribution graph played as a breakout game">',
           f'<rect width="{width}" height="{height}" rx="12" fill="#0d1117"/>',
           '<g fill="#8b949e" font-size="11" font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">']
    last, last_c = None, -9
    for c, w in enumerate(weeks):
        m = w["contributionDays"][0]["date"][5:7]
        if m != last and c - last_c > 2 and c < len(weeks) - 2:
            out.append(f'<text x="{LEFT + c * PITCH}" y="23">{"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m) - 1]}</text>')
            last_c = c
        last = m
    out.append("</g>")
    for c, r, lv in days:
        box = f'x="{LEFT + c * PITCH}" y="{TOP + r * PITCH}" width="{CELL}" height="{CELL}" rx="2.5"'
        out.append(f'<rect {box} fill="{COLORS["NONE"]}"/>')
        if lv != "NONE":
            k = hits.get((c, r))
            anim = "" if k is None else f'<animate attributeName="opacity" calcMode="discrete" {loop} keyTimes="0;{k / dur:.4f}" values="1;0"/>'
            out.append(f'<rect {box} fill="{COLORS[lv]}">{anim}</rect>')
    def track(attr, pts, off=0):
        pts = pts + [(dur, pts[-1][1])]
        return (f'<animate attributeName="{attr}" {loop} keyTimes="{";".join(f"{p[0] / dur:.4f}" for p in pts)}" '
                f'values="{";".join(f"{p[1] - off:.1f}" for p in pts)}"/>')
    moving = len(path) > 1
    px = [(t, x) for t, x, y in path[::2]]
    out.append(f'<rect x="{width / 2 - PADDLE_W / 2}" y="{PADDLE_Y}" width="{PADDLE_W}" height="7" rx="3.5" fill="#e0a27a">{track("x", px, PADDLE_W / 2) if moving else ""}</rect>')
    ball = track("cx", [(t, x) for t, x, y in path]) + track("cy", [(t, y) for t, x, y in path]) if moving else ""
    out.append(f'<circle cx="{width / 2}" cy="{PADDLE_Y - 6}" r="5" fill="#f0f6fc">{ball}</circle></svg>')
    return "\n".join(out)

if __name__ == "__main__":
    svg = render(fetch(sys.argv[1]))
    Path(__file__).parent.parent.joinpath("assets/breakout.svg").write_text(svg, encoding="utf-8")
