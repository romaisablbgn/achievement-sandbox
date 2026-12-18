import os
import shutil
from datetime import date, datetime, timedelta, timezone
import requests
import pandas as pd
import matplotlib.pyplot as plt

URL = "https://api.github.com/search/repositories?q=stars:%3E10000&sort=stars&order=desc&per_page=100"
HEADERS = {"Accept": "application/vnd.github+json"}
ARCHIVE_DIR = "archive"
ARCHIVE_RETENTION = timedelta(weeks=10)
if os.getenv("GITHUB_TOKEN"):
    HEADERS["Authorization"] = f"Bearer {os.getenv('GITHUB_TOKEN')}"

def fetch_top_100():
    resp = requests.get(URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    items = resp.json()["items"]

    records = []
    for rank, repo in enumerate(items, start=1):
        records.append({
            "rank": rank,
            "name": repo["full_name"],
            "url": repo["html_url"],
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "language": repo["language"] or "Markdown / Docs",
            "license": repo["license"]["spdx_id"] if repo["license"] else "None",
            "topics_count": len(repo.get("topics", [])),
            "has_homepage": bool(repo.get("homepage")),
            "description": (repo["description"] or "").replace("|", "-"),
        })
    return pd.DataFrame(records)

def generate_chart(df):
    os.makedirs("images", exist_ok=True)
    lang_counts = df["language"].value_counts().head(10).sort_values()

    plt.figure(figsize=(9, 5))
    bars = plt.barh(
        lang_counts.index,
        lang_counts.values,
        color="#F48FB1",
        edgecolor="#EC407A",
        linewidth=0.8,
    )
    plt.title("Top 10 Languages Among GitHub's 100 Most-Starred Repos", fontsize=13, fontweight="bold")
    plt.xlabel("Number of Repositories")
    plt.grid(axis="x", linestyle="--", alpha=0.4)
    for bar in bars:
        plt.text(
            bar.get_width() + 0.3,
            bar.get_y() + bar.get_height() / 2,
            f"{int(bar.get_width())}",
            va="center",
            fontsize=10,
        )
    plt.tight_layout()
    plt.savefig("images/language_breakdown.png", dpi=150)
    plt.close()


def archive_snapshot(snapshot_date):
    snapshot_dir = os.path.join(ARCHIVE_DIR, snapshot_date.isoformat())
    os.makedirs(snapshot_dir, exist_ok=True)
    shutil.copy2("data/top_100_repos.csv", os.path.join(snapshot_dir, "top_100_repos.csv"))
    shutil.copy2("images/language_breakdown.png", os.path.join(snapshot_dir, "language_breakdown.png"))


def prune_archives(today):
    cutoff = today - ARCHIVE_RETENTION
    if not os.path.isdir(ARCHIVE_DIR):
        return

    for entry in os.listdir(ARCHIVE_DIR):
        snapshot_dir = os.path.join(ARCHIVE_DIR, entry)
        if not os.path.isdir(snapshot_dir):
            continue
        try:
            snapshot_date = date.fromisoformat(entry)
        except ValueError:
            continue
        if snapshot_date >= cutoff:
            continue

        for filename in ("top_100_repos.csv", "language_breakdown.png"):
            file_path = os.path.join(snapshot_dir, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
        if not os.listdir(snapshot_dir):
            os.rmdir(snapshot_dir)


def generate_language_trend(today):
    cutoff = today - ARCHIVE_RETENTION
    snapshots = []
    for entry in sorted(os.listdir(ARCHIVE_DIR)) if os.path.isdir(ARCHIVE_DIR) else []:
        snapshot_dir = os.path.join(ARCHIVE_DIR, entry)
        if not os.path.isdir(snapshot_dir):
            continue
        try:
            snapshot_date = date.fromisoformat(entry)
        except ValueError:
            continue
        csv_path = os.path.join(snapshot_dir, "top_100_repos.csv")
        if snapshot_date >= cutoff and os.path.isfile(csv_path):
            snapshot = pd.read_csv(csv_path)
            snapshot["snapshot_date"] = snapshot_date
            snapshots.append(snapshot)

    os.makedirs("images", exist_ok=True)
    if not snapshots:
        return

    history = pd.concat(snapshots, ignore_index=True)
    counts = history.groupby(["snapshot_date", "language"]).size().unstack(fill_value=0)
    top_languages = counts.sum().sort_values(ascending=False).head(10).index
    trend = counts.reindex(columns=top_languages, fill_value=0).sort_index()

    plt.figure(figsize=(11, 6))
    for language in trend.columns:
        plt.plot(trend.index.astype(str), trend[language], marker="o", label=language)
    plt.title("Top 10 Languages in GitHub's Top 100: 10-Week Trend", fontweight="bold")
    plt.xlabel("Snapshot Date (UTC)")
    plt.ylabel("Repositories in Top 100")
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.legend(title="Language", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig("images/language_trend_10_weeks.png", dpi=150, bbox_inches="tight")
    plt.close()


def update_readme(df):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    top_lang = df["language"].value_counts().idxmax()
    top_lang_pct = df["language"].value_counts().max()
    with_topics = (df["topics_count"] > 0).sum()
    with_homepage = df["has_homepage"].sum()
    median_stars = int(df["stars"].median())

    top100_rows = []
    for _, row in df.head(100).iterrows():
        top100_rows.append(
            f"| {row['rank']} | [{row['name']}]({row['url']}) | {row['stars']:,} | {row['language']} | {row['topics_count']} |"
        )
    table_md = "\n".join(top100_rows)

    readme = f"""# GitHub Top 100 Repositories

An automated Python data analysis tracking the **Top 100 most-starred repositories on GitHub** updated weekly via GitHub Actions to observe patterns in programming languages, repository SEO, and open-source growth.

*Last automatically updated: **{now}***

---

## SEO & Trend Insights
* **Most Dominant Category:** **{top_lang}** ({top_lang_pct}% of the Top 100 driven by curated lists, roadmaps, and educational guides).
* **Median Star Count:** **{median_stars:,} stars** across the Top 100.
* **Discoverability (Topics):** **{with_topics}%** of top repositories use searchable repository topics.
* **External Documentation / Demos:** **{with_homepage}%** link to an external website, docs site, or live demo in their About section.

![Language Breakdown](images/language_breakdown.png)

### Programming Language Trend (Last 10 Weeks)

The chart below compares how often each of the 10 most represented languages appears in the weekly Top 100 snapshots.

![10-Week Language Trend](images/language_trend_10_weeks.png)

---

## Top 100 Most-Starred Repositories

| Rank | Repository | Stars | Primary Language | Topics Used |
|---:|---|---:|---|---:|
{table_md}

*(Full dataset available for download [`data/top_100_repos.csv`](data/top_100_repos.csv)).*

Weekly CSV and language-chart snapshots are stored in `archive/YYYY-MM-DD/`. Snapshots older than 10 weeks are automatically removed.

---

## How It Works
1. **`scripts/analyze_top100.py`** queries the GitHub REST API, cleans metadata with `pandas`, and plots visual summaries with `matplotlib`.
2. The script archives each weekly CSV and language chart, updates the 10-week language trend, and removes snapshots older than 10 weeks.
3. **`.github/workflows/update_stats.yml`** runs every Monday at 00:00 UTC and commits fresh data, charts, archives, and README metrics automatically.

---

## Contributing
Have an idea to improve the analysis, add new metrics, or enhance the visualizations? Contributions are very much welcome.

1. **Fork** this repository.
2. Create a feature branch (`git checkout -b feature/your-idea`).
3. Commit your changes (`git commit -m "feat: add your idea"`).
4. Push to your branch and open a **Pull Request**.
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)

if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    os.makedirs("data", exist_ok=True)
    df = fetch_top_100()
    df.to_csv("data/top_100_repos.csv", index=False)
    generate_chart(df)
    archive_snapshot(today)
    prune_archives(today)
    generate_language_trend(today)
    update_readme(df)
    print("Successfully updated Top 100 GitHub insights!")