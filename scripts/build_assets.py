#!/usr/bin/env python3
"""Generates every SVG used by the profile README into assets/, in a dark and a light version.

Signature: a grid of dots whose size follows a diagonal band, pulsing gently along the diagonal.
All animations stop under prefers-reduced-motion. Run: python3 scripts/build_assets.py
"""

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = Path(__file__).resolve().parent / "skill-icons"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

# Palette: #4C1D95 (deep), #6E40C9 (core), #8B5CF6 (bright) + white.
THEMES = {
    "dark": {
        "bg": "#0F0A1E", "bg2": "#1A1033", "card": "#140D28", "stroke": "#2C2050",
        "text": "#FFFFFF", "sub": "#C4B5FD", "muted": "#A59DC4", "accent": "#A78BFA",
        "pill": "#24183F", "pill_text": "#E9E3FF",
        "dots": ["#4C1D95", "#6E40C9", "#8B5CF6", "#C4B5FD"],
        "code": {"kw": "#A78BFA", "key": "#F5F3FF", "str": "#C4B5FD", "punct": "#8B80B3", "num": "#4A3F72"},
    },
    "light": {
        "bg": "#F6F2FF", "bg2": "#EDE5FF", "card": "#FBF9FF", "stroke": "#DCD0FA",
        "text": "#1E1240", "sub": "#6E40C9", "muted": "#5A5178", "accent": "#6E40C9",
        "pill": "#EDE5FF", "pill_text": "#3B1F7A",
        "dots": ["#4C1D95", "#6E40C9", "#8B5CF6", "#B9A2F7"],
        "code": {"kw": "#6E40C9", "key": "#1E1240", "str": "#7C3AED", "punct": "#6B6390", "num": "#B8ACE0"},
    },
}


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_width(text, size, factor=0.56):
    """Generous width estimate: system fonts differ between platforms."""
    return len(text) * size * factor


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def ramp(colors, t):
    t = min(max(t, 0), 1) * (len(colors) - 1)
    i = min(int(t), len(colors) - 2)
    return mix(colors[i], colors[i + 1], t - i)


def style(extra=""):
    return f"""<style>
text{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
.dot{{transform-box:fill-box;transform-origin:center;animation:pulse 5.6s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{transform:scale(1);opacity:1}}50%{{transform:scale(.55);opacity:.6}}}}
{extra}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>"""


def dots(theme, x, y, cols, rows, gap, rmax, shape, animate=True, period=5.6):
    """Dot grid: radius = rmax * shape(u, v), u/v in [0, 1]. Delay follows the diagonal so the pulse travels."""
    out = []
    for r in range(rows):
        for c in range(cols):
            u, v = c / max(cols - 1, 1), r / max(rows - 1, 1)
            k = shape(u, v)
            radius = rmax * k
            if radius < 1.2:
                continue
            fill = ramp(theme["dots"], (u + (1 - v)) / 2)
            cx, cy = x + c * gap, y + r * gap
            if animate:
                delay = -((c + r) * 0.22) % period
                out.append(f'<circle class="dot" style="animation-delay:-{delay:.2f}s" cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="{fill}"/>')
            else:
                out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="{fill}"/>')
    return "".join(out)


def band(width=0.34, fade_left=0.0):
    """Diagonal band from bottom-left to top-right, optionally fading out on the left edge."""
    def shape(u, v):
        d = abs(u - (1 - v)) / width
        k = max(0.0, 1 - d * d)
        if fade_left:
            k *= min(1.0, u / fade_left)
        return k
    return shape


def svg(w, h, body, label, extra_style="", display_width=None):
    dw = display_width or w
    dh = round(h * dw / w)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{dw}" height="{dh}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}"><title>{esc(label)}</title>{style(extra_style)}{body}</svg>\n')


# --- Header ---------------------------------------------------------------

