
from scholarly import scholarly
from datetime import datetime, timezone
from pathlib import Path
import re
import html

SCHOLAR_ID = "gkdwT58AAAAJ"
README_PATH = Path("README.md")

START_MARKER = "<!-- SCHOLAR_METRICS_START -->"
END_MARKER = "<!-- SCHOLAR_METRICS_END -->"


def fetch_metrics():
    author = scholarly.search_author_id(SCHOLAR_ID)
    author = scholarly.fill(author)

    current_year = str(datetime.now(timezone.utc).year)
    citations = author.get("citedby", 0)
    h_index = author.get("hindex", 0)
    i10_index = author.get("i10index", 0)

    yearly_citations = author.get("cites_per_year", {})
    current_year_citations = yearly_citations.get(
        current_year,
        yearly_citations.get(int(current_year), 0)
    )

    return {
        "citations": citations,
        "h_index": h_index,
        "i10_index": i10_index,
        "year": current_year,
        "year_citations": current_year_citations,
        "updated": datetime.now(timezone.utc).strftime(
            "%d %B %Y, %H:%M UTC"
        )
    }


def create_badge(label, value, color):
    label = html.escape(str(label)).replace("-", "--")
    value = html.escape(str(value)).replace("-", "--")

    return (
        f'<img src="https://img.shields.io/badge/'
        f'{label}-{value}-{color}?style=for-the-badge" '
        f'alt="{html.escape(str(label))}: {html.escape(str(value))}">'
    )


def update_readme(metrics):
    year = metrics["year"]

    badges = [
        create_badge("Total Citations", metrics["citations"], "0A7E8C"),
        create_badge("h-index", metrics["h_index"], "2685C5"),
        create_badge("i10-index", metrics["i10_index"], "9665C5"),
        create_badge(
            f"{year} Citations",
            metrics["year_citations"],
            "168B83"
        )
    ]

    section = (
        f'{START_MARKER}\n'
        '<p align="center">\n  '
        + "\n  ".join(badges)
        + '\n</p>\n\n'
        '<p align="center">\n'
        '  <sub>Source: '
        '<a href="https://scholar.google.com/citations?user='
        + SCHOLAR_ID
        + '&hl=en">Google Scholar</a>'
        ' | Last updated: '
        + metrics["updated"]
        + '</sub>\n'
        '</p>\n'
        + END_MARKER
    )

    readme = README_PATH.read_text(encoding="utf-8")

    pattern = (
        re.escape(START_MARKER)
        + r".*?"
        + re.escape(END_MARKER)
    )

    updated_readme, count = re.subn(
        pattern,
        lambda _: section,
        readme,
        count=1,
        flags=re.DOTALL
    )

    if count != 1:
        raise RuntimeError(
            "Could not find the Scholar metrics markers in README.md"
        )

    README_PATH.write_text(updated_readme, encoding="utf-8")


if __name__ == "__main__":
    metrics = fetch_metrics()
    update_readme(metrics)

    print("Google Scholar metrics updated successfully.")
    print(metrics)
