#!/usr/bin/env python3
"""Build the profile SVGs in assets/profile/. Run: python3 tools/build.py"""
import base64, io, math, random
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets" / "profile"
MONO = "/usr/share/fonts/truetype/jetbrains-mono-zorin-os/JetBrainsMono-Regular.ttf"
MONO_MED = "/usr/share/fonts/truetype/jetbrains-mono-zorin-os/JetBrainsMono-Medium.ttf"
SANS = "/usr/share/fonts/truetype/inter-zorin-os/Inter-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/inter-zorin-os/Inter-SemiBold.ttf"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def font_face(name, path, text, weight=400):
    f = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []
    opts.name_IDs = []
    s = subset.Subsetter(options=opts)
    s.populate(text=text + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{name};font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


# ---------------------------------------------------------------- slogan
SLOGAN = [['██╗  ██╗ ██████╗ ██╗    ██╗    ██████╗  █████╗ ██████╗', '██║  ██║██╔═══██╗██║    ██║    ██╔══██╗██╔══██╗██╔══██╗', '███████║██║   ██║██║ █╗ ██║    ██████╔╝███████║██║  ██║', '██╔══██║██║   ██║██║███╗██║    ██╔══██╗██╔══██║██║  ██║', '██║  ██║╚██████╔╝╚███╔███╔╝    ██████╔╝██║  ██║██████╔╝', '╚═╝  ╚═╝ ╚═════╝  ╚══╝╚══╝     ╚═════╝ ╚═╝  ╚═╝╚═════╝'], ['██████╗  ██████╗     ██╗   ██╗ ██████╗ ██╗   ██╗', '██╔══██╗██╔═══██╗    ╚██╗ ██╔╝██╔═══██╗██║   ██║', '██║  ██║██║   ██║     ╚████╔╝ ██║   ██║██║   ██║', '██║  ██║██║   ██║      ╚██╔╝  ██║   ██║██║   ██║', '██████╔╝╚██████╔╝       ██║   ╚██████╔╝╚██████╔╝', '╚═════╝  ╚═════╝        ╚═╝    ╚═════╝  ╚═════╝'], ['██╗    ██╗ █████╗ ███╗   ██╗████████╗    ██╗████████╗', '██║    ██║██╔══██╗████╗  ██║╚══██╔══╝    ██║╚══██╔══╝', '██║ █╗ ██║███████║██╔██╗ ██║   ██║       ██║   ██║', '██║███╗██║██╔══██║██║╚██╗██║   ██║       ██║   ██║', '╚███╔███╔╝██║  ██║██║ ╚████║   ██║       ██║   ██║', ' ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝       ╚═╝   ╚═╝']]  # pyfiglet 'ansi_shadow': HOW BAD / DO YOU / WANT IT


SPIN_RAMP = " .:░▒▓█"


def spin_frames(n=60):
    """The slogan as a two-sided card turning around its vertical axis, re-drawn in ASCII each frame.
    Each half turn eases in and out so the words rest facing front long enough to read."""
    width = max(len(l) for g in SLOGAN for l in g)
    # centre each word group horizontally
    out_src = []
    glyphs = []
    for k, g in enumerate(SLOGAN):
        if k:
            out_src.append([0.0] * width)
            glyphs.append([" "] * width)
        gw = max(len(l.rstrip()) for l in g)
        off = (width - gw) // 2
        for l in g:
            row = [0.0] * width
            glyph = [" "] * width
            for j, ch in enumerate(l.rstrip()):
                row[off + j] = 1.0 if ch == "█" else (0.42 if ch != " " else 0.0)
                glyph[off + j] = ch
            out_src.append(row)
            glyphs.append(glyph)
    srows, scols = len(out_src), width
    rows, cols = srows + 4, width + 4
    dist = 5.0  # camera distance in half-widths; smaller means stronger perspective
    frames = []
    for i in range(n):
        t = (i / n) * 2  # two half turns per loop
        half, f = int(t), t - int(t)
        e = f * f * (3 - 2 * f)
        th = math.pi * (half + e)
        c, s_ = math.cos(th), math.sin(th)
        shade = 0.25 + 0.75 * abs(c)
        lines = []
        for r in range(rows):
            line = ""
            yv = (r + 0.5 - rows / 2) / (scols / 2)  # same units as x (card half widths)
            for col in range(cols):
                x = (col + 0.5 - cols / 2) / (scols / 2)
                # screen x = u*c*dist/(dist + u*s)  ->  solve for u on the card
                den = c * dist - x * s_
                if abs(den) < 1e-6:
                    line += " "
                    continue
                u = x * dist / den
                if u < -1 or u > 1:
                    line += " "
                    continue
                z = u * s_
                if dist + z <= 0.1:
                    line += " "
                    continue
                scale = dist / (dist + z)
                v = yv / scale
                rr = math.floor(v * (scols / 2) + srows / 2)
                uu = u if c >= 0 else -u  # back face shows the words the right way round
                cc = math.floor((uu + 1) / 2 * scols)
                if not (0 <= rr < srows and 0 <= cc < scols):
                    line += " "
                    continue
                if abs(c) > 0.985:
                    line += glyphs[rr][cc]
                    continue
                d = out_src[rr][cc] * shade
                line += SPIN_RAMP[int(round(d * (len(SPIN_RAMP) - 1)))]
            lines.append(line.rstrip().ljust(cols))
        frames.append(lines)
    return frames


# ---------------------------------------------------------------- hero
W, H = 846, 378
PROMPTS = [
    'Try "no scrolling after 11pm"',
    'Try "fly the drone through the third gate"',
    'Try "read chapter three out loud"',
]


def hero():
    rnd = random.Random(3)
    WARP = 2.1  # seconds of star warp before the window shows

    lines = []
    add = lines.append
    # star warp
    cx, cy = 423, 187
    stars = []
    kf = []
    for i in range(120):
        a = rnd.uniform(0, 2 * math.pi)
        d0 = rnd.uniform(4, 40)
        d1 = rnd.uniform(380, 560)
        delay = rnd.uniform(0, 0.9)
        dur = rnd.uniform(0.5, 0.8)
        ch = rnd.choice("*.+---")
        fill = "#ededed" if i % 4 == 0 else "#9a9a9a"
        deg = math.degrees(a)
        x0, y0 = cx + d0 * math.cos(a), cy + d0 * math.sin(a)
        x1, y1 = cx + d1 * math.cos(a), cy + d1 * math.sin(a)
        kf.append(
            f"@keyframes s{i}{{0%{{opacity:0;transform:translate({x0:.0f}px,{y0:.0f}px) rotate({deg:.0f}deg) scale(.3)}}"
            f"15%{{opacity:1}}100%{{opacity:.9;transform:translate({x1:.0f}px,{y1:.0f}px) rotate({deg:.0f}deg) scale(1.6)}}}}"
            f".s{i}{{opacity:0;animation:s{i} {dur:.2f}s cubic-bezier(.5,0,1,.6) {delay:.2f}s 2 both}}"
        )
        stars.append(f'<text class="s{i}" font-size="14" text-anchor="middle" fill="{fill}">{esc(ch)}</text>')

    # slogan: the block letters spin around the vertical axis as ASCII frames
    frames = spin_frames()
    N = len(frames)
    T = 6.0  # seconds per full turn
    bx, fs, lh = 177, 6.4, 7.6
    y0 = 86
    dt = T / N
    for i in range(N):
        kf.append(f".b{i}{{opacity:0;animation:bf {T}s step-end {WARP + 0.4 + i * dt:.3f}s infinite}}")
    kf.append(f"@keyframes bf{{0%{{opacity:1}}{100 / N:.3f}%{{opacity:0}}100%{{opacity:0}}}}")
    boulder = []
    for i, fr in enumerate(frames):
        t = "".join(
            f'<tspan x="{bx}" y="{y0 + r * lh:.1f}">{esc(line).replace(" ", "&#160;")}</tspan>' for r, line in enumerate(fr) if line.strip()
        )
        boulder.append(f'<text class="b{i}" font-size="{fs}" text-anchor="middle" fill="#d8d8d8" xml:space="preserve">{t}</text>')

    # rotating prompt suggestions
    P = 4.0
    np_ = len(PROMPTS)
    kf.append(
        f"@keyframes pr{{0%{{opacity:0}}3%{{opacity:1}}{100 / np_ - 3:.2f}%{{opacity:1}}{100 / np_:.2f}%{{opacity:0}}100%{{opacity:0}}}}"
    )
    prompts = []
    for i, p in enumerate(PROMPTS):
        kf.append(f".p{i}{{opacity:0;animation:pr {P * np_}s linear {WARP + 0.6 + i * P:.2f}s infinite}}")
        prompts.append(f'<text class="p{i}" x="62" y="331" font-size="13" fill="#6b6b6b">{esc(p)}</text>')

    css = (
        "text{font-family:GM,ui-monospace,monospace}"
        ".nm{font-weight:500}"
        f"@keyframes win{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}"
        f".win{{opacity:0;animation:win .5s ease-out {WARP:.2f}s 1 both}}"
        f"@keyframes out{{to{{opacity:0}}}}.warp{{animation:out .3s linear {WARP:.2f}s 1 both}}"
        f"@keyframes bl{{50%{{opacity:0}}}}.cur{{animation:bl 1.1s step-end infinite}}"
        + "".join(kf)
        + "@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}"
        + "".join(f".s{i}" + "{opacity:0!important}" for i in range(1, 120)) + "".join(f".b{i}" + "{opacity:0!important}" for i in range(1, N))
        + ".s0{opacity:0!important}" + "".join(f".p{i}{{opacity:0!important}}" for i in range(1, np_)) + "}"
    )

    body = f"""
<rect x="5" y="0" width="836" height="374" rx="12" fill="#0d0d0d"/>
<g class="warp">{''.join(stars)}</g>
<g class="win">
<rect x="5" y="0" width="836" height="30" fill="#161616"/>
<circle cx="24" cy="15" r="5.5" fill="#3a3a3a"/><circle cx="42" cy="15" r="5.5" fill="#3a3a3a"/><circle cx="60" cy="15" r="5.5" fill="#3a3a3a"/>
<text x="423" y="20" font-size="12" text-anchor="middle" fill="#8a8a8a">~/sisiphamus</text>
<rect x="24.5" y="46.5" width="797" height="246" rx="9" fill="none" stroke="#3a3a3a"/>
<rect x="34" y="40" width="88" height="14" fill="#0d0d0d"/>
<text x="40" y="51" font-size="12" fill="#bdbdbd">sisiphamus</text>
<text class="nm" x="{bx}" y="72" font-size="14" text-anchor="middle" fill="#f2f2f2">Adam Towner</text>
{''.join(boulder)}
<text x="{bx}" y="281" font-size="12" text-anchor="middle" fill="#7a7a7a">Houston, Texas</text>
<line x1="330.5" y1="66" x2="330.5" y2="272" stroke="#333"/>
<text class="nm" x="354" y="80" font-size="13" fill="#f2f2f2">About</text>
<text x="354" y="104" font-size="13" fill="#c8c8c8">Building Habit: smart glasses that help you</text>
<text x="354" y="124" font-size="13" fill="#c8c8c8">keep your habits. Studying at Rice University.</text>
<line x1="354" y1="141.5" x2="798" y2="141.5" stroke="#333"/>
<text class="nm" x="354" y="166" font-size="13" fill="#f2f2f2">Stack</text>
<text x="354" y="190" font-size="13" fill="#c8c8c8">Kotlin · Python · Lean · JavaScript · Android</text>
<text class="nm" x="354" y="220" font-size="13" fill="#f2f2f2">Elsewhere</text>
<text x="354" y="244" font-size="13" fill="#c8c8c8">habit.glass · adam-does-stuf.pages.dev</text>
<text x="354" y="268" font-size="12" fill="#6b6b6b">end wasted human potential. i like the future.</text>
<rect x="24.5" y="309.5" width="797" height="34" rx="8" fill="none" stroke="#3a3a3a"/>
<text x="38" y="331" font-size="13" fill="#f2f2f2">&gt;</text>
<rect class="cur" x="52" y="319" width="8" height="15" fill="#e6e6e6"/>
{''.join(prompts)}
<text x="38" y="364" font-size="11.5" fill="#6b6b6b">? for shortcuts</text>
</g>"""
    import re
    used = "".join(re.findall(r">([^<]*)<", body)).replace("&#160;", " ").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")
    face = font_face("GM", MONO, used + SPIN_RAMP) + font_face("GM", MONO_MED, used, 500)
    alt = ("Animated terminal: ASCII stars streak past, then Adam Towner's welcome card from Houston and big ASCII "
           "letters reading How bad do you want it. Building Habit, smart glasses that help you keep your habits. Stack: Kotlin, Python, Lean, "
           "JavaScript, Android.")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(alt)}">'
           f'<title>Adam Towner</title><defs><clipPath id="win"><rect x="5" y="0" width="836" height="374" rx="12"/></clipPath></defs>'
           f'<style>{face}{css}</style><g clip-path="url(#win)">{body}</g></svg>')
    (OUT / "hero.svg").write_text(svg)