def header(t):
    w, h = 1200, 360
    body = (
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="32" fill="url(#bg)"/>'
        + dots(t, 760, 34, 15, 12, 27, 10.5, band(0.42, fade_left=0.35))
        + f'<text x="72" y="96" class="mono" font-size="24" font-weight="600" letter-spacing="2" fill="{t["accent"]}">~/mosugar</text>'
        f'<text x="68" y="196" font-size="92" font-weight="800" letter-spacing="-2" fill="{t["text"]}">Mohamed Sekkar</text>'
        f'<text x="72" y="256" font-size="38" font-weight="600" fill="{t["sub"]}">Full-Stack &amp; Mobile Developer · Paris</text>'
        f'<text x="72" y="306" font-size="30" fill="{t["muted"]}">I build things people love to use.</text>'
    )
    return svg(w, h, body, "Mohamed Sekkar, Full-Stack & Mobile Developer, Paris. I build things people love to use.")


def header_mobile(t):
    """Narrow header for phones: same content, larger relative type."""
    w, h = 600, 380
    body = (
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="28" fill="url(#bg)"/>'
        + dots(t, 352, 24, 9, 6, 26, 9, band(0.5, fade_left=0.3))
        + f'<text x="38" y="66" class="mono" font-size="22" font-weight="600" letter-spacing="2" fill="{t["accent"]}">~/mosugar</text>'
        f'<text x="34" y="196" font-size="62" font-weight="800" letter-spacing="-1.5" fill="{t["text"]}">Mohamed Sekkar</text>'
        f'<text x="38" y="248" font-size="30" font-weight="600" fill="{t["sub"]}">Full-Stack &amp; Mobile Developer</text>'
        f'<text x="38" y="290" font-size="30" font-weight="600" fill="{t["sub"]}">Paris</text>'
        f'<text x="38" y="342" font-size="24" fill="{t["muted"]}">I build things people love to use.</text>'
    )
    return svg(w, h, body, "Mohamed Sekkar, Full-Stack & Mobile Developer, Paris. I build things people love to use.")


# --- Ticker: Web · Mobile · Backend · Design ---------------------------------

def ticker(t, w=1200, size=50):
    h, slot = round(size * 2.2), w / 4
    words = ["Web", "Mobile", "Backend", "Design"]
    items = []
    # Two copies so the loop is seamless: the strip moves by exactly one copy (4 slots = the full width).
    for i in range(9):
        items.append(f'<text x="{slot / 2 + i * slot:.0f}" y="{h * 0.65:.0f}" text-anchor="middle" font-size="{size}" font-weight="700" '
                     f'letter-spacing="-0.5" fill="{t["text"]}">{words[i % 4]}</text>')
        items.append(f'<circle cx="{i * slot:.0f}" cy="{h * 0.65 - size * 0.32:.0f}" r="{size * 0.14:.1f}" fill="{t["dots"][2]}"/>')
    body = (
        f'<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".14" stop-color="#fff"/><stop offset=".86" stop-color="#fff"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="m"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask></defs>'
        f'<g mask="url(#m)"><g class="strip">{"".join(items)}</g></g>'
    )
    extra = f".strip{{animation:scroll 18s linear infinite}}@keyframes scroll{{to{{transform:translateX(-{w}px)}}}}"
    return svg(w, h, body, "Web · Mobile · Backend · Design", extra)


# --- Link pills ---------------------------------------------------------------

LINKS = [
    ("portfolio", "Portfolio", "mohamedsekkar.com"),
    ("linkedin", "LinkedIn", "Connect"),
    ("behance", "Behance", "Designs"),
    ("email", "Email", "Say hi"),
]


