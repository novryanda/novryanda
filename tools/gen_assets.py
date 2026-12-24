#!/usr/bin/env python3
"""
Generate all custom SVG assets for the novryanda GitHub profile README.
Pure CSS animations only (GitHub blocks <script>). No external <image> refs.
Run from repo root:  python tools/gen_assets.py
"""
import json, os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

ICONS = json.load(open(os.path.join(ROOT, "tools", "icons.json"), encoding="utf-8"))

# ---------- palette / fonts ----------
BG        = "#0D1117"
SURFACE   = "#121826"
CYAN      = "#00F0FF"
CYAN2     = "#38BDF8"
MAGENTA   = "#EC4899"
PURPLE    = "#7C3AED"
TEXT      = "#F8FAFC"
MUTED     = "#94A3B8"
MONO  = "'JetBrains Mono','Fira Code',ui-monospace,Consolas,monospace"
SANS  = "'Segoe UI',system-ui,-apple-system,sans-serif"

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def mono_w(text, size):
    """estimate monospace string width"""
    return len(text) * size * 0.62

def txt(x, y, s, size, fill, anchor="start", weight="400", ls="0", family=SANS, opacity="1"):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" '
            f'letter-spacing="{ls}" opacity="{opacity}">{esc(s)}</text>')

ICON_VB = {"dokploy": 600}  # non-24 viewBox icons

def icon(name, x, y, size, color, opacity="1"):
    d = ICONS.get(name, "")
    if not d:
        return ""
    vb = ICON_VB.get(name, 24)
    sc = size / vb
    return (f'<g transform="translate({x},{y}) scale({sc})" opacity="{opacity}">'
            f'<path fill="{color}" d="{d}"/></g>')

def rrect(cx, cy, w, h, r, fill, stroke=None, sw=None, grad=None, opacity="1"):
    s = (f'<rect x="{cx}" y="{cy}" width="{w}" height="{h}" rx="{r}" '
         f'fill="{fill}" opacity="{opacity}"')
    if grad:
        s += f' stroke="url(#{grad})" stroke-width="{sw or 1.3}"'
    elif stroke:
        s += f' stroke="{stroke}" stroke-width="{sw or 1.3}"'
    s += "/>"
    return s

def pill(text, x, y, h, color, size=11, padx=16, fill=SURFACE, textcolor=TEXT, sw=1.2):
    w = mono_w(text, size) + padx * 2
    body = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{color}" stroke-width="{sw}"/>'
    label = txt(x + w/2, y + h/2 + size*0.34, text, size, textcolor, "middle", "500")
    return f'<g>{body}{label}</g>', w

def head(h, aria):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 {h}" '
            f'width="850" height="{h}" role="img" aria-label="{aria}">\n'
            f'<style>\n{css}\n</style>\n<rect width="850" height="{h}" fill="{BG}"/>\n')

css = """
.cursor { animation: blink 1.05s steps(2,start) infinite; }
@keyframes blink { to { visibility: hidden; } }
.eq { transform-box: fill-box; transform-origin: 50% 100%; animation: eqb 1.1s ease-in-out infinite; }
@keyframes eqb { 0%,100% { transform: scaleY(0.3); } 50% { transform: scaleY(1); } }
.glowc { filter: url(#glowc); }
.dot { animation: pulse 2.2s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.25; } }
"""

