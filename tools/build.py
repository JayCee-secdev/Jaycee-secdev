"""Builds the dashboard SVGs, README.md and the local preview."""
import base64, json, re, subprocess, urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO, IMG = ROOT / "profile-repo", ROOT / "profile-repo" / "img"
SPRITES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-v/black-white/animated/"
# Transparent cards sit on GitHub's own background. Cards are drawn for dark mode, then recolored for light.
BG, PANEL, LINE, TEXT, MUTED = "none", "#151b23", "#2f3947", "#eef3fb", "#93a1ba"
BLUE, TEAL = "#5b9bff", "#2dd4bf"  # teal is for highlights only
PURPLE, GREEN = "#b48cff", "#7ccf6b"  # match the Gengar (header) and Treecko (interests) cards

def sprite(num, x, y, w, h):
    data = base64.b64encode(urllib.request.urlopen(f"{SPRITES}{num}.gif").read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" style="image-rendering:pixelated" href="data:image/gif;base64,{data}"/>'

def t(x, y, s, size=18, color=TEXT, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(s)}</text>'

def box(x, y, w, h, fill=BG, r=16, stroke=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'

def label(x, y, s, color=BLUE):
    return t(x, y, s.upper(), 15, color, 700, 'letter-spacing="2.5"')

LIGHT = {PURPLE: "#8250df", GREEN: "#1a7f37", TEXT: "#1f2328", MUTED: "#59636e", PANEL: "#f6f8fa", LINE: "#d1d9e0", BLUE: "#0969da", TEAL: "#0f766e"}

def recolor(markup):
    for dark, light in LIGHT.items():
        markup = markup.replace(dark, light)
    aws = (ROOT / "tools" / "assets" / "brand" / "amazonaws.svg").read_bytes()
    return markup.replace(base64.b64encode(aws).decode(),  # the AWS wordmark needs dark lettering on white
                          base64.b64encode(aws.replace(b"#ffffff", b"#252f3e")).decode())

def svg(name, h, body, w=850):
    markup = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">{body}</svg>')
    (IMG / f"{name}.svg").write_text(markup)
    (IMG / f"{name}-light.svg").write_text(recolor(markup))

def card(h, w=850):
    return box(5, 5, w - 10, h - 10)

BRAND = {"prometheus": "#e6522c", "supabase": "#3ecf8e", "googlechrome": "#4285f4", "claude": "#d97757", "googlegemini": "#8e75b2"}

def icon(name, x, y, size=18, color=TEXT):
    full = ROOT / "tools" / "assets" / "brand" / f"{name}.svg"
    if full.exists():
        data = base64.b64encode(full.read_bytes()).decode()
        return f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{data}"/>'
    color = BRAND.get(name, color)
    if name == "shield":
        d = "M12 1 3 5v6c0 6 4 10 9 12 5-2 9-6 9-12V5z"
    elif name == "doc":
        d = "M5 2h10l5 5v15H5zm9 2v4h4zM8 11v2h9v-2zm0 4v2h9v-2z"
    elif name == "search":
        d = "M10 2a8 8 0 1 0 4.9 14.3l5.4 5.4 1.4-1.4-5.4-5.4A8 8 0 0 0 10 2zm0 2.5a5.5 5.5 0 1 1 0 11 5.5 5.5 0 0 1 0-11z"
    else:
        d = re.search(r' d="([^"]+)"', (ROOT / "tools" / "assets" / "icons" / f"{name}.svg").read_text()).group(1)
    return f'<path transform="translate({x} {y}) scale({size / 24})" fill="{color}" d="{d}"/>'

def textwidth(s, size):
    em = sum(.27 if c in "ijlI.'| " else .36 if c in "frt()-" else .86 if c in "mwMW" else .68 if c.isupper() else .56 for c in s)
    return em * size

LOGOS = {"Speckit": "doc", "Docker": "docker", "TypeScript": "typescript", "Prometheus": "prometheus", "Supabase": "supabase", "Prisma": "prisma", "Chrome MV3": "googlechrome", "Python": "python", "Go": "go", "Java": "openjdk", "JavaScript": "javascript", "AWS": "amazonaws",
         "Terraform": "terraform", "Network Security": "shield", "Flask": "flask", "React": "react",
         "Node.js": "nodedotjs", "PostgreSQL": "postgresql", "MongoDB": "mongodb", "Express": "express",
         "Gemini API": "googlegemini", "boto3": "amazonaws", "Claude Code": "claude"}

def chips(x, y, items, color=LINE):
    out = ""
    for s in items:
        w = round(textwidth(s, 16) + 52)
        out += box(x, y, w, 32, PANEL, 8, color) + icon(LOGOS[s], x + 12, y + 7, 18) + t(x + 37, y + 22, s, 16, TEXT, 500)
        x += w + 8
    return out

def arrow(x1, y1, x2, y2, color=BLUE):
    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
    head = f"{x2},{y2} {x2 - 9*dx - 5*dy},{y2 - 9*dy - 5*dx} {x2 - 9*dx + 5*dy},{y2 - 9*dy + 5*dx}"
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="2"/><polygon points="{head}" fill="{color}"/>'

def node(x, y, w, title, sub, logo, color=LINE):
    mid = x + w / 2
    return (box(x, y, w, 100, PANEL, 10, color) + icon(logo, mid - 14, y + 12, 28, TEAL if color == TEAL else TEXT)
            + t(mid, y + 64, title, 16, TEXT, 700, 'text-anchor="middle"') + t(mid, y + 85, sub, 14, MUTED, 400, 'text-anchor="middle"'))

STEP = 0.9  # seconds each hop of a diagram takes
CALM = '<style>@media (prefers-reduced-motion: reduce){.fx{display:none}}</style>'

def flow(nodes, arrows):
    """nodes: (x, y, width) in the order they light up. arrows: (x1, y1, x2, y2, step)."""
    total = len(nodes) * STEP
    slot = 1 / len(nodes)
    out = CALM + '<g class="fx">'
    for i, (x, y, w) in enumerate(nodes):
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="100" rx="10" fill="none" stroke="{BLUE}" stroke-width="3" opacity="0">'
                f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;{slot / 2:.3f};{slot:.3f};1" dur="{total}s" begin="{i * STEP}s" repeatCount="indefinite"/></rect>')
    for x1, y1, x2, y2, i in arrows:
        timing = f'dur="{total}s" begin="{i * STEP + STEP / 2}s" repeatCount="indefinite"'
        out += (f'<circle cx="{x1}" cy="{y1}" r="5" fill="{TEAL}" opacity="0">'
                f'<animate attributeName="cx" values="{x1};{x2};{x2}" keyTimes="0;{slot:.3f};1" {timing}/>'
                f'<animate attributeName="cy" values="{y1};{y2};{y2}" keyTimes="0;{slot:.3f};1" {timing}/>'
                f'<animate attributeName="opacity" values="1;0" keyTimes="0;{slot:.3f}" calcMode="discrete" {timing}/></circle>')
    return out + "</g>"

def scanner(cx, cy, r):
    out = CALM + "".join(f'<circle cx="{cx}" cy="{cy}" r="{k}" fill="none" stroke="{LINE}" stroke-width="1.5"/>' for k in (r, r * 2 // 3, r // 3))
    out += (f'<g class="fx"><path d="M{cx} {cy}L{cx} {cy - r}A{r} {r} 0 0 1 {cx + r * 0.87:.1f} {cy - r * 0.5:.1f}Z" fill="{BLUE}" opacity=".35">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></path>')
    for dx, dy, at in [(17, -9, 0.7), (-14, 13, 2.6)]:
        out += (f'<circle cx="{cx + dx}" cy="{cy + dy}" r="3.5" fill="{TEAL}" opacity="0">'
                f'<animate attributeName="opacity" values="1;0;0" keyTimes="0;.4;1" dur="4s" begin="{at}s" repeatCount="indefinite"/></circle>')
    return out + "</g>"

IMG.mkdir(exist_ok=True)
for old in IMG.glob("*.svg"):
    old.unlink()

svg("hero", 260,
    box(5, 5, 840, 250, stroke=PURPLE)
    + label(36, 46, "Software engineering · Cybersecurity", PURPLE)
    + t(36, 108, "Juan Hernandez", 54, TEXT, 800)
    + t(36, 152, "Incoming Software Engineer, TDP", 25, PURPLE, 600)
    + t(36, 186, "Capital One · New York · February 2027", 20)
    + t(36, 220, "I like building new things and finding creative solutions.", 17, MUTED)
    + sprite(94, 612, 42, 200, 180))

body = card(100)
for x, a, b in [(145, "Education", "M.S. Cybersecurity, FIU · 2027"), (425, "Studying", "AWS Cloud Practitioner"), (705, "Languages", "English · Spanish")]:
    body += (t(x, 41, a.upper(), 15, MUTED, 700, 'letter-spacing="2.5" text-anchor="middle"')
             + t(x, 70, b, 18, TEXT, 700, 'text-anchor="middle"'))
body += f'<path d="M285 26V74M565 26V74" stroke="{LINE}" stroke-width="1.5"/>'  # equal thirds
svg("facts", 100, body)

def bullets(y, items):
    return "".join(f'<rect x="36" y="{y - 9 + i*30}" width="7" height="7" fill="{BLUE}"/>' + t(56, y + i * 30, s, 18) for i, s in enumerate(items))

body = card(557) + label(36, 44, "Public project · ShellHacks team") + t(36, 88, "Privvy ↗", 33, TEXT, 800)
body += t(36, 118, "A Chrome extension that flags risky terms before you click agree.", 17, MUTED)
for x, a, b, logo in [(36, "Content script", "finds policy links", "googlechrome"), (238, "Service worker", "fetch and extract", "shield"),
                      (440, "Edge function", "validate and limit", "supabase"), (642, "Gemini", "flags and summary", "googlegemini")]:
    body += node(x, 140, 172, a, b, logo)
body += arrow(210, 190, 236, 190) + arrow(412, 190, 438, 190) + arrow(614, 190, 640, 190)
body += node(440, 270, 172, "Postgres", "cache by content hash", "postgresql") + arrow(526, 242, 526, 268)
body += bullets(408, ["Wrote the spec first: requirements, design and tasks",
                      "Guarded fetching against SSRF: HTTPS only, private addresses rejected",
                      "Cached by a hash of the policy text, with no user data"])
body += chips(36, 492, ["TypeScript", "Chrome MV3", "Supabase", "Gemini API"])
body += flow([(36, 140, 172), (238, 140, 172), (440, 140, 172), (642, 140, 172), (440, 270, 172)],
             [(210, 190, 236, 190, 0), (412, 190, 438, 190, 1), (614, 190, 640, 190, 2), (526, 242, 526, 268, 3)])
svg("privvy", 557, body)

body = card(427) + label(36, 44, "Public project · ShellHacks 2025") + t(36, 88, "NexusHACKS ↗", 33, TEXT, 800)
body += t(36, 118, "A team finder for hackathons. I built the backend.", 17, MUTED)
body += node(36, 140, 200, "React app", "client", "react") + node(325, 140, 200, "Express API", "routes and sessions", "express") + node(614, 140, 200, "PostgreSQL", "data and sessions", "postgresql")
body += arrow(238, 190, 323, 190) + arrow(527, 190, 612, 190)
body += bullets(278, ["Server-side sessions stored in Postgres, sent as HTTP-only cookies",
                      "Separate route modules for auth, users and teams",
                      "Passwords hashed with bcrypt, input validated with Zod"])
body += chips(36, 362, ["Node.js", "Express", "Prisma", "PostgreSQL"])
body += flow([(36, 140, 200), (325, 140, 200), (614, 140, 200)], [(238, 190, 323, 190, 0), (527, 190, 612, 190, 1)])
svg("nexus", 427, body)

badge = base64.b64encode((ROOT / "tools" / "assets" / "security-plus").read_bytes()).decode()
body = card(344, 289) + label(26, 44, "Certification")
body += ('<clipPath id="seal"><circle cx="336" cy="176" r="160"/></clipPath>'
         '<svg x="74" y="70" width="140" height="140" viewBox="176 16 320 320">'
         f'<image width="672" height="352" clip-path="url(#seal)" href="data:image/png;base64,{badge}"/></svg>')
body += t(144, 246, "CompTIA Security+ ↗", 20, TEXT, 700, 'text-anchor="middle"') + t(144, 270, "September 2025", 15, MUTED, 400, 'text-anchor="middle"')
body += t(144, 310, "★ FlagOps CTF winner, 2025", 17, TEAL, 600, 'text-anchor="middle"')
svg("cert", 344, body, 289)

body = card(344, 561) + label(28, 44, "Team project") + t(28, 88, "AWS IAM Dashboard ↗", 30, TEXT, 800)
for i, line in enumerate(["A cloud security dashboard that detects and", "visualizes IAM misconfigurations, giving security",
                          "teams one place to review their AWS posture."]):
    body += t(28, 134 + i * 30, line, 18, MUTED)
body += chips(28, 239, ["Python", "Flask", "AWS", "Terraform"]) + chips(28, 279, ["Docker", "Prometheus"])
body += scanner(492, 76, 42)
svg("aws", 344, body, 561)

body = card(305) + label(36, 44, "Experience") + t(36, 88, "Capital One", 33, TEXT, 800)
body += t(36, 118, "Software Engineering Intern, Artifactory Team · June – August 2026", 17, MUTED)
body += bullets(158, ["Built a discovery engine that finds stale artifacts so they can be archived",
                      "Contributed to the event-driven pipeline that handles the archival",
                      "Shipped a working MVP in 4 weeks while learning Go"])
body += chips(36, 240, ["Go", "AWS", "Claude Code", "Speckit"])
svg("intern", 305, body)

body = box(5, 5, 840, 173, stroke=GREEN) + label(36, 44, "Off the clock", GREEN)
for x, lines in [(36, ["Making new things", "Real Madrid · NBA"]),
                 (340, ["Favorite Pokémon: Gengar", "Favorite generation: 5th", "Gen 3 starter: Treecko"])]:
    for i, line in enumerate(lines):
        body += t(x, 86 + i * 32, line, 18)
body += sprite(252, 724, 60, 80, 80)
svg("about", 183, body)

body = card(221) + label(36, 44, "Toolkit")
for i, (a, items) in enumerate([("Languages", ["Python", "Go", "Java", "JavaScript", "TypeScript"]),
                                ("Cloud + security", ["AWS", "Terraform", "Prometheus", "Network Security"]),
                                ("Build + data", ["Flask", "React", "Node.js", "PostgreSQL", "MongoDB"])]):
    y = 68 + i * 44
    body += t(36, y + 22, a, 16, MUTED) + chips(196, y, items)
svg("toolkit", 221, body)

body = card(100) + label(36, 41, "Giving back")
body += t(36, 71, "I like contributing to others, which is why I started my tech blog.", 18)
svg("community", 100, body)

for name, s, col in [("linkedin", "LinkedIn ↗", BLUE), ("blog", "Tech blog ↗", TEAL)]:
    svg(name, 70, box(5, 5, 415, 60, BG, 16, col) + t(212, 43, s, 21, TEXT, 700, 'text-anchor="middle"'), 425)

PAGE = 720  # display width in pixels; cards are drawn 850 wide, so lower this to make everything smaller

def img(name, alt, width="100%"):
    width = round(PAGE * int(width.rstrip("%")) / 100)  # pixels; GitHub still shrinks them on narrow screens
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./img/{name}-light.svg">'
            f'<img src="./img/{name}.svg" width="{width}" alt="{escape(alt)}" /></picture>')

def link(url, inner):
    return f'<a href="{url}">{inner}</a>'

readme = "\n".join([
    '<div align="center">',
    img("hero", "Juan Hernandez, incoming Software Engineer in the Technology Development Program at Capital One, New York, starting February 2027. I like building new things and finding creative solutions."),
    img("facts", "M.S. Cybersecurity at FIU, finishing 2027. Studying for AWS Cloud Practitioner. Native English and Spanish."),
    img("intern", "Experience: Software Engineering Intern on the Artifactory Team at Capital One, June to August 2026. Built a discovery engine that finds stale artifacts so they can be archived, contributed to the event-driven pipeline that handles the archival, and shipped a working MVP in 4 weeks while learning Go. Go, AWS, Claude Code, Speckit."),
    img("toolkit", "Toolkit: Python, Go, Java, JavaScript, TypeScript, AWS, Terraform, Prometheus, Network Security, Flask, React, Node.js, PostgreSQL, MongoDB."),
    link("https://github.com/FIU-INIT-2026-Shellhacks/privvy", img("privvy", "Privvy, a ShellHacks team project: a Chrome extension that flags risky terms before you click agree. A content script finds policy links, a service worker fetches and extracts them, a Supabase Edge Function validates and rate limits, and Gemini returns flags and a summary, cached in Postgres by content hash. I wrote the spec first, guarded fetching against SSRF and cached with no user data.")),
    link("https://github.com/JayCee-secdev/NexusHACK---ShellHacks-2025-Project", img("nexus", "NexusHACKS, a hackathon team finder. I built the backend: a React app calls an Express API backed by PostgreSQL, with server-side sessions in HTTP-only cookies, route modules for auth, users and teams, bcrypt password hashing and Zod validation.")),
    link("https://github.com/AWS-IAM-Dashboard/IAM-Dashboard", img("aws", "AWS IAM Dashboard, a team project: a cloud security dashboard that detects and visualizes IAM misconfigurations. Python, Flask, AWS, Terraform, Docker and Prometheus.", "66%"))
    + link("https://www.credly.com/badges/7e967b2e-3344-44a5-981e-fda87e3b50c2/public_url", img("cert", "CompTIA Security+ certification, September 2025. Winner of the INIT FIU FlagOps CTF, 2025.", "34%")),
    img("about", "Off the clock: making new things, Real Madrid, the NBA. Favorite Pokémon Gengar, favorite generation fifth, Gen 3 starter Treecko."),
    img("community", "Giving back: I like contributing to others, which is why I started my tech blog."),
    link("https://www.linkedin.com/in/hernandezjuan24", img("linkedin", "LinkedIn", "50%")) + link("https://jaycee-secdev.github.io/tech-blog/", img("blog", "Tech blog", "50%")),
    "</div>", ""])
(REPO / "README.md").write_text(readme)

html = subprocess.run(["gh", "api", "markdown", "--input", "-"], input=json.dumps({"text": readme, "mode": "gfm", "context": "JayCee-secdev/Jaycee-secdev"}),
                      capture_output=True, text=True, check=True).stdout
for f in IMG.glob("*.svg"):  # inline: some viewers block images outside the page folder
    html = html.replace(f"./img/{f.name}", "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode())
for name, theme, bg in [("index", "github-markdown", None), ("light", "github-markdown-light", "#fff"), ("dark", "github-markdown-dark", "#0d1117")]:
    css = f"body{{background:{bg}}}" if bg else "@media(prefers-color-scheme:dark){body{background:#0d1117}}"
    html = re.sub(r"(<source[^>]*>)<a [^>]*>(<img[^>]*>)</a>", r"\1\2", html)  # a link here hides <source>
    page = html  # the fixed-theme previews must not depend on this computer's theme
    if name == "dark":
        page = re.sub(r"<source[^>]*>", "", html)
    elif name == "light":
        page = html.replace("(prefers-color-scheme: light)", "all")
    (ROOT / "preview" / f"{name}.html").write_text(
        '<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>README preview</title>'
        f'<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/{theme}.min.css">'
        f'<style>{css}.markdown-body{{max-width:850px;margin:auto;padding:16px}}</style><article class="markdown-body">{page}</article>')
