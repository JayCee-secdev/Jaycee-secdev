"""Builds the dashboard SVGs, README.md and the local preview."""
import base64, json, subprocess, urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO, IMG = ROOT / "profile-repo", ROOT / "profile-repo" / "img"
SPRITES = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-v/black-white/animated/"
BG, LINE, TEXT, MUTED = "#15121f", "#342c4d", "#f4f1fb", "#b3abc9"
ACCENT = "#b48cff"  # Gengar purple

def sprite(num, x, y, w, h):
    data = base64.b64encode(urllib.request.urlopen(f"{SPRITES}{num}.gif").read()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" style="image-rendering:pixelated" href="data:image/gif;base64,{data}"/>'

def t(x, y, s, size=18, color=TEXT, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(s)}</text>'

def box(x, y, w, h, fill=BG, r=16, stroke=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'

def label(x, y, s, color=ACCENT):
    return t(x, y, s.upper(), 15, color, 700, 'letter-spacing="2.5"')

def svg(name, h, body, w=850):
    (IMG / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">{body}</svg>')

def card(h, w=850):
    return box(5, 5, w - 10, h - 10)

def chips(x, y, items, color):
    out = ""
    for s in items:
        w = int(len(s) * 10 + 28)
        out += box(x, y, w, 34, "#201b31", 17, color) + t(x + w / 2, y + 23, s, 17, TEXT, 500, 'text-anchor="middle"')
        x += w + 10
    return out

IMG.mkdir(exist_ok=True)

svg("hero", 240,
    '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b2468"/><stop offset="1" stop-color="#15121f"/></linearGradient></defs>'
    + box(5, 5, 840, 230, "url(#g)")
    + label(36, 52, "Software engineering · Cybersecurity", ACCENT)
    + t(36, 104, "Juan Hernandez", 46, TEXT, 800)
    + t(36, 146, "Incoming Software Engineer, TDP", 24, ACCENT, 600)
    + t(36, 178, "Capital One · New York · February 2027", 20)
    + t(36, 210, "I like building new things and finding creative solutions.", 17, MUTED)
    + sprite(94, 620, 38, 190, 165))

stats = [("Education", "M.S. Cybersecurity", "FIU · spring 2027", ACCENT),
         ("Currently studying", "AWS Cloud", "Practitioner · in progress", ACCENT),
         ("Languages", "English · Spanish", "Both native", ACCENT)]
body = ""
for i, (a, b, c, col) in enumerate(stats):
    x = 5 + i * 283
    body += box(x, 5, 274, 120) + label(x + 20, 39, a, col) + t(x + 20, 76, b, 23, TEXT, 700) + t(x + 20, 104, c, 17, MUTED)
svg("stats", 130, body)

body = card(384) + label(36, 48, "Featured project · Capital One", ACCENT) + t(36, 90, "Artifact Lifecycle System", 32, TEXT, 800)
body += t(36, 119, "Software Engineering Intern, Artifactory Team · June – August 2026", 17, MUTED)
for i, (n, a, col) in enumerate([("300M+", "artifacts in the system", ACCENT), ("$500K+", "projected yearly savings", ACCENT), ("4 weeks", "to a working MVP", ACCENT)]):
    x = 36 + i * 264
    body += box(x, 138, 250, 96, "#201b31", 12) + t(x + 125, 185, n, 36, col, 800, 'text-anchor="middle"') + t(x + 125, 216, a, 16, MUTED, 400, 'text-anchor="middle"')
for i, s in enumerate(["Built the discovery engine that flags stale, untested or outdated artifacts.",
                       "Contributed to the event-driven pipeline that automates archival."]):
    body += t(36, 270 + i * 30, "▸ " + s, 18)
body += chips(36, 328, ["Go", "AWS Lambda", "SQS", "DynamoDB", "JFrog Artifactory"], ACCENT)
svg("featured", 384, body)

def project(name, title, lines, tags, note):
    body = card(196) + label(36, 44, note, ACCENT) + t(36, 82, title, 27, TEXT, 800)
    for i, s in enumerate(lines):
        body += t(36, 112 + i * 25, s, 18, MUTED)
    svg(name, 196, body + chips(36, 147, tags, ACCENT))

project("aws", "AWS IAM Dashboard", ["Serverless detection and visualization of IAM misconfigurations."],
        ["Python", "Flask", "Lambda", "Cognito", "Terraform"], "Project · my part complete")
project("nexus", "NexusHACKS  ↗", ["Backend for a hackathon team-finding app, demoed at ShellHacks 2025."],
        ["Node.js", "Express", "PostgreSQL", "Gemini API"], "Project · view on GitHub")

body = card(218) + label(36, 45, "Toolkit")
for i, (a, items) in enumerate([("Languages", ["Python", "Go", "Java", "JavaScript"]),
                                ("Cloud + security", ["AWS", "Terraform", "Network Security"]),
                                ("Build + data", ["Flask", "React", "Node.js", "PostgreSQL", "MongoDB"])]):
    y = 66 + i * 46
    body += t(36, y + 23, a, 17, MUTED) + chips(196, y, items, LINE)
svg("toolkit", 218, body)

body = box(5, 5, 416, 190) + label(30, 45, "Certifications + awards", ACCENT)
badge = base64.b64encode((ROOT / "tools" / "assets" / "security-plus").read_bytes()).decode()
body += ('<clipPath id="seal"><circle cx="336" cy="176" r="160"/></clipPath>'
         '<svg x="24" y="62" width="116" height="116" viewBox="176 16 320 320">'
         f'<image width="672" height="352" clip-path="url(#seal)" href="data:image/png;base64,{badge}"/></svg>')
body += t(158, 90, "CompTIA Security+  ↗", 22, TEXT, 700) + t(158, 115, "September 2025", 17, MUTED)
body += t(158, 148, "FlagOps CTF winner", 22, TEXT, 700) + t(158, 173, "INIT FIU · 2025", 17, MUTED)
body += box(429, 5, 416, 190) + label(454, 45, "Off the clock", ACCENT)
for i, s in enumerate(["Tech and making new things", "Real Madrid and the NBA", "Favorite: Gengar · Gen 5", "Gen 3 starter: always Treecko"]):
    body += t(454, 82 + i * 30, s, 18)
body += sprite(252, 745, 105, 80, 80)
svg("about", 200, body)

for name, s, col in [("linkedin", "LinkedIn  ↗", ACCENT), ("blog", "Tech blog  ↗", ACCENT)]:
    svg(name, 70, box(5, 5, 415, 60, BG, 16, col) + t(212, 43, s, 21, TEXT, 700, 'text-anchor="middle"'), 425)

def img(name, alt, width="100%"):
    return f'<img src="./img/{name}.svg" width="{width}" alt="{escape(alt)}" />'

def link(url, inner):
    return f'<a href="{url}">{inner}</a>'

readme = "\n".join([
    '<div align="center">',
    img("hero", "Juan Hernandez, incoming Software Engineer in the Technology Development Program at Capital One, New York, starting February 2027. I like building new things and finding creative solutions."),
    img("stats", "M.S. Cybersecurity at FIU, finishing spring 2027. AWS Certified Cloud Practitioner in progress. Native English and Spanish."),
    img("featured", "Featured: Artifact Lifecycle System at Capital One, Software Engineering Intern on the Artifactory Team, June to August 2026. Built the discovery engine that flags stale, untested or outdated artifacts and contributed to the event-driven pipeline that automates archival (Go, AWS Lambda, SQS, DynamoDB, JFrog Artifactory). 300M+ artifacts, $500K+ projected yearly savings, working MVP in 4 weeks."),
    img("aws", "AWS IAM Dashboard, my part complete: serverless detection and visualization of IAM misconfigurations with Python, Flask, Lambda, Cognito and Terraform."),
    link("https://github.com/JayCee-secdev/NexusHACK---ShellHacks-2025-Project", img("nexus", "NexusHACKS: backend for a hackathon team-finding app, demoed at ShellHacks 2025, with Node.js, Express, PostgreSQL and the Gemini API.")),
    img("toolkit", "Toolkit: Python, Go, Java, JavaScript, AWS, Terraform, Network Security, Flask, React, Node.js, PostgreSQL, MongoDB."),
    link("https://www.credly.com/badges/7e967b2e-3344-44a5-981e-fda87e3b50c2/public_url", img("about", "Certifications and awards: CompTIA Security+ (September 2025) and winner of the INIT FIU FlagOps CTF (2025). Off the clock: tech and making new things, Real Madrid, the NBA. Favorite Pokémon Gengar, favorite generation five, Gen 3 starter Treecko.")),
    link("https://www.linkedin.com/in/hernandezjuan24", img("linkedin", "LinkedIn", "50%")) + link("https://jaycee-secdev.github.io/tech-blog/", img("blog", "Tech blog", "50%")),
    "</div>", ""])
(REPO / "README.md").write_text(readme)

html = subprocess.run(["gh", "api", "markdown", "--input", "-"], input=json.dumps({"text": readme, "mode": "markdown"}),
                      capture_output=True, text=True, check=True).stdout
for f in IMG.glob("*.svg"):  # inline: some viewers block images outside the page folder
    html = html.replace(f"./img/{f.name}", "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode())
for name, theme, bg in [("index", "github-markdown", None), ("light", "github-markdown-light", "#fff"), ("dark", "github-markdown-dark", "#0d1117")]:
    css = f"body{{background:{bg}}}" if bg else "@media(prefers-color-scheme:dark){body{background:#0d1117}}"
    (ROOT / "preview" / f"{name}.html").write_text(
        '<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>README preview</title>'
        f'<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/{theme}.min.css">'
        f'<style>{css}.markdown-body{{max-width:850px;margin:auto;padding:16px}}</style><article class="markdown-body">{html}</article>')
