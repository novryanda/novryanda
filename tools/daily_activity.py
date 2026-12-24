#!/usr/bin/env python3
"""Generate daily activity artifacts for the novryanda profile repo.

Writes daily/<YYYY-MM-DD>.md (activity log) and daily/<YYYY-MM-DD>.json
(profile snapshot) — pure stdlib, idempotent (no-op if today already logged).
Run daily via .github/workflows/daily-activity.yml so the contribution
graph stays active.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

DAILY = "daily"
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def api(path):
    req = urllib.request.Request("https://api.github.com" + path)
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "novryanda-daily-activity")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def main():
    os.makedirs(DAILY, exist_ok=True)
    now = datetime.now(timezone.utc)
    date = now.strftime("%Y-%m-%d")
    md = os.path.join(DAILY, f"{date}.md")
    if os.path.exists(md):
        print(f"already logged for {date} — no-op")
        return

    try:
        u = api("/users/novryanda")
        repos, followers = u.get("public_repos", 0), u.get("followers", 0)
    except Exception as e:
        print("api fallback:", e)
        repos, followers = 0, 0

    open(md, "w", encoding="utf-8").write(
        f"# Daily Activity — {date}\n\n"
        "## Log\n"
        "- Daily check-in: project maintenance, code, and tooling refreshes.\n\n"
        f"- Profile snapshot: {repos} public repositories, {followers} followers.\n"
    )
    snap = {"date": date, "repos": repos, "followers": followers,
            "generated_at": now.isoformat()}
    with open(os.path.join(DAILY, f"{date}.json"), "w", encoding="utf-8") as f:
        json.dump(snap, f, indent=2)
    print(f"wrote {md} + {date}.json")


if __name__ == "__main__":
    main()
