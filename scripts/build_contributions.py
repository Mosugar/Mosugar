#!/usr/bin/env python3
"""Draws the contribution graph as a dot grid (the README signature), in dark, light and mobile versions.

Run by .github/workflows/contributions.yml every few hours; the SVGs are pushed to the `output` branch.
Local run: GITHUB_TOKEN=$(gh auth token) GH_LOGIN=Mosugar python3 scripts/build_contributions.py dist
"""

import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_assets import THEMES, esc, svg  # noqa: E402

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
EMPTY = {"dark": "#221A3D", "light": "#E9E2FB"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if "errors" in payload:
        sys.exit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def color(theme_name, level):
    """More activity = brighter dot on dark, deeper dot on light."""
    if level == 0:
        return EMPTY[theme_name]
    dots = THEMES[theme_name]["dots"]
    return dots[level - 1] if theme_name == "dark" else dots[4 - level]


def graph(theme_name, calendar, weeks_shown, cell, size):
    t = THEMES[theme_name]
    weeks = calendar["weeks"][-weeks_shown:]
    left, top = 8, round(size * 3.6)
    w = left * 2 + len(weeks) * cell
    h = top + 7 * cell + round(size * 2.4)
    body = []

    total = calendar["totalContributions"]
    body.append(f'<text x="{left}" y="{round(size * 1.3)}" font-size="{size}" font-weight="700" fill="{t["text"]}">'
                f'{total:,} contributions <tspan fill="{t["muted"]}" font-weight="400">in the last year</tspan></text>')

    # Month labels above the first week of each month.
    last_month = None
    for i, week in enumerate(weeks):
        month = date.fromisoformat(week["contributionDays"][0]["date"]).month
        if month != last_month and i < len(weeks) - 2:
            body.append(f'<text x="{left + i * cell}" y="{top - size * 0.7:.0f}" font-size="{size * 0.72:.0f}" fill="{t["muted"]}">{MONTHS[month - 1]}</text>')
            last_month = month

    radius = [cell * f for f in (0.16, 0.26, 0.32, 0.38, 0.44)]
    for i, week in enumerate(weeks):
        for day in week["contributionDays"]:
            weekday = (date.fromisoformat(day["date"]).weekday() + 1) % 7  # Sunday first, like GitHub
            level = LEVELS.index(day["contributionLevel"])
            cx, cy = left + i * cell + cell / 2, top + weekday * cell + cell / 2
            label = f'{day["contributionCount"]} on {day["date"]}'
            body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius[level]:.1f}" fill="{color(theme_name, level)}"><title>{label}</title></circle>')

    # Legend: Less ● ● ● ● ● More
    ly = top + 7 * cell + size * 1.5
    lx = w - left - 5 * cell - size * 5.2
    body.append(f'<text x="{lx:.0f}" y="{ly + size * 0.3:.0f}" font-size="{size * 0.72:.0f}" text-anchor="end" fill="{t["muted"]}">Less</text>')
    for level in range(5):
        body.append(f'<circle cx="{lx + size * 0.6 + level * cell + cell / 2:.1f}" cy="{ly:.0f}" r="{radius[level]:.1f}" fill="{color(theme_name, level)}"/>')
    body.append(f'<text x="{lx + size * 1.2 + 5 * cell:.0f}" y="{ly + size * 0.3:.0f}" font-size="{size * 0.72:.0f}" fill="{t["muted"]}">More</text>')

    return svg(w, h, "".join(body), f"{total:,} contributions in the last year")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    calendar = fetch(os.environ.get("GH_LOGIN", "Mosugar"), os.environ["GITHUB_TOKEN"])
    for name in THEMES:
        (out / f"contributions-{name}.svg").write_text(graph(name, calendar, 53, 22, 26))
        # Phones: the last 26 weeks with bigger dots and text.
        (out / f"contributions-mobile-{name}.svg").write_text(graph(name, calendar, 26, 22, 24))
    print(f"{calendar['totalContributions']} contributions, {len(calendar['weeks'])} weeks -> {out}")


if __name__ == "__main__":
    main()