def pill(t, label, value):
    size, h = 26, 64
    lw = text_width(label, size, 0.6)
    vw = text_width(value, size, 0.56)
    w = round(30 + 14 + lw + 22 + vw + 28)
    split = 30 + 14 + lw + 10
    body = (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="31" fill="{t["pill"]}" stroke="{t["stroke"]}" stroke-width="2"/>'
        f'<circle cx="30" cy="32" r="7" fill="{t["dots"][2]}"/>'
        f'<text x="46" y="41" font-size="{size}" font-weight="700" fill="{t["text"]}">{esc(label)}</text>'
        f'<line x1="{split:.0f}" y1="18" x2="{split:.0f}" y2="46" stroke="{t["stroke"]}" stroke-width="2"/>'
        f'<text x="{split + 12:.0f}" y="41" font-size="{size}" fill="{t["sub"]}">{esc(value)}</text>'
    )
    return svg(w, h, body, f"{label}: {value}", display_width=round(w * 0.6))


# --- Section dividers -----------------------------------------------------------

SECTIONS = [
    ("hello", "01", "Hello"),
    ("stack", "02", "What I work with"),
    ("shipped", "03", "Things I've shipped"),
    ("now", "04", "Right now"),
    ("contributions", "05", "My contributions"),
]


def divider(t, number, title, w=1200, size=36):
    h = round(size * 2.5)
    label = title.upper()
    gap = size * 2
    lw = text_width(label, size, 0.72) + len(label) * 3
    x0 = gap + size * 1.6 + lw + 30
    y = round(size * 1.6)
    cy = y - size * 0.33
    body = (
        f'<text x="0" y="{y}" class="mono" font-size="{size}" font-weight="700" fill="{t["accent"]}">{number}</text>'
        f'<text x="{gap:.0f}" y="{y}" font-size="{size}" font-weight="800" letter-spacing="3" fill="{t["text"]}">/ {esc(label)}</text>'
    )
    # The line only appears when it has room; the three signature dots always close the divider.
    if x0 < w - 120:
        body += f'<line x1="{x0:.0f}" y1="{cy:.0f}" x2="{w - 60}" y2="{cy:.0f}" stroke="{t["stroke"]}" stroke-width="3" stroke-linecap="round"/>'
    body += (f'<circle cx="{w - 42}" cy="{cy:.0f}" r="5" fill="{t["dots"][1]}"/><circle cx="{w - 22}" cy="{cy:.0f}" r="7" fill="{t["dots"][2]}"/>'
             f'<circle cx="{w - 4}" cy="{cy:.0f}" r="3.5" fill="{t["dots"][3]}"/>')
    return svg(w, h, body, f"{number} · {title}")


# --- Code editor: const mohamed = { … } ------------------------------------

CODE = [
    'const mohamed = {',
    '  based: "Paris, France 🇫🇷",',
    '  role: "Full-Stack & Mobile Dev",',
    '  stack: ["React", "Laravel", "React Native"],',
    '  alsoDo: ["UI/UX", "Spring Boot", "Next.js"],',
    '  speaks: ["Français", "English", "العربية"],',
    '  shipping: "since 2023",',
    '  lookingFor: "12-month alternance",',
    '  funFact: "I design what I build 🎨",',
    '};',
]

# Narrow version for phones: arrays wrap so the font can stay large.
CODE_MOBILE = [
    'const mohamed = {',
    '  based: "Paris, France 🇫🇷",',
    '  role: "Full-Stack & Mobile Dev",',
    '  stack: ["React", "Laravel",',
    '    "React Native"],',
    '  alsoDo: ["UI/UX", "Spring Boot",',
    '    "Next.js"],',
    '  speaks: ["Français", "English",',
    '    "العربية"],',
    '  shipping: "since 2023",',
    '  lookingFor: "12-month alternance",',
    '  funFact: "I design what I build 🎨",',
    '};',
]

TOKEN = re.compile(r'(?P<str>"[^"]*")|(?P<kw>\bconst\b)|(?P<key>\w+(?=:))|(?P<name>\w+)|(?P<punct>[^\w\s"]+)|(?P<space>\s+)')


