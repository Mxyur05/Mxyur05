"""Refresh ?v=YYYYMMDDHHMM (IST) cache-busters on dynamic README SVGs."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import re

IST = timezone(timedelta(hours=5, minutes=30))
STAMP = datetime.now(IST).strftime("%Y%m%d%H%M")

PATTERN = re.compile(
    r'((?:https?://(?:github-readme-stats|github-stats-extended|github-readme-streak-stats|streak-stats|github-profile-trophy)[^"\'\s)#]+)'
    r'|(?:(?:\./|https?://raw\.githubusercontent\.com/Mxyur05/Mxyur05/[^/"\'\s)#]+/)?(?:mxyur05-terminal|github-contribution-grid-snake(?:-dark)?)\.svg(?:\?[^"\'\s)#]*)?))'
    r'(#[^"\'\s)]*)?'
)


def bump(match: re.Match) -> str:
    url = match.group(1)
    frag = match.group(2) or ""
    if re.search(r"([?&]|&amp;)v=\d+", url):
        url = re.sub(r"([?&]|&amp;)v=\d+", rf"\1v={STAMP}", url)
    elif "&amp;" in url and "?" in url:
        url = f"{url}&amp;v={STAMP}"
    else:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}v={STAMP}"
    return f"{url}{frag}"


def main() -> None:
    readme = Path("README.md")
    if not readme.exists():
        print("README.md not found; skipping.")
        return
    original = readme.read_text(encoding="utf-8")
    updated = PATTERN.sub(bump, original)
    if updated != original:
        readme.write_text(updated, encoding="utf-8", newline="\n")
        print(f"Updated README.md cache-busters to v={STAMP}")
    else:
        print(f"README.md cache-busters already at v={STAMP}")


if __name__ == "__main__":
    main()
