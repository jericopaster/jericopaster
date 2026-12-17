"""Generate live GitHub stat cards from the GitHub GraphQL API.

Usage (repo root):  GITHUB_TOKEN=... python scripts/generate_stats.py [username]
Writes assets/generated/{stats,streak,languages,activity}.svg.
Standard library only, so it runs on a bare GitHub Actions runner.
Only public data is shown: public repos, public stars, contribution calendar.
"""
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request
from xml.sax.saxutils import escape

USER = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GH_USER", "jericopaster")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "generated"
OUT.mkdir(parents=True, exist_ok=True)

SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Cascadia Code', Consolas, 'Courier New', monospace"
PURPLE, VIOLET, CYAN, INK, MUTED = "#a855f7", "#c084fc", "#22d3ee", "#e6edf3", "#9aa4bf"
W, H = 480, 210


def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]


MAIN_Q = """
query($login:String!){
  user(login:$login){
    createdAt
    followers{totalCount}
    contributionsCollection{ contributionYears totalCommitContributions }
    repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
      totalCount
      nodes{ stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } } }
    }
  }
}"""

YEAR_Q = """
query($login:String!, $from:DateTime!, $to:DateTime!){
  user(login:$login){ contributionsCollection(from:$from, to:$to){
    totalCommitContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } }
}"""