# ---------------------------------------------------------------- tiles
TILES = [
    # name, title, desc lines, width, art
    ("habit", "Habit", ["Smart glasses that help you keep your habits"], 423, "glasses"),
    ("dronebench", "DroneBench", ["AI agents design drones. Every one flies before it scores"], 423, "drone"),
    ("babel", "Babel", ["An Android e-reader that", "reads your books out loud"], 211, "book"),
    ("ricecraft", "RiceCraft", ["The Rice Spring Hack site", "as a block world"], 211, "blocks"),
    ("pequalnp", "P vs NP proofs", ["Lean 4 proofs from the", "public AI attempt"], 211, "lean"),
    ("site", "Adam does stuff", ["Everything else I make", "and write"], 211, "site"),
]


def art(kind, w):
    a = []
    iw = w - 10
    if kind == "glasses":
        # wayfarer-style front view, lenses ~ 1.35:1, bridge ~ 0.3 lens width
        lw, lh, br = 54, 38, 16
        x0 = iw - 40 - (2 * lw + br)
        y0 = 22
        for k in (0, 1):
            x = x0 + k * (lw + br)
            a.append(f'<path d="M{x} {y0+4}q0-4 4-4h{lw-8}q4 0 4 4v{lh-16}q0 {16} -{lw/2-2} {16}h-4q-{lw/2-4} 0-{lw/2-4}-{16}z" fill="#141414" stroke="#d6d6d6" stroke-width="3"/>')
        a.append(f'<path d="M{x0+lw} {y0+9}q{br/2} -6 {br} 0" fill="none" stroke="#d6d6d6" stroke-width="3"/>')
        a.append(f'<line x1="{x0-14}" y1="{y0+4}" x2="{x0}" y2="{y0+4}" stroke="#d6d6d6" stroke-width="3"/><line x1="{x0+2*lw+br}" y1="{y0+4}" x2="{x0+2*lw+br+14}" y2="{y0+4}" stroke="#d6d6d6" stroke-width="3"/>')
        a.append(f'<circle class="rec" cx="{x0+2*lw+br-8}" cy="{y0+8}" r="2.5" fill="#ff5a4e"/>')
        logs = [("07:30", "lift: done"), ("12:40", "protein: 92 g"), ("23:05", "scroll: skipped")]
        for i, (t, s) in enumerate(logs):
            y = 20 + i * 17
            a.append(f'<g class="lg{i}"><rect x="14" y="{y}" width="{x0-44}" height="13" rx="4" fill="#171717"/>'
                     f'<text x="20" y="{y+9.5}" font-size="8.5" fill="#7a7a7a" font-family="GT">{t}</text>'
                     f'<text x="50" y="{y+9.5}" font-size="8.5" fill="#cfcfcf" font-family="GT">{s}</text></g>')
    elif kind == "drone":
        cx, cy = iw - 104, 44
        a.append(f'<path d="M14 66 C 70 10, 120 70, 190 30 S 270 50, {cx-30} {cy}" fill="none" stroke="#3a3a3a" stroke-width="1.5" stroke-dasharray="3 4"/>')
        for gx in (70, 150):
            a.append(f'<rect x="{gx}" y="22" width="16" height="34" rx="3" fill="none" stroke="#555" stroke-width="1.5"/>')
        a.append(f'<line x1="{cx-20}" y1="{cy-20}" x2="{cx+20}" y2="{cy+20}" stroke="#d6d6d6" stroke-width="3"/><line x1="{cx+20}" y1="{cy-20}" x2="{cx-20}" y2="{cy+20}" stroke="#d6d6d6" stroke-width="3"/>')
        a.append(f'<rect x="{cx-7}" y="{cy-7}" width="14" height="14" rx="3" fill="#d6d6d6"/>')
        for dx, dy in ((-20, -20), (20, -20), (-20, 20), (20, 20)):
            a.append(f'<g transform="translate({cx+dx} {cy+dy})"><g class="rot"><ellipse rx="12" ry="2.2" fill="#9a9a9a"/><ellipse rx="2.2" ry="12" fill="#5a5a5a"/></g></g>')
        a.append(f'<text x="{iw-14}" y="22" font-size="9" fill="#7a7a7a" text-anchor="end" font-family="GT">score</text>')
        a.append(f'<text x="{iw-14}" y="38" font-size="14" fill="#f2f2f2" text-anchor="end" font-family="GT">0.87</text>')
    elif kind == "book":
        a.append('<path d="M20 22h52q8 0 8 6v40q0-5-8-5H20z" fill="#171717" stroke="#9a9a9a" stroke-width="1.5"/>')
        a.append('<path d="M140 22H88q-8 0-8 6v40q0-5 8-5h52z" fill="#171717" stroke="#9a9a9a" stroke-width="1.5"/>')
        for i in range(5):
            a.append(f'<rect x="28" y="{30+i*6}" width="{36 - (i%2)*8}" height="2" rx="1" fill="#3f3f3f"/><rect x="88" y="{30+i*6}" width="{40 - (i%3)*6}" height="2" rx="1" fill="#3f3f3f"/>')
        for i in range(9):
            h = [6, 14, 22, 12, 26, 16, 8, 18, 10][i]
            a.append(f'<rect class="wv{i%3}" x="{152+i*5}" y="{44-h/2}" width="3" height="{h}" rx="1.5" fill="#d6d6d6"/>')
    elif kind == "blocks":
        def cube(x, y, s, top, left, right):
            return (f'<path d="M{x} {y}l{s} {-s/2}l{s} {s/2}l{-s} {s/2}z" fill="{top}"/>'
                    f'<path d="M{x} {y}l{s} {s/2}v{s}l{-s} {-s/2}z" fill="{left}"/>'
                    f'<path d="M{x+2*s} {y}l{-s} {s/2}v{s}l{s} {-s/2}z" fill="{right}"/>')
        s = 12
        grid = [(c, r, 0) for r in range(3) for c in range(3)] + [(0, 0, 1), (1, 0, 1), (0, 1, 1), (0, 0, 2)]
        grid.sort(key=lambda p: (p[2], p[0] + p[1]))
        ox, oy = 100, 40
        for c, r, h in grid:
            x = ox + (c - r) * s
            y = oy + (c + r) * s / 2 - h * s
            a.append(cube(x, y, s, "#d6d6d6", "#7a7a7a", "#4a4a4a") if h else cube(x, y, s, "#5f8a4f", "#3e3428", "#2c251c"))
    elif kind == "lean":
        rows = [("theorem", "#9a9a9a", " sat_reduces ", "#f2f2f2"), ("  :=", "#9a9a9a", " by simp", "#cfcfcf"),
                ("theorem", "#9a9a9a", " p_ne_np ", "#f2f2f2"), ("  :=", "#9a9a9a", " sorry", "#e8b34a")]
        for i, (k, kc, v, vc) in enumerate(rows):
            a.append(f'<text x="18" y="{30+i*13}" font-size="9.5" font-family="GT"><tspan fill="{kc}">{esc(k)}</tspan><tspan fill="{vc}">{esc(v)}</tspan></text>')
        a.append('<text x="186" y="43" font-size="11" fill="#6fbf73" text-anchor="end" font-family="GT">✓</text>')
        a.append('<text class="cur" x="186" y="69" font-size="11" fill="#e8b34a" text-anchor="end" font-family="GT">?</text>')
    elif kind == "site":
        a.append('<rect x="14" y="14" width="173" height="58" rx="8" fill="#171717"/>')
        a.append('<rect x="14" y="14" width="173" height="13" rx="8" fill="#1d1d1d"/><rect x="14" y="22" width="173" height="5" fill="#1d1d1d"/>')
        for i in range(3):
            a.append(f'<circle cx="{24+i*7}" cy="20.5" r="2" fill="#3a3a3a"/>')
        a.append('<rect x="24" y="36" width="70" height="6" rx="3" fill="#d6d6d6"/><rect x="24" y="48" width="120" height="3" rx="1.5" fill="#3f3f3f"/><rect x="24" y="56" width="96" height="3" rx="1.5" fill="#3f3f3f"/>')
        a.append('<rect x="150" y="36" width="26" height="26" rx="5" fill="#2a2a2a"/>')
    return "".join(a)


