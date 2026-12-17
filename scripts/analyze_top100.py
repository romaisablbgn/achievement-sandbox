import os
from datetime import datetime, timezone
import requests
import pandas as pd
import matplotlib.pyplot as plt

URL = "https://api.github.com/search/repositories?q=stars:%3E10000&sort=stars&order=desc&per_page=100"
HEADERS = {"Accept": "application/vnd.github+json"}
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

def update_readme(df):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    top_lang = df["language"].value_counts().idxmax()
    top_lang_pct = df["language"].value_counts().max()
    with_topics = (df["topics_count"] > 0).sum()
    with_homepage = df["has_homepage"].sum()
    median_stars = int(df["stars"].median())

    top10_rows = []
    for _, row in df.head(10).iterrows():
        top10_rows.append(
            f"| {row['rank']} | [{row['name']}]({row['url']}) | {row['stars']:,} | {row['language']} | {row['topics_count']} |"
        )
    table_md = "\n".join(top10_rows)

    readme = f"""# GitHub Top 100 Repositories Insights

An automated Python data analysis tracking the **Top 100 most-starred repositories on GitHub** updated weekly via GitHub Actions to observe patterns in programming languages, repository SEO, and open-source growth.

*Last automatically updated: **{now}***

---

## Key Takeaways (GitHub SEO & Trends)
* **Most Dominant Category:** **{top_lang}** ({top_lang_pct}% of the Top 100—driven heavily by curated lists, roadmaps, and educational guides).
* **Median Star Count:** **{median_stars:,} stars** across the Top 100.
* **Discoverability (Topics):** **{with_topics}%** of top repositories use searchable repository topics.
* **External Documentation / Demos:** **{with_homepage}%** link to an external website, docs site, or live demo in their About section.

![Language Breakdown](images/language_breakdown.png)

---

## Current Top 10 Most-Starred Repositories

| Rank | Repository | Stars | Primary Language | Topics Used |
|---:|---|---:|---|---:|
{table_md}

*(Full dataset available in [`data/top_100_repos.csv`](data/top_100_repos.csv)).*

---

## How It Works
1. **`scripts/analyze_top100.py`** queries the GitHub REST API, cleans metadata with `pandas`, and plots visual summaries with `matplotlib`.
2. **`.github/workflows/update_stats.yml`** runs every Monday at 00:00 UTC and commits fresh CSV data, charts, and README metrics automatically.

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
    os.makedirs("data", exist_ok=True)
    df = fetch_top_100()
    df.to_csv("data/top_100_repos.csv", index=False)
    generate_chart(df)
    update_readme(df)
    print("Successfully updated Top 100 GitHub insights!")