def card(body, title, height=H):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1a1236"/></linearGradient>
    <linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="14" fill="url(#bg)" stroke="url(#acc)" stroke-opacity="0.7" stroke-width="1.5"/>
  <text x="24" y="38" font-family="{SANS}" font-size="18" font-weight="700" fill="url(#acc)">{escape(title)}</text>
{body}
</svg>
"""


def fmt(n):
    return f"{n:,}"


def main():
    if not TOKEN:
        raise SystemExit("Set GITHUB_TOKEN")
    u = gql(MAIN_Q, {"login": USER})["user"]
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])

    # every contribution day across all years
    days = {}
    commits_all = 0
    for year in u["contributionsCollection"]["contributionYears"]:
        frm = f"{year}-01-01T00:00:00Z"
        to = f"{year}-12-31T23:59:59Z"
        cc = gql(YEAR_Q, {"login": USER, "from": frm, "to": to})["user"]["contributionsCollection"]
        commits_all += cc["totalCommitContributions"]
        for w in cc["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    today = dt.datetime.now(dt.timezone.utc).date()
    days = {k: v for k, v in days.items() if dt.date.fromisoformat(k) <= today}
    total_contrib = sum(days.values())

    # streaks
    ordered = sorted(days)
    longest = run = 0
    for k in ordered:
        run = run + 1 if days[k] > 0 else 0
        longest = max(longest, run)
    current = 0
    cursor = today
    if days.get(cursor.isoformat(), 0) == 0:  # today not done yet: count from yesterday
        cursor -= dt.timedelta(days=1)
    while days.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)

    # ---- stats card
    rows = [
        ("Total commits", fmt(commits_all), "M4 8 h5 M15 8 h5 M12 5 a3 3 0 1 1 0 6 a3 3 0 1 1 0 -6"),
        ("Public repositories", fmt(repos["totalCount"]), "M4 3 h12 v14 h-12 z M7 3 v14"),
        ("Stars received", fmt(stars), "M10 2 l2.4 5 5.6.8 -4 3.9 1 5.5 -5 -2.6 -5 2.6 1 -5.5 -4 -3.9 5.6 -.8 z"),
        ("Followers", fmt(u["followers"]["totalCount"]), "M10 9 a3.5 3.5 0 1 1 0 -7 a3.5 3.5 0 1 1 0 7 M3 18 c0 -5 14 -5 14 0"),
        ("Contributions (all time)", fmt(total_contrib), "M3 17 l5 -6 4 3 6 -9"),
    ]
    body = ""
    for i, (label, val, icon) in enumerate(rows):
        y = 64 + i * 28
        body += f"""  <g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.15 * i:.2f}s" dur="0.6s" fill="freeze"/>
    <path transform="translate(26,{y - 14}) scale(0.85)" d="{icon}" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="54" y="{y}" font-family="{SANS}" font-size="15" fill="{INK}">{label}</text>
    <text x="456" y="{y}" text-anchor="end" font-family="{MONO}" font-size="16" font-weight="700" fill="{CYAN}">{val}</text>
  </g>\n"""
    (OUT / "stats.svg").write_text(card(body, "GitHub Stats"), encoding="utf-8")

    # ---- streak card
    def col(x, big, label, sub, color):
        return f"""  <text x="{x}" y="112" text-anchor="middle" font-family="{SANS}" font-size="36" font-weight="800" fill="{color}">{big}</text>
  <text x="{x}" y="142" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="600" fill="{INK}">{label}</text>
  <text x="{x}" y="164" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}">{sub}</text>\n"""
    first = ordered[0] if ordered else today.isoformat()
    body = col(88, fmt(total_contrib), "Total contributions", f"since {first[:4]}", CYAN)
    body += f"""  <circle cx="240" cy="104" r="44" fill="none" stroke="{PURPLE}" stroke-opacity="0.25" stroke-width="6"/>
  <circle cx="240" cy="104" r="44" fill="none" stroke="url(#acc)" stroke-width="6" stroke-linecap="round" stroke-dasharray="276" stroke-dashoffset="276" transform="rotate(-90 240 104)">
    <animate attributeName="stroke-dashoffset" from="276" to="{276 - 276 * min(current, 30) / 30:.1f}" dur="1.4s" fill="freeze"/></circle>
  <text x="240" y="117" text-anchor="middle" font-family="{SANS}" font-size="34" font-weight="800" fill="{INK}">{current}</text>
  <text x="240" y="174" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="600" fill="{INK}">Current streak</text>
  <text x="240" y="194" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}">day{'s' if current != 1 else ''}</text>\n"""
    body += col(392, fmt(longest), "Longest streak", "days in a row", VIOLET)
    (OUT / "streak.svg").write_text(card(body, "Contribution Streak"), encoding="utf-8")

    # ---- languages card
    langs = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            langs.setdefault(nm, [0, e["node"]["color"] or "#8b949e"])
            langs[nm][0] += e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:8]
    tot = sum(v[0] for _, v in top) or 1
    bar = ""
    x = 24.0
    for name, (size, color) in top:
        w = 432 * size / tot
        bar += f'<rect x="{x:.2f}" y="56" width="{w:.2f}" height="12" fill="{color}"/>'
        x += w
    legend = ""
    for i, (name, (size, color)) in enumerate(top):
        cx = 24 + (i % 2) * 220
        cy = 96 + (i // 2) * 28
        legend += f"""  <g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{0.1 * i:.1f}s" dur="0.5s" fill="freeze"/>
    <circle cx="{cx + 6}" cy="{cy - 5}" r="6" fill="{color}"/>
    <text x="{cx + 20}" y="{cy}" font-family="{SANS}" font-size="14" fill="{INK}">{escape(name)}</text>
    <text x="{cx + 200}" y="{cy}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MUTED}">{100 * size / tot:.1f}%</text></g>\n"""
    body = f"""  <clipPath id="barclip"><rect x="24" y="56" width="0" height="12" rx="6"><animate attributeName="width" from="0" to="432" dur="1.2s" fill="freeze"/></rect></clipPath>
  <g clip-path="url(#barclip)">{bar}</g>\n{legend}"""
    (OUT / "languages.svg").write_text(card(body, "Most Used Languages"), encoding="utf-8")

    # ---- activity card: last 30 days
    span = [(today - dt.timedelta(days=29 - i)) for i in range(30)]
    vals = [days.get(d.isoformat(), 0) for d in span]
    peak = max(vals) or 1
    x0, x1, y0, y1 = 36, 456, 176, 64
    pts = [(x0 + (x1 - x0) * i / 29, y0 - (y0 - y1) * v / peak) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"{x0},{y0} " + line + f" {x1},{y0}"
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{CYAN}"/>' for (x, y), v in zip(pts, vals) if v)
    grid = "".join(f'<line x1="{x0}" x2="{x1}" y1="{y0 - (y0 - y1) * f:.1f}" y2="{y0 - (y0 - y1) * f:.1f}" stroke="#30363d" stroke-dasharray="3 4"/>' for f in (0, 0.5, 1))
    body = f"""  <defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PURPLE}" stop-opacity="0.5"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient></defs>
  {grid}
  <text x="{x0 - 8}" y="{y1 + 4}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{peak}</text>
  <text x="{x0 - 8}" y="{y0 + 4}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">0</text>
  <polygon points="{area}" fill="url(#fill)"/>
  <polyline points="{line}" fill="none" stroke="url(#acc)" stroke-width="2.5" stroke-linejoin="round" stroke-dasharray="1400" stroke-dashoffset="1400">
    <animate attributeName="stroke-dashoffset" from="1400" to="0" dur="2s" fill="freeze"/></polyline>
  {dots}
  <text x="{x0}" y="198" font-family="{SANS}" font-size="12" fill="{MUTED}">{span[0].strftime('%d %b')}</text>
  <text x="{x1}" y="198" text-anchor="end" font-family="{SANS}" font-size="12" fill="{MUTED}">{span[-1].strftime('%d %b %Y')} · {sum(vals)} contributions</text>\n"""
    (OUT / "activity.svg").write_text(card(body, "Contribution Activity · last 30 days"), encoding="utf-8")

    print(json.dumps({"commits": commits_all, "repos": repos["totalCount"], "stars": stars,
                      "followers": u["followers"]["totalCount"], "contributions": total_contrib,
                      "current_streak": current, "longest_streak": longest,
                      "languages": [n for n, _ in top], "last30": sum(vals)}))


if __name__ == "__main__":
    main()