def tile(name, title, desc, w, kind):
    iw = w - 10
    single = w > 300
    ty = 104 if single else 92
    t = [f'<text x="14" y="{ty}" font-size="15.5" fill="#fff" font-family="GB">{esc(title)}</text>']
    for i, d in enumerate(desc):
        t.append(f'<text x="14" y="{ty + 18 + i * 14}" font-size="11.5" fill="#a3a3a3" font-family="GS">{esc(d)}</text>')
    body = f'<rect width="{iw}" height="136" fill="#0e0e0e"/>{art(kind, w)}{"".join(t)}'
    import re
    gt = "".join(re.findall(r">([^<]*)<", body))
    faces = font_face("GB", SANS_BOLD, title, 600) + font_face("GS", SANS, " ".join(desc)) + font_face("GT", MONO, gt + "✓?")
    label = f"{title}: {' '.join(desc)}."
    css = (faces +
           "@keyframes spin{to{transform:rotate(360deg)}}.rot{animation:spin .35s linear infinite}"
           "@keyframes pulse{0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}}"
           ".wv0,.wv1,.wv2{transform-box:fill-box;transform-origin:center;animation:pulse 1s ease-in-out infinite}.wv1{animation-delay:-.33s}.wv2{animation-delay:-.66s}"
           "@keyframes bl{50%{opacity:0}}.cur,.rec{animation:bl 1.2s step-end infinite}"
           "@keyframes in{from{opacity:0;transform:translateX(-6px)}to{opacity:1;transform:none}}"
           ".lg0,.lg1,.lg2{animation:in .5s ease-out both}.lg1{animation-delay:.6s}.lg2{animation-delay:1.2s}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="140" viewBox="0 0 {w} 140" role="img" aria-label="{esc(label)}">'
           f'<title>{esc(label)}</title><defs><clipPath id="c"><rect width="{iw}" height="136" rx="14"/></clipPath></defs>'
           f'<style>{css}</style><g transform="translate(5 0)" clip-path="url(#c)">{body}</g></svg>')
    (OUT / f"tile-{name}.svg").write_text(svg)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    hero()
    for t in TILES:
        tile(*t)
    print("built", sorted(p.name for p in OUT.iterdir()))
