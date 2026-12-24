#!/usr/bin/env python3
"""
Fetch real GitHub data for `novryanda` and render assets/github-stats.svg
(stats + sparkline + top-languages donut + streak bar).
Stdlib only. Run:  python tools/gen_stats.py
Optional env: GITHUB_TOKEN (higher rate limits; provided by GitHub Actions).
"""
import json, os, sys, math, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone

USER = "novryanda"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "github-stats.svg")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

BG, SURFACE, PANEL = "#0D1117", "#121826", "#0E1420"
CYAN, CYAN2, MAGENTA, PURPLE = "#00F0FF", "#38BDF8", "#EC4899", "#7C3AED"
TEXT, MUTED, BORDER = "#F8FAFC", "#94A3B8", "#1E293B"
MONO = "'JetBrains Mono','Fira Code',ui-monospace,Consolas,monospace"
PALETTE = ["#00F0FF", "#EC4899", "#7C3AED", "#38BDF8", "#22D3EE", "#A78BFA", "#F472B6", "#FBBF24"]


def api(path):
    url = "https://api.github.com" + path
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "novryanda-profile-stats",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa
        print(f"WARN api {path}: {e}", file=sys.stderr)
        return None


def collect():
    user = api(f"/users/{USER}") or {}
    repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed") or []
    own = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    forks = sum(r.get("forks_count", 0) for r in own)
    n_repos = user.get("public_repos", len(repos))

    prs = api(f"/search/issues?q=author:{USER}+type:pr&per_page=1") or {}
    issues = api(f"/search/issues?q=author:{USER}+type:issue&per_page=1") or {}
    commits = api(f"/search/commits?q=author:{USER}&per_page=1") or {}

    # languages (bytes) across own repos
    langs = {}
    for r in own[:20]:
        d = api(f"/repos/{USER}/{r['name']}/languages") or {}
        for k, v in d.items():
            langs[k] = langs.get(k, 0) + v
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    tot = sum(v for _, v in top) or 1

    # public events -> last 14 days + 12 weekly buckets
    days = {}
    for page in range(1, 4):
        ev = api(f"/users/{USER}/events/public?per_page=100&page={page}")
        if not ev:
            break
        for e in ev:
            ts = e.get("created_at", "")[:10]
            if ts:
                days[ts] = days.get(ts, 0) + 1
        if len(ev) < 100:
            break

    today = datetime.now(timezone.utc).date()
    last14 = [(today - timedelta(days=i)).isoformat() for i in range(13, -1, -1)]
    daily = [days.get(d, 0) for d in last14]

    weeks = []
    for w in range(11, -1, -1):
        start = today - timedelta(days=today.weekday()) - timedelta(weeks=w)
        weeks.append(sum(days.get((start + timedelta(days=i)).isoformat(), 0) for i in range(7)))

    streak = 0
    d = today
    if not days.get(d.isoformat()):
        d = today - timedelta(days=1)
    while days.get(d.isoformat()):
        streak += 1
        d -= timedelta(days=1)

    return {
        "followers": user.get("followers", 0),
        "repos": n_repos,
        "stars": stars,
        "forks": forks,
        "prs": prs.get("total_count", 0),
        "issues": issues.get("total_count", 0),
        "commits": commits.get("total_count", 0),
        "langs": top,
        "lang_total": tot,
        "weeks": weeks,
        "daily": daily,
        "streak": streak,
    }


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(d):
    W, H = 850, 446
    o = []
    a = o.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub analytics for {USER}">')
    a(f'<defs>'
      f'<linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
      f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.45"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>'
      f'<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
      f'</defs>')
    a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    # header
    a(f'<text x="{W/2}" y="26" font-family="{MONO}" font-size="12.5" fill="{CYAN}" text-anchor="middle" font-weight="600" letter-spacing="4">GITHUB ANALYTICS</text>')
    a(f'<text x="{W/2}" y="40" font-family="{MONO}" font-size="9" fill="{MUTED}" text-anchor="middle" letter-spacing="2">// live data from GitHub API \u2022 refreshed daily</text>')

    # ---- left card ----
    lx, ly, lw, lh = 14, 52, 484, 336
    a(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="14" fill="{SURFACE}" stroke="url(#bd)" stroke-width="1.3"/>')
    boxes = [("STARS", d["stars"]), ("COMMITS", d["commits"]), ("PULL REQUESTS", d["prs"]),
             ("ISSUES", d["issues"]), ("REPOSITORIES", d["repos"])]
    bw, bh, gx, gy = 216, 62, 12, 12
    bx0, by0 = lx + 20, ly + 20
    for i, (label, val) in enumerate(boxes):
        r, c = divmod(i, 2)
        bx, by = bx0 + c * (bw + gx), by0 + r * (bh + gy)
        a(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="10" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')
        a(f'<text x="{bx+14}" y="{by+22}" font-family="{MONO}" font-size="9" fill="{MUTED}" letter-spacing="1.5">{label}</text>')
        a(f'<text x="{bx+14}" y="{by+49}" font-family="{MONO}" font-size="21" fill="{TEXT}" font-weight="600">{val}</text>')
    # sparkline panel
    sx, sy, sw_, sh = lx + 20, by0 + 3 * (bh + gy), lw - 40, 80
    a(f'<rect x="{sx}" y="{sy}" width="{sw_}" height="{sh}" rx="10" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>')
    a(f'<text x="{sx+14}" y="{sy+19}" font-family="{MONO}" font-size="8.5" fill="{MUTED}" letter-spacing="1.5">ACTIVITY \u2022 12 WEEKS</text>')
    weeks = d["weeks"] or [0]
    mx = max(weeks) or 1
    px0, px1 = sx + 16, sx + sw_ - 16
    py0, py1 = sy + 34, sy + sh - 12
    pts = []
    n = len(weeks)
    for i, v in enumerate(weeks):
        x = px0 + (px1 - px0) * (i / max(n - 1, 1))
        y = py1 - (py1 - py0) * (v / mx)
        pts.append((x, y))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a(f'<polygon points="{px0},{py1} {poly} {px1},{py1}" fill="url(#area)"/>')
    a(f'<polyline points="{poly}" fill="none" stroke="url(#line)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    a(f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="3.2" fill="{CYAN}"/>')

    # ---- right card : donut ----
    rx, ry, rw, rh = 514, 52, 322, 336
    a(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="14" fill="{SURFACE}" stroke="url(#bd)" stroke-width="1.3"/>')
    a(f'<text x="{rx + rw/2}" y="{ry+24}" font-family="{MONO}" font-size="10.5" fill="{CYAN}" text-anchor="middle" font-weight="600" letter-spacing="3">TOP LANGUAGES</text>')
    cx, cy, R, SW = rx + rw/2, ry + 128, 58, 16
    C = 2 * math.pi * R
    off = 0.0
    langs = d["langs"]
    tot = d["lang_total"] or 1
    a(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#1A2233" stroke-width="{SW}"/>')
    for i, (name, val) in enumerate(langs):
        frac = val / tot
        seg = max(frac * C - 2, 0.5)
        a(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{PALETTE[i % len(PALETTE)]}" '
          f'stroke-width="{SW}" stroke-dasharray="{seg:.2f} {C-seg:.2f}" stroke-dashoffset="{-off:.2f}" '
          f'transform="rotate(-90 {cx} {cy})"/>')
        off += frac * C
    if langs:
        tp = round(langs[0][1] / tot * 100)
        a(f'<text x="{cx}" y="{cy+3}" font-family="{MONO}" font-size="17" fill="{TEXT}" text-anchor="middle" font-weight="600">{tp}%</text>')
        a(f'<text x="{cx}" y="{cy+19}" font-family="{MONO}" font-size="8.5" fill="{MUTED}" text-anchor="middle">{esc(langs[0][0])}</text>')
    # legend 2 columns
    gy0 = ry + 236
    for i, (name, val) in enumerate(langs):
        r, c = divmod(i, 2)
        lx_ = rx + 20 + c * 152
        ly_ = gy0 + r * 24
        a(f'<circle cx="{lx_+4}" cy="{ly_-3}" r="3.4" fill="{PALETTE[i % len(PALETTE)]}"/>')
        a(f'<text x="{lx_+14}" y="{ly_}" font-family="{MONO}" font-size="9.5" fill="{TEXT}">{esc(name)}</text>')
        a(f'<text x="{lx_+140}" y="{ly_}" font-family="{MONO}" font-size="9.5" fill="{MUTED}" text-anchor="end">{round(val/tot*100)}%</text>')

    # ---- streak bar ----
    yb = 400
    a(f'<rect x="14" y="{yb}" width="822" height="34" rx="10" fill="{SURFACE}" stroke="url(#bd)" stroke-width="1.3"/>')
    a(f'<text x="28" y="{yb+21}" font-family="{MONO}" font-size="9" fill="{MUTED}" letter-spacing="1.5">LAST 14 DAYS</text>')
    daily = d["daily"] or [0]
    dmx = max(daily) or 1
    bw2, bgap = 36, 4
    bx = 120
    for v in daily:
        h = 10 + 14 * (v / dmx)
        a(f'<rect x="{bx}" y="{yb+30-h:.1f}" width="{bw2}" height="{h:.1f}" rx="2" '
          f'fill="{CYAN if v else "#33435E"}" opacity="0.95" stroke="#1A2233" stroke-width="0.5"/>')
        bx += bw2 + bgap
    a(f'<text x="822" y="{yb+21}" font-family="{MONO}" font-size="9.5" fill="{CYAN}" text-anchor="end">current streak: {d["streak"]}d</text>')

    a('</svg>')
    return "\n".join(o)


def main():
    d = collect()
    svg = render(d)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"wrote {OUT} ({len(svg)} bytes) -> stars={d['stars']} commits={d['commits']} prs={d['prs']} "
          f"issues={d['issues']} repos={d['repos']} langs={len(d['langs'])} streak={d['streak']}")


if __name__ == "__main__":
    main()