# =====================================================================
# 1. banner.svg
# =====================================================================
H, ARIA = 220, "NOVRYANDA banner"
def banner():
    H, ARIA = 220, "NOVRYANDA banner"
    w = []
    w.append(head(H, ARIA))
    w.append('<defs>'
             '<linearGradient id="bgrad" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#00F0FF"/><stop offset="1" stop-color="#EC4899"/>'
             '</linearGradient>'
             '<filter id="glowc" x="-30%" y="-30%" width="160%" height="160%">'
             '<feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>'
             '</filter></defs>')
    # HUD cut-corner frame
    m = 18
    x0, y0, x1, y1 = 22, 14, 828, 206
    c = 20
    frame = (f'<path d="M{x0+c},{y0} L{x1-c},{y0} L{x1},{y0+c} L{x1},{y1-c} L{x1-c},{y1} '
             f'L{x0+c},{y1} L{x0},{y1-c} L{x0},{y0+c} Z" fill="{SURFACE}" opacity="0.6" '
             f'stroke="url(#bgrad)" stroke-width="1.6"/>')
    w.append(frame)
    # corner brackets
    for (cx, cy, dx, dy) in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        w.append(f'<path d="M{cx+dx*30},{cy} L{cx+dx*30},{cy+dy*9} M{cx},{cy+dy*30} L{cx+dx*9},{cy+dy*30}" '
                 f'stroke="{CYAN}" stroke-width="2" opacity="0.8" fill="none"/>')
    # circuit lines (left + right)
    w.append(f'<path d="M{x0},{96} h70 M{x0+40},{96} v-14 M{x0+70},{96} v22 M{x0+70},{118} h18" stroke="{CYAN}" stroke-width="1.2" fill="none" opacity="0.5"/>')
    w.append(f'<circle cx="{x0+70}" cy="{96}" r="2.4" fill="{CYAN}" opacity="0.7"/>')
    w.append(f'<path d="M{x1},{132} h-58 M{x1-32},{132} v-16 M{x1-32},{132} v18" stroke="{MAGENTA}" stroke-width="1.2" fill="none" opacity="0.5"/>')
    w.append(f'<circle cx="{x1-32}" cy="{132}" r="2.4" fill="{MAGENTA}" opacity="0.7"/>')
    # HUD corner labels
    w.append(txt(x0+12, y0+20, "// NOVRYANDA // v2.0", 9.5, MUTED, ls="2", family=MONO))
    w.append(txt(x1-12, y0+20, "SYS.STATUS: ONLINE", 9.5, CYAN2, "end", ls="2", family=MONO))
    dot_x = (x1 - 12) - (len("SYS.STATUS: ONLINE") * (9.5 * 0.62 + 2)) - 10
    w.append(f'<rect class="dot" x="{dot_x:.0f}" y="{y0+12}" width="6" height="6" rx="1.5" fill="#22C55E"/>')
    # title + glow + subtitle
    w.append(txt(425, 88, "M. NOVRYANDA REZA", 40, CYAN, "middle", "700", "5", SANS, "0.35") + txt(425, 88, "M. NOVRYANDA REZA", 40, TEXT, "middle", "700", "5"))
    w.append(txt(425, 122, "SOFTWARE ENGINEER  \u2022  WEB & MOBILE ARCHITECT", 12.5, CYAN2, "middle", "500", "4", MONO))
    w.append(f'<line x1="{425-110}" y1="138" x2="{425+110}" y2="138" stroke="url(#bgrad)" stroke-width="1.5" opacity="0.7"/>')
    # 4 pills
    pills = ["Indonesia", "Full-Stack Development", "Coding with Music", "Jetpack Compose \u2022 React \u2022 FastAPI"]
    colors = [CYAN2, MAGENTA, PURPLE, CYAN]
    sizes  = [11, 11, 11, 10.5]
    gap, py, ph = 12, 156, 26
    total = sum(pill(p, 0, 0, ph, colors[i], sizes[i])[1] + gap for i, p in enumerate(pills)) - gap
    px = (850 - total) / 2
    for i, p in enumerate(pills):
        g, wd = pill(p, px, py, ph, colors[i], sizes[i], padx=15)
        w.append(g)
        px += wd + gap
    w.append('</svg>')
    open(os.path.join(ASSETS, "banner.svg"), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 2. status.svg
# =====================================================================
H, ARIA = 96, "dev profile status"
def status():
    H, ARIA = 96, "dev profile status"
    w = []
    w.append(head(H, ARIA))
    w.append('<defs><linearGradient id="sgrad" x1="0" y1="0" x2="1" y2="0">'
             '<stop offset="0" stop-color="#00F0FF"/><stop offset="1" stop-color="#38BDF8"/>'
             '</linearGradient></defs>')
    w.append(rrect(12, 8, 826, 80, 10, SURFACE, None, None, "sgrad", "0.9"))
    # prompt line
    w.append(f'<text x="28" y="34" font-family="{MONO}" font-size="13.5" fill="{TEXT}">'
             '<tspan fill="#00F0FF" font-weight="600">$ </tspan>'
             '<tspan fill="#F8FAFC">npx dev-profile --status: </tspan>'
             '<tspan fill="#38BDF8">"Building high-performance web &amp; mobile applications"</tspan>'
             '<tspan class="cursor" fill="#00F0FF" font-weight="700"> _</tspan></text>')
    # pills
    tags = ["React", "Next.js", "Node.js", "Python", "FastAPI", "Kotlin", "Android"]
    colors = [CYAN, MAGENTA, PURPLE, CYAN2, MAGENTA, PURPLE, CYAN]
    gap, py, ph, size = 8, 52, 22, 10
    px = 28
    for i, t in enumerate(tags):
        g, wd = pill(t, px, py, ph, colors[i], size, padx=12, fill="#0F1522", textcolor="#C9D6EA", sw=1)
        w.append(g)
        px += wd + gap
    w.append('</svg>')
    open(os.path.join(ASSETS, "status.svg"), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 3. social buttons
# =====================================================================
def buttons():
    spec = [
        ("btn-linkedin.svg",   "LINKEDIN",   "linkedin",  "https://www.linkedin.com/in/m-novryanda-reza/", CYAN2),
        ("btn-instagram.svg",  "INSTAGRAM",  "instagram", "https://instagram.com/eja_reza5", MAGENTA),
        ("btn-facebook.svg",   "FACEBOOK",   "facebook",  "https://facebook.com/novryanda.reza.7", PURPLE),
        ("btn-email.svg",      "EMAIL",      "gmail",     "mailto:novryandareza0@gmail.com", CYAN),
        ("btn-github.svg",     "GITHUB",     "github",    "https://github.com/novryanda", "#A78BFA"),
    ]
    for fname, label, ico, href, color in spec:
        w = []
        w.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 150 46" width="150" height="46" role="img" aria-label="{label}">')
        w.append(rrect(1, 1, 148, 44, 10, SURFACE, color, 1.4))
        w.append(icon(ico, 15, 14, 18, color))
        w.append(txt(44, 29, label, 11.5, TEXT, "start", "600", "1.5", MONO))
        w.append('</svg>')
        open(os.path.join(ASSETS, fname), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 4. about-terminal.svg
# =====================================================================
H, ARIA = 252, "about novryanda terminal"
def about_terminal():
    H, ARIA = 252, "about novryanda terminal"
    w = []
    w.append(head(H, ARIA))
    w.append(rrect(12, 10, 826, 232, 12, SURFACE, "#1E293B", 1.3))
    # title bar
    w.append(f'<path d="M24,10 h802 a12,12 0 0 1 12,12 v14 h-826 v-14 a12,12 0 0 1 12,-12 z" fill="#161D2E"/>')
    w.append(f'<line x1="12" y1="44" x2="838" y2="44" stroke="#1E293B" stroke-width="1"/>')
    w.append('<circle cx="32" cy="27" r="5" fill="#FF5F56"/><circle cx="54" cy="27" r="5" fill="#FFBD2E"/><circle cx="76" cy="27" r="5" fill="#27C93F"/>')
    w.append(txt(425, 31, "novryanda.sh", 11.5, MUTED, "middle", "400", "1", MONO))
    # body
    y = 82
    w.append(f'<text x="26" y="{y}" font-family="{MONO}" font-size="13.5" fill="{TEXT}"><tspan fill="{CYAN}" font-weight="600">$ </tspan><tspan fill="{TEXT}">cat info.md</tspan></text>')
    y += 32
    rows = [
        ("Role",      "Web & Mobile Application Developer"),
        ("Location",  "Indonesia"),
        ("Currently", "Jetpack Compose, Next.js, Kotlin & FastAPI"),
        ("Exploring", "Machine Learning & Data Analysis"),
        ("Fun Fact",  "I code better with music!"),
    ]
    for k, v in rows:
        w.append(f'<text x="26" y="{y}" font-family="{MONO}" font-size="13.5" fill="{CYAN2}">{k}</text>')
        w.append(f'<text x="114" y="{y}" font-family="{MONO}" font-size="13.5" fill="{MUTED}" text-anchor="end">:</text>')
        w.append(f'<text x="132" y="{y}" font-family="{MONO}" font-size="13.5" fill="{TEXT}">{esc(v)}</text>')
        y += 30
    w.append('</svg>')
    open(os.path.join(ASSETS, "about-terminal.svg"), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 5. tech-stack.svg  (bento 4 columns)
# =====================================================================
H, ARIA = 306, "tech stack"
def tech_stack():
    H, ARIA = 306, "tech stack"
    w = []
    w.append(head(H, ARIA))
    w.append('<defs><linearGradient id="tg" x1="0" y1="0" x2="1" y2="1">'
             '<stop offset="0" stop-color="#00F0FF" stop-opacity="0.85"/>'
             '<stop offset="0.5" stop-color="#7C3AED" stop-opacity="0.55"/>'
             '<stop offset="1" stop-color="#EC4899" stop-opacity="0.85"/>'
             '</linearGradient></defs>')
    w.append(txt(425, 26, "TECH STACK", 12.5, CYAN, "middle", "600", "4", MONO))
    w.append(txt(425, 40, "// frontend \u2022 backend \u2022 mobile & tools \u2022 devops & ai", 9.5, MUTED, "middle", "400", "2", MONO))

    cards = [
        ("FRONTEND", CYAN, [("html5","HTML5","#FF6B35"),("css3","CSS3","#38BDF8"),("javascript","JavaScript","#F7DF1E"),
                            ("typescript","TypeScript","#3B9BFF"),("react","React","#61DAFB"),("nextdotjs","Next.js","#F8FAFC"),
                            ("tailwindcss","Tailwind CSS","#38BDF8")]),
        ("BACKEND", MAGENTA, [("nodedotjs","Node.js","#22C55E"),("express","Express","#94A3B8"),("python","Python","#FFD43B"),
                              ("fastapi","FastAPI","#10B981"),("firebase","Firebase","#FFA000"),("postgresql","PostgreSQL","#4CC9F0")]),
        ("MOBILE & TOOLS", PURPLE, [("android","Android","#3DDC84"),("kotlin","Kotlin","#A78BFA"),("openjdk","Java","#F97316"),
                                    ("git","Git","#F05032"),("docker","Docker","#22D3EE"),("visualstudiocode","VS Code","#38BDF8")]),
        ("DEVOPS & AI", CYAN2, [("cloudflare","Cloudflare","#F38020"),("tailscale","Tailscale","#A78BFA"),("dokploy","Dokploy","#60A5FA"),
                                ("githubactions","GitHub|Actions","#8B5CF6"),("openai","OpenAI","#10A37F"),("langchain","LangChain","#2DD4BF")]),
    ]
    cw, gap, cy0, ch = 195, 14, 52, 240
    cx = 14
    for title, accent, items in cards:
        w.append(rrect(cx, cy0, cw, ch, 14, SURFACE, None, 1.3, "tg"))
        w.append(txt(cx + cw/2, cy0 + 30, title, 11, accent, "middle", "600", "2.5", MONO))
        w.append(f'<line x1="{cx+cw/2-20}" y1="{cy0+38}" x2="{cx+cw/2+20}" y2="{cy0+38}" stroke="{accent}" stroke-width="1.6" opacity="0.9"/>')
        cols = 3
        cell_w = cw / 3
        icon_size = 22
        row_y0 = cy0 + 62
        row_h = 62
        for i, item in enumerate(items):
            slug, label, color = item[0], item[1], item[2]
            r, c = divmod(i, 3)
            icx = cx + cell_w * c + cell_w/2
            iy = row_y0 + r * row_h
            w.append(icon(slug, icx - icon_size/2, iy, icon_size, color))
            if "|" in label:
                l1, l2 = label.split("|")
                w.append(txt(icx, iy + icon_size + 12, l1, 9, "#9FB0C8", "middle", "400", "0", MONO))
                w.append(txt(icx, iy + icon_size + 23, l2, 9, "#9FB0C8", "middle", "400", "0", MONO))
            else:
                w.append(txt(icx, iy + icon_size + 14, label, 9, "#9FB0C8", "middle", "400", "0", MONO))
        cx += cw + gap
    w.append('</svg>')
    open(os.path.join(ASSETS, "tech-stack.svg"), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 6. now-playing.svg
# =====================================================================
H, ARIA = 68, "currently playing"
def now_playing():
    H, ARIA = 68, "currently playing"
    w = []
    w.append(head(H, ARIA))
    w.append('<defs><linearGradient id="ng" x1="0" y1="0" x2="1" y2="0">'
             '<stop offset="0" stop-color="#00F0FF"/><stop offset="1" stop-color="#EC4899"/>'
             '</linearGradient></defs>')
    w.append(rrect(12, 8, 826, 52, 10, SURFACE, None, 1.3, "ng"))
    # music note (lucide-style)
    w.append(f'<g transform="translate(30,22)" fill="none" stroke="{CYAN}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></g>')
    w.append(f'<text x="58" y="40" font-family="{MONO}" font-size="12.5" fill="{TEXT}">'
             '<tspan fill="#EC4899" font-weight="600">Currently Playing: </tspan>'
             '<tspan fill="#F8FAFC">Synthwave &amp; Lo-Fi Beats \u2022 Active Coding Session</tspan></text>')
    # equalizer
    bx = 758
    heights = [26, 38, 30, 40, 24]
    delays = ["0s", "0.18s", "0.36s", "0.1s", "0.28s"]
    colors = [CYAN, MAGENTA, PURPLE, CYAN2, MAGENTA]
    for i, (hgt, dly, col) in enumerate(zip(heights, delays, colors)):
        w.append(f'<rect class="eq" x="{bx + i*16}" y="{60 - hgt}" width="9" height="{hgt}" rx="2" fill="{col}" '
                 f'opacity="0.9" style="animation-delay:{dly}"/>')
    w.append('</svg>')
    open(os.path.join(ASSETS, "now-playing.svg"), "w", encoding="utf-8").write("\n".join(w))

# =====================================================================
# 7. footer.svg
# =====================================================================
H, ARIA = 46, "footer"
def footer():
    H, ARIA = 46, "footer"
    w = []
    w.append(head(H, ARIA))
    w.append('<defs><linearGradient id="fg" x1="0" y1="0" x2="1" y2="0">'
             '<stop offset="0" stop-color="#00F0FF" stop-opacity="0.0"/>'
             '<stop offset="0.22" stop-color="#00F0FF" stop-opacity="0.6"/>'
             '<stop offset="0.5" stop-color="#EC4899" stop-opacity="0.95"/>'
             '<stop offset="0.78" stop-color="#00F0FF" stop-opacity="0.6"/>'
             '<stop offset="1" stop-color="#00F0FF" stop-opacity="0.0"/>'
             '</linearGradient></defs>')
    w.append(f'<line x1="24" y1="23" x2="150" y2="23" stroke="#EC4899" stroke-width="1.8" opacity="0.55"/>')
    w.append(f'<line x1="700" y1="23" x2="826" y2="23" stroke="#EC4899" stroke-width="1.8" opacity="0.55"/>')
    w.append(f'<line x1="24" y1="18" x2="24" y2="28" stroke="{CYAN}" stroke-width="1.5" opacity="0.8"/>')
    w.append(f'<line x1="826" y1="18" x2="826" y2="28" stroke="{CYAN}" stroke-width="1.5" opacity="0.8"/>')
    w.append('<polygon points="150,19 154,23 150,27 146,23" fill="#EC4899" opacity="0.95"/>')
    w.append('<polygon points="700,19 704,23 700,27 696,23" fill="#EC4899" opacity="0.95"/>')
    w.append(txt(425, 27, "// < TERMINAL DISCONNECTED > KEEP CODING, KEEP EXPLORING", 11, "#64748B", "middle", "400", "2", MONO))
    w.append('</svg>')
    open(os.path.join(ASSETS, "footer.svg"), "w", encoding="utf-8").write("\n".join(w))

if __name__ == "__main__":
    banner()
    status()
    buttons()
    about_terminal()
    tech_stack()
    now_playing()
    footer()
    print("generated", len(os.listdir(ASSETS)), "files in", ASSETS)
