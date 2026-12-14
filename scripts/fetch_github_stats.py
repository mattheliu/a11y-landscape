"""Fetch public GitHub stats (stars, last push, archived, topics, description) for entries with a GitHub repo_url.

Writes fragments/github-stats.tsv: slug, repo, stars, pushed_at, archived, topics, description, fetched.
The page uses it to size open-source tiles. Needs the GitHub CLI (`gh`), logged in;
only public repository metadata is read.

Usage: python3 -I scripts/fetch_github_stats.py
"""
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402

OUT = os.path.join(ROOT, "fragments", "github-stats.tsv")


def repo_of(url):
    m = re.match(r"https?://github\.com/([^/#?]+)/([^/#?]+)", url or "")
    if not m:
        return None
    return f"{m.group(1)}/{re.sub(r'[.]git$', '', m.group(2))}"


def main():
    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    today = datetime.date.today().isoformat()
    rows, missing = [], []
    for c in data["categories"]:
        for s in c["subcategories"]:
            for it in s["items"]:
                repo = repo_of(it.get("repo_url")) or repo_of(it.get("homepage_url"))
                if not repo:
                    continue
                slug = it["logo"][:-4]
                r = subprocess.run(["gh", "api", f"repos/{repo}", "--jq",
                                    "[.stargazers_count, .pushed_at, .archived, .full_name, (.topics // []), (.description // \"\")] | @json"],
                                   capture_output=True, text=True)
                if r.returncode != 0:
                    missing.append(f"{slug}\t{repo}\t{r.stderr.strip()[:80]}")
                    continue
                stars, pushed, archived, full, topics, desc = json.loads(r.stdout)
                desc = " ".join(desc.split())
                rows.append(f"{slug}\t{full}\t{stars}\t{(pushed or '')[:10]}\t{'yes' if archived else ''}\t"
                            f"{' '.join(topics)}\t{desc}\t{today}")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("slug\trepo\tstars\tpushed_at\tarchived\ttopics\tdescription\tfetched\n")
        f.write("\n".join(rows) + "\n")
    print(f"{len(rows)} repos -> {OUT}")
    for m in missing:
        print("missing:", m)


if __name__ == "__main__":
    main()