def highlight(line, colors):
    parts = []
    for m in TOKEN.finditer(line):
        kind, value = m.lastgroup, m.group()
        if kind == "space":
            parts.append(esc(value))
            continue
        color = {"str": colors["str"], "kw": colors["kw"], "key": colors["key"], "name": colors["key"], "punct": colors["punct"]}[kind]
        weight = ' font-weight="700"' if kind == "kw" else ""
        parts.append(f'<tspan fill="{color}"{weight}>{esc(value)}</tspan>')
    return "".join(parts)


def editor(t, code=CODE, w=1000, size=30, display_width=820):
    line_h, top = round(size * 1.53), 118
    h = top + len(code) * line_h + 30
    c = t["code"]
    rows = []
    for i, line in enumerate(code):
        y = top + i * line_h
        rows.append(f'<text x="44" y="{y}" class="mono" font-size="{size * 0.8:.0f}" text-anchor="end" fill="{c["num"]}">{i + 1}</text>')
        rows.append(f'<text x="70" y="{y}" class="mono" font-size="{size}" xml:space="preserve">{highlight(line, c)}</text>')
    caret_y = top + (len(code) - 1) * line_h
    body = (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="26" fill="{t["card"]}" stroke="{t["stroke"]}" stroke-width="2"/>'
        f'<path d="M1 27a26 26 0 0 1 26-26h{w - 54}a26 26 0 0 1 26 26v35H1z" fill="{t["pill"]}"/>'
        f'<circle cx="38" cy="32" r="9" fill="{t["dots"][0]}"/><circle cx="68" cy="32" r="9" fill="{t["dots"][1]}"/>'
        f'<circle cx="98" cy="32" r="9" fill="{t["dots"][2]}"/>'
        f'<text x="{w / 2}" y="41" text-anchor="middle" class="mono" font-size="24" fill="{t["muted"]}">mohamed.ts</text>'
        + "".join(rows)
        + f'<rect class="caret" x="{70 + size * 1.6:.0f}" y="{caret_y - size * 0.85:.0f}" width="{size * 0.46:.0f}" height="{size * 1.07:.0f}" rx="2" fill="{t["dots"][2]}"/>'
    )
    extra = ".caret{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    label = ("const mohamed = { based: Paris, France; role: Full-Stack & Mobile Dev; stack: React, Laravel, React Native; "
             "alsoDo: UI/UX, Spring Boot, Next.js; speaks: Français, English, العربية; shipping: since 2023; "
             "lookingFor: 12-month alternance; funFact: I design what I build }")
    return svg(w, h, body, label, extra, display_width=display_width)


# --- Skills: one card per category ------------------------------------------

SKILLS = {
    "frontend": ("Frontend", [("React", "React"), ("Next.js", "NextJS"), ("TypeScript", "TypeScript"), ("JavaScript", "JavaScript"),
                              ("Tailwind", "TailwindCSS"), ("Sass", "Sass"), ("Vite", "Vite")]),
    "mobile-backend": ("Mobile & Backend", [("React Native", "React"), ("Laravel", "Laravel"), ("PHP", "PHP"), ("Java", "Java"),
                                            ("Spring Boot", "Spring"), ("Node.js", "NodeJS"), ("Express", "ExpressJS")]),
    "data-tools": ("Data & Tools", [("MySQL", "MySQL"), ("PostgreSQL", "PostgreSQL"), ("Supabase", "Supabase"), ("MongoDB", "MongoDB"),
                                    ("Docker", "Docker"), ("Git", "Git"), ("Figma", "Figma")]),
}


def icon(name, variant, prefix, x, y, size):
    path = ICONS / f"{name}-{variant.capitalize()}.svg"
    if not path.exists():
        path = ICONS / f"{name}.svg"
    src = path.read_text()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", src, re.S).group(1)
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', inner)
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 256 256">{inner}</svg>'


