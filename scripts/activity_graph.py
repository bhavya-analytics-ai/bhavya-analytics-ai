"""Draws the contribution graph for the profile README from the GitHub API."""
import datetime as dt
import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "bhavya-analytics-ai")
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"u": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", body,
        {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-graph"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def draw(cal, dark):
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
             for w in cal["weeks"]]
    W, H, L, R, T, B = 880, 250, 44, 20, 54, 36
    bg, fg, dim, grid, line = (("#0d1117", "#e6edf3", "#7d8590", "#21262d", "#4F9EF7") if dark
                               else ("#ffffff", "#1f2328", "#59636e", "#e4e8ec", "#0969da"))
    top = max(max(v for _, v in weeks), 1)
    step = max(1, -(-top // 4))
    top = step * 4
    x = lambda i: L + i * (W - L - R) / (len(weeks) - 1)
    y = lambda v: H - B - v * (H - T - B) / top
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
           f'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">',
           f'<rect width="{W}" height="{H}" rx="8" fill="{bg}"/>',
           f'<text x="{L - 24}" y="30" font-size="15" font-weight="600" fill="{fg}">'
           f'{cal["totalContributions"]:,} contributions in the last year</text>']
    for k in range(5):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(k * step):.1f}" y2="{y(k * step):.1f}" stroke="{grid}"/>'
                   f'<text x="{L - 8}" y="{y(k * step) + 4:.1f}" font-size="11" text-anchor="end" fill="{dim}">{k * step}</text>')
    last = None
    for i, (d, _) in enumerate(weeks):
        m = dt.date.fromisoformat(d)
        if m.month != last and i < len(weeks) - 1:
            if last is not None:
                out.append(f'<text x="{x(i):.1f}" y="{H - 14}" font-size="11" fill="{dim}">{m:%b}</text>')
            last = m.month
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, (_, v) in enumerate(weeks))
    out.append(f'<polygon points="{L},{y(0):.1f} {pts} {W - R},{y(0):.1f}" fill="{line}" opacity="0.18"/>')
    out.append(f'<polyline points="{pts}" fill="none" stroke="{line}" stroke-width="2.2" stroke-linejoin="round"/></svg>')
    return "".join(out)


if __name__ == "__main__":
    calendar = fetch()
    os.makedirs("dist", exist_ok=True)
    for name, dark in (("activity-dark.svg", True), ("activity.svg", False)):
        with open(f"dist/{name}", "w") as f:
            f.write(draw(calendar, dark))
