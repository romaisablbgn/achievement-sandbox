# GitHub Top 100 Repositories Insights

An automated Python data analysis tracking the **Top 100 most-starred repositories on GitHub** updated weekly via GitHub Actions to observe patterns in programming languages, repository SEO, and open-source growth.

*Last automatically updated: **2026-12-17 12:27 UTC***

---

## Key Takeaways (GitHub SEO & Trends)
* **Most Dominant Category:** **Python** (26% of the Top 100—driven heavily by curated lists, roadmaps, and educational guides).
* **Median Star Count:** **178,391 stars** across the Top 100.
* **Discoverability (Topics):** **88%** of top repositories use searchable repository topics.
* **External Documentation / Demos:** **73%** link to an external website, docs site, or live demo in their About section.

![Language Breakdown](images/language_breakdown.png)

---

## Current Top 10 Most-Starred Repositories

| Rank | Repository | Stars | Primary Language | Topics Used |
|---:|---|---:|---|---:|
| 1 | [codecrafters-io/build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) | 569,675 | Markdown | 6 |
| 2 | [sindresorhus/awesome](https://github.com/sindresorhus/awesome) | 554,032 | Markdown / Docs | 5 |
| 3 | [public-apis/public-apis](https://github.com/public-apis/public-apis) | 505,237 | Python | 13 |
| 4 | [morluto/rea](https://github.com/morluto/rea) | 502,397 | TypeScript | 20 |
| 5 | [freeCodeCamp/freeCodeCamp](https://github.com/freeCodeCamp/freeCodeCamp) | 460,321 | TypeScript | 15 |
| 6 | [EbookFoundation/free-programming-books](https://github.com/EbookFoundation/free-programming-books) | 403,915 | Python | 5 |
| 7 | [openclaw/openclaw](https://github.com/openclaw/openclaw) | 396,347 | TypeScript | 7 |
| 8 | [donnemartin/system-design-primer](https://github.com/donnemartin/system-design-primer) | 380,660 | Python | 13 |
| 9 | [nilbuild/developer-roadmap](https://github.com/nilbuild/developer-roadmap) | 373,970 | TypeScript | 18 |
| 10 | [jwasham/coding-interview-university](https://github.com/jwasham/coding-interview-university) | 365,823 | Markdown / Docs | 12 |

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
