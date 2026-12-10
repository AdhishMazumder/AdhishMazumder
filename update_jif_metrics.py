
import json
import re
from pathlib import Path
from datetime import datetime, timezone

README_PATH = Path("README.md")
METRICS_PATH = Path("journal_metrics.json")

START_MARKER = "<!-- JIF_METRICS_START -->"
END_MARKER = "<!-- JIF_METRICS_END -->"


def calculate_metrics():
    data = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    publications = data["publications"]

    verified = [
        item for item in publications
        if item.get("jif") is not None
    ]

    values = [item["jif"] for item in verified]

    total = round(sum(values), 2)
    mean = round(total / len(values), 2) if values else 0
    coverage = len(verified)
    total_publications = len(publications)

    return {
        "total": total,
        "mean": mean,
        "verified": coverage,
        "publications": total_publications,
        "metric_year": data["metric_year"],
        "last_verified": data["last_verified"]
    }


def update_readme(metrics):
    total = metrics["total"]
    mean = metrics["mean"]
    verified = metrics["verified"]
    publications = metrics["publications"]
    year = metrics["metric_year"]

    section = f"""<!-- JIF_METRICS_START -->
<p align="center">
  <img src="https://img.shields.io/badge/Cumulative%20JIF-{total:.2f}-123B5D?style=for-the-badge" alt="Cumulative Journal Impact Factor">
  <img src="https://img.shields.io/badge/Mean%20JIF-{mean:.2f}-2685C5?style=for-the-badge" alt="Mean Journal Impact Factor">
  <img src="https://img.shields.io/badge/Verified%20Coverage-{verified}%2F{publications}-168B83?style=for-the-badge" alt="Verified JIF coverage">
  <img src="https://img.shields.io/badge/JIF%20Edition-{year}-9665C5?style=for-the-badge" alt="JIF edition">
</p>

<p align="center">
  <sub>
    Based on the latest available journal-level JIF values.
    Coverage: {verified} of {publications} publications.
    Last verified: {metrics["last_verified"]}.
  </sub>
</p>
<!-- JIF_METRICS_END -->"""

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
            "JIF markers not found in README.md. "
            "Add the JIF metrics markers first."
        )

    README_PATH.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    metrics = calculate_metrics()
    update_readme(metrics)

    print("Journal impact metrics updated.")
    print(json.dumps(metrics, indent=2))
