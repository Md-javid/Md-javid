"""Draw the profile front page artwork as plain SVG (text saved as outlines).

Run on Windows (uses the Bahnschrift and Nirmala fonts).
  python scripts/make_front_page.py
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).resolve().parent.parent / "art"
THEMES = {"dark": ("#f0f6fc", "#9198a1", "#ff6a2b"), "light": ("#1f2328", "#59636e", "#e5430a")}


def pack(f):
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


def bahn(wght, wdth):
    return pack(instancer.instantiateVariableFont(TTFont("C:/Windows/Fonts/bahnschrift.ttf"), {"wght": wght, "wdth": wdth}))


def nirmala():
    for n in ("Nirmala.ttc", "Nirmala.ttf"):
        p = Path("C:/Windows/Fonts") / n
        if p.exists():
            return pack(TTCollection(p).fonts[0] if n.endswith("c") else TTFont(p))


HEAVY, BODY, INDIC = bahn(700, 75), bahn(400, 100), nirmala()


def width(s, size, f=BODY):
    return sum(f[1][f[2][ord(c)]].width for c in s) * size / f[3]


def text(s, x, y, size, fill, f=BODY):
    k, pen = size / f[3], SVGPathPen(f[1], ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = f[1][f[2][ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def wrap(s, size, room):
    """break into as few lines as fit, then even them out so no word is left alone"""
    lines = fit(s, size, room)
    while room > 60 and len(fit(s, size, room - 6)) == len(lines):
        room -= 6
    return fit(s, size, room)


def fit(s, size, room):
    lines = [""]
    for w in s.split():
        t = (lines[-1] + " " + w).strip()
        if width(t, size) <= room:
            lines[-1] = t
        else:
            lines.append(w)
    return lines


# ---- drawings: one unbroken pen stroke from (0,-70) to (0,70), plus small details in ink ----
def L(*pts):
    """relative line steps through absolute points"""
    return [("l", b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]


def ring(r):  # a full circle from its top, back to its top
    return [("a", r, 1, 1, 0, 2 * r), ("a", r, 1, 1, 0, -2 * r)]


def mesh(i, a):
    return (L((0, -70), (0, -35.5)) + [("a", 44, 1, 0, 0, 71), ("a", 44, 0, 0, 0, -71), ("a", 44, 1, 1, 0, 71), ("a", 44, 0, 1, 0, -71)] + L((0, -35.5), (0, 70)),
            f'<circle cx="-44" r="6" fill="{i}"/><circle cx="44" r="6" fill="{i}"/>')


def pulse(i, a):
    return (L((0, -70), (0, -34), (13, -26), (0, -18), (56, -5), (-42, 12), (0, 22), (0, 70)),
            f'<circle r="61" fill="none" stroke="{i}" stroke-width="2" stroke-dasharray="1 7" stroke-linecap="round"/>')


def chip(i, a):
    pins = "".join(f"M{s*48} {y}h{s*10}" for s in (-1, 1) for y in (-26, 0, 26))
    w = width("அ", 56, INDIC)
    return (L((0, -70), (0, -42), (42, -42), (42, 42), (-42, 42), (-42, -42), (0, -42), (42, -42), (42, 42), (0, 42), (0, 70)),
            f'<path d="{pins}" stroke="{i}" stroke-width="3" stroke-linecap="round"/>' + text("அ", -w / 2, 19, 56, i, INDIC))


def boxes(i, a):
    ribs = "".join(f"M{x+d} {y+10}v18" for x, y in ((-32, -38), (-64, 0), (0, 0)) for d in (16, 32, 48))
    return (L((0, -70), (0, -38), (32, -38), (32, 0), (64, 0), (64, 38), (-64, 38), (-64, 0), (-32, 0), (-32, -38), (0, -38), (-32, -38), (-32, 0), (32, 0), (0, 0), (0, 70)),
            f'<path d="{ribs}" stroke="{i}" stroke-width="3" stroke-linecap="round"/>')


def policy(i, a):
    t = lambda s: ("a", 12.5, 0, s, 0, 25)
    return (L((0, -70), (0, -50)) + [("l", 52, 0), t(1), ("l", -104, 0), t(0), ("l", 104, 0), t(1), ("l", -104, 0), t(0), ("l", 52, 0)] + L((0, 50), (0, 70)),
            f'<rect x="-30" y="-8" width="62" height="16" fill="{i}"/>')


def rings(i, a):
    at = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{i}"/>' for x, y in (at(36, -35), at(36, 160), at(56, 40), at(56, 150), at(56, -125)))
    return (L((0, -70), (0, -56)) + ring(56) + L((0, -56), (0, -36)) + ring(36) + L((0, -36), (0, -16)) + ring(16) + L((0, -16), (0, 70)), dots)


def pen(steps, k):
    return "".join(f"l{s[1]*k:.2f} {s[2]*k:.2f}" if s[0] == "l" else f"a{s[1]*k:.2f} {s[1]*k:.2f} 0 {s[2]} {s[3]} {s[4]*k:.2f} {s[5]*k:.2f}" for s in steps)


PROJECTS = [
    ("meshgate", "MeshGate", "Your AI agent talks to other sites' agents, with your consent and a receipt.", "Agent to agent, MCP, 8 of 8 test attacks blocked", mesh),
    ("incident-agent", "Incident Agent", "When a data system breaks, it finds the cause and cites the evidence. It can only read.", "AIOps, read-only tools, human approval", pulse),
    ("aura-npu", "Aura-NPU", "An AI assistant that runs on the laptop itself. No internet, 22 Indian languages.", "On-device AI, AMD Ryzen AI", chip),
    ("superport", "SuperPort", "Reads shipping papers and suggests customs codes. A person approves the unsure ones.", "Document AI, RAG, live demo", boxes),
    ("policypulse", "PolicyPulse AI", "Checks company data against privacy rules and flags what breaks them.", "AI governance, HACKFEST 2.0 winner", policy),
    ("blast-radius", "Blast Radius", "Shows what else will break before you change a service.", "Graph database, what-if tests", rings),
]
HEAD, WHO = "I build AI agents that do the work and show the proof.", "AI and automation engineer, B.Tech IT student, Coimbatore"
STEP = .75  # seconds the pen spends on each strip


def save(name, w, h, body, title, n=None):
    css = "" if n is None else (f"<style>.p{{stroke-dasharray:1 2;animation:d {STEP}s linear {.4+n*STEP:.2f}s backwards}}@keyframes d{{from{{stroke-dashoffset:1}}}}"
                               "@media(prefers-reduced-motion:reduce){.p{animation:none}}</style>")
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>{css}{body}</svg>\n', encoding="utf-8")


def stroke(d, a, w):
    return f'<path class="p" pathLength="1" d="{d}" fill="none" stroke="{a}" stroke-width="{w}" stroke-linejoin="round"/>'


def block(lines, x, y, size, lead, fill, f=BODY):
    return "".join(text(l, x, y + k * lead, size, fill, f) for k, l in enumerate(lines))


def line(theme, i, m, a):
    XL, XR, R = 104, 742, 18
    # wide
    b = block(["I build AI agents that do", "the work and show the proof."], 0, 62, 68, 74, i, HEAVY) + text(WHO, 0, 178, 18, m)
    save(f"head-{theme}", 846, 236, b + f'<circle cx="838" cy="216" r="7" fill="{a}"/>' + stroke(f"M838 216H{XL+R}a{R} {R} 0 0 0 -{R} {R}V240", a, 4), HEAD, 0)
    for n, (slug, name, what, tag, draw) in enumerate(PROJECTS):
        left = n % 2 == 0
        x, x2, s = (XL, XR, 1) if left else (XR, XL, -1)
        steps, deco = draw(i, a)
        d = f"M{x} -4V25{pen(steps, 1)}V{222-R}a{R} {R} 0 0 {0 if left else 1} {s*R} {R}H{x2-s*R}a{R} {R} 0 0 {1 if left else 0} {s*R} {R}V250"
        tx = 226 if left else 0
        lines = wrap(what, 19, 600)
        b = stroke(d, a, 4) + f'<g transform="translate({x} 95)">{deco}</g>' + text(name, tx, 72, 46, i, HEAVY)
        b += block(lines, tx, 110, 19, 27, i) + text(tag, tx, 110 + len(lines) * 27 + 8, 16, m)
        save(f"{slug}-{theme}", 846, 242, b, f"{name}. {what}", n + 1)
    b = stroke(f"M{XL} -4V{78-R}a{R} {R} 0 0 0 {R} {R}H470", a, 4) + text("mohamedjavid.dev", XL + 30, 62, 42, i, HEAVY)
    save(f"end-{theme}", 846, 92, b, "mohamedjavid.dev", len(PROJECTS) + 1)
    # phone: the line runs straight down the left edge
    X = 44
    b = block(["I build AI agents", "that do the work", "and show the proof."], 0, 38, 44, 47, i, HEAVY) + block(["AI and automation engineer,", "B.Tech IT student, Coimbatore"], 0, 164, 15, 21, m)
    save(f"head-{theme}-phone", 340, 236, b + f'<circle cx="333" cy="212" r="5" fill="{a}"/>' + stroke(f"M333 212H{X+12}a12 12 0 0 0 -12 12V240", a, 3), HEAD, 0)
    for n, (slug, name, what, tag, draw) in enumerate(PROJECTS):
        steps, deco = draw(i, a)
        lines = wrap(what, 15, 228)
        b = stroke(f"M{X} -4V20.6{pen(steps, .62)}V148", a, 3) + f'<g transform="translate({X} 64) scale(.62)">{deco}</g>'
        b += text(name, 108, 40, 29, i, HEAVY) + block(lines, 108, 63, 15, 20, i)
        assert len(lines) <= 4, (name, lines)
        save(f"{slug}-{theme}-phone", 340, 144, b, f"{name}. {what}", n + 1)
    b = stroke(f"M{X} -4V46a12 12 0 0 0 12 12H290", a, 3) + text("mohamedjavid.dev", X + 20, 46, 30, i, HEAVY)
    save(f"end-{theme}-phone", 340, 68, b, "mohamedjavid.dev", len(PROJECTS) + 1)


OUT.mkdir(parents=True, exist_ok=True)
for theme, colours in THEMES.items():
    line(theme, *colours)
print(sum(f.stat().st_size for f in OUT.glob("*.svg")) // 1024, "KB")