def skills(t, variant, key):
    title, items = SKILLS[key]
    w, h, slot, size = 540, 420, 125, 84
    body = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="30" fill="{t["card"]}" stroke="{t["stroke"]}" stroke-width="2"/>',
        f'<text x="34" y="66" font-size="30" font-weight="800" letter-spacing="2" fill="{t["accent"]}">{esc(title.upper())}</text>',
        dots(t, 446, 30, 4, 3, 18, 6, lambda u, v: 0.45 + 0.55 * (1 - abs(u - (1 - v))), animate=False),
    ]
    for i, (label, name) in enumerate(items):
        row, col = divmod(i, 4)
        offset = (4 - min(4, len(items) - row * 4)) * slot / 2
        cx = 20 + offset + col * slot + slot / 2
        y = 104 + row * 152
        body.append(icon(name, variant, f"{key}{i}_", cx - size / 2, y, size))
        body.append(f'<text x="{cx}" y="{y + size + 34}" text-anchor="middle" font-size="22" font-weight="600" fill="{t["text"]}">{esc(label)}</text>')
    return svg(w, h, "".join(body), f"{title}: " + ", ".join(label for label, _ in items), display_width=270)


# --- Project cards ------------------------------------------------------------

PROJECTS = {
    "wardd-music": ("🎵", "Wardd Music", "Studio site: booking + AI assistant", ["Next.js", "React", "Tailwind", "GSAP"], "Live ↗", None),
    "recur": ("📱", "Recur", "Subscription tracker, 100% offline", ["Expo", "React Native", "TypeScript", "SQLite"], "Case study →", None),
    "eljamai-couture": ("👗", "ElJamai Couture", "Couture e-shop: Stripe & Apple Pay", ["React", "Laravel", "MySQL", "Stripe"], "Case study →", None),
    "repere-rh": ("🧑‍💼", "Repère RH", "HR firm site, automated emails", ["Laravel 12", "PHP 8.3", "Tailwind 4", "Alpine.js"], "Live ↗", None),
    "sky-services-maroc": ("📨", "Sky Services Maroc", "Bulk SMS agency site, quote flow", ["Laravel 13", "PHP 8.3", "Tailwind 4", "Alpine.js"], "Live ↗", None),
    "nexly": ("💬", "Nexly", "Random video & text chat, no account", ["Next.js 15", "React 19", "TypeScript", "Supabase Realtime", "Cloudflare"],
              "Try it ↗", "in progress"),
}


def card(t, key):
    emoji, title, line, stack, cta, badge = PROJECTS[key]
    w, h = 600, 380
    body = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="30" fill="{t["card"]}" stroke="{t["stroke"]}" stroke-width="2"/>',
        dots(t, 456, 28, 6, 4, 22, 7, band(0.6)),
        f'<text x="40" y="96" font-size="34">{emoji}</text>',
        f'<text x="40" y="160" font-size="50" font-weight="800" letter-spacing="-1" fill="{t["text"]}">{esc(title)}</text>',
        f'<text x="40" y="210" font-size="29" fill="{t["muted"]}">{esc(line)}</text>',
    ]
    if badge:
        bw = text_width(badge, 20, 0.6) + 32
        body.append(f'<rect x="96" y="66" width="{bw:.0f}" height="38" rx="19" fill="{t["pill"]}" stroke="{t["dots"][2]}" stroke-width="2"/>'
                    f'<text x="{96 + bw / 2:.0f}" y="92" text-anchor="middle" font-size="20" font-weight="700" fill="{t["accent"]}">{badge}</text>')
    x, y = 40, 242
    for item in stack:
        pw = text_width(item, 22, 0.6) + 30
        if x + pw > w - 40:
            x, y = 40, y + 50
        body.append(f'<rect x="{x}" y="{y}" width="{pw:.0f}" height="40" rx="20" fill="{t["pill"]}"/>'
                    f'<text x="{x + pw / 2:.0f}" y="{y + 28}" text-anchor="middle" font-size="22" font-weight="600" fill="{t["pill_text"]}">{esc(item)}</text>')
        x += pw + 10
    body.append(f'<text x="{w - 40}" y="{h - 30}" text-anchor="end" font-size="24" font-weight="700" fill="{t["accent"]}">{esc(cta)}</text>')
    label = f"{title}{' (in progress)' if badge else ''}: {line}. Stack: {', '.join(stack)}. {cta.rstrip(' ↗→')}"
    return svg(w, h, "".join(body), label, display_width=405)


