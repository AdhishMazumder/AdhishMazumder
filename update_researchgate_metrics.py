
import json
import re
from pathlib import Path

README_PATH = Path("README.md")
METRICS_PATH = Path("researchgate_metrics.json")

START_MARKER = "<!-- RESEARCHGATE_METRICS_START -->"
END_MARKER = "<!-- RESEARCHGATE_METRICS_END -->"


def create_badge(label, value, color):
    return (
        f'<img src="https://img.shields.io/badge/'
        f'{label}-{value}-{color}?style=for-the-badge" '
        f'alt="{label}: {value}">'
    )


def update_readme():
    data = json.loads(METRICS_PATH.read_text(encoding="utf-8"))

    badges = [
        create_badge("ResearchGate%20Citations",
                     data["total_citations"], "123B5D"),
        create_badge("h--index",
                     data["h_index"], "2685C5"),
        create_badge("Research%20Interest%20Score",
                     str(data["research_interest_score"]).replace(".", "%2E"),
                     "9665C5"),
        create_badge("Reads",
                     data["reads"], "168B83"),
        create_badge("Recommendations",
                     data["recommendations"], "D99A32")
    ]

    section = (
        START_MARKER + "\n"
        '<p align="center">\n  '
        + "\n  ".join(badges)
        + '\n</p>\n\n'
        '<p align="center">\n'
        '  <sub>Source: '
        f'<a href="{data["profile_url"]}">ResearchGate</a>'
        f' | Snapshot: {data["snapshot_date"]}'
        '</sub>\n'
        '</p>\n'
        + END_MARKER
    )

    readme = README_PATH.read_text(encoding="utf-8")

    pattern = (
        re.escape(START_MARKER)
        + r".*?"
        + re.escape(END_MARKER)
    )

    updated, count = re.subn(
        pattern,
        lambda _: section,
        readme,
        count=1,
        flags=re.DOTALL
    )

    if count != 1:
        raise RuntimeError(
            "ResearchGate markers not found in README.md"
        )

    README_PATH.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    update_readme()
    print("ResearchGate metrics updated successfully.")