# --- Footer -------------------------------------------------------------------

def footer(t):
    w, h = 1200, 300
    body = (
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="32" fill="url(#bg)"/>'
        + dots(t, 800, 30, 14, 10, 27, 10, band(0.45, fade_left=0.3))
        + f'<text x="72" y="130" font-size="50" font-weight="800" letter-spacing="-1" fill="{t["text"]}">Got a project or an</text>'
        f'<text x="72" y="190" font-size="50" font-weight="800" letter-spacing="-1" fill="{t["text"]}">alternance in mind?</text>'
        f'<text x="72" y="254" font-size="40" font-weight="700" fill="{t["accent"]}">Let\'s talk →</text>'
        f'<rect x="72" y="266" width="236" height="4" rx="2" fill="{t["dots"][2]}"/>'
    )
    return svg(w, h, body, "Got a project or an alternance in mind? Let's talk.")


def footer_mobile(t):
    w, h = 600, 300
    body = (
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"]}"/>'
        f'<stop offset="1" stop-color="{t["bg2"]}"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="28" fill="url(#bg)"/>'
        + dots(t, 380, 24, 8, 4, 26, 8.5, band(0.55, fade_left=0.3))
        + f'<text x="38" y="150" font-size="40" font-weight="800" letter-spacing="-1" fill="{t["text"]}">Got a project or an</text>'
        f'<text x="38" y="198" font-size="40" font-weight="800" letter-spacing="-1" fill="{t["text"]}">alternance in mind?</text>'
        f'<text x="38" y="254" font-size="34" font-weight="700" fill="{t["accent"]}">Let\'s talk →</text>'
        f'<rect x="38" y="266" width="202" height="4" rx="2" fill="{t["dots"][2]}"/>'
    )
    return svg(w, h, body, "Got a project or an alternance in mind? Let's talk.")


def main():
    ASSETS.mkdir(exist_ok=True)
    files = {}
    for name, t in THEMES.items():
        files[f"header-{name}.svg"] = header(t)
        files[f"ticker-{name}.svg"] = ticker(t)
        files[f"editor-{name}.svg"] = editor(t)
        files[f"footer-{name}.svg"] = footer(t)
        # Phone versions (README: <source media="(max-width: 600px) and (prefers-color-scheme: …)">).
        files[f"header-mobile-{name}.svg"] = header_mobile(t)
        files[f"ticker-mobile-{name}.svg"] = ticker(t, w=600, size=32)
        files[f"editor-mobile-{name}.svg"] = editor(t, CODE_MOBILE, w=600, size=22, display_width=600)
        files[f"footer-mobile-{name}.svg"] = footer_mobile(t)
        for key, label, value in LINKS:
            files[f"link-{key}-{name}.svg"] = pill(t, label, value)
        for key, number, title in SECTIONS:
            files[f"divider-{key}-{name}.svg"] = divider(t, number, title)
            files[f"divider-{key}-mobile-{name}.svg"] = divider(t, number, title, w=600, size=28)
        for key in SKILLS:
            files[f"skills-{key}-{name}.svg"] = skills(t, name, key)
        for key in PROJECTS:
            files[f"project-{key}-{name}.svg"] = card(t, key)
    for filename, content in files.items():
        (ASSETS / filename).write_text(content)
    total = sum((ASSETS / f).stat().st_size for f in files)
    print(f"{len(files)} files, {total / 1024:.0f} KB")


if __name__ == "__main__":
    main()
