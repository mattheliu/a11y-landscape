"""Fetch public GitHub stats (stars, last commit, archived, topics, description) for entries with a GitHub repo_url
(or, failing that, whose homepage is a GitHub repository). A link into a folder of a repository is not used:
that entry is one part of a bigger project, and the whole project's stars would say nothing about it.

Writes fragments/github-stats.tsv: slug, repo, stars, last_commit, archived, topics, description, fetched.
`last_commit` is the date of the newest commit on the default branch (not the last push, which
also counts pushes to other branches). The page uses this file to size open-source tiles and
to show stars in each entry's details.

Needs the GitHub CLI (`gh`), logged in, or GH_TOKEN set (in CI, the workflow's own token);
only public repository metadata is read. Repositories are asked for 40 at a time through the
GraphQL API; any it cannot resolve (for example after a rename) are retried one by one
through the REST API, which follows renames.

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
BATCH = 40
FIELDS = """nameWithOwner stargazerCount isArchived description
  repositoryTopics(first: 20) { nodes { topic { name } } }
  defaultBranchRef { target { ... on Commit { committedDate } } }"""


def repo_of(url):
    m = re.match(r"https?://github\.com/([^/#?]+)/([^/#?]+)", url or "")
    if not m:
        return None
    return f"{m.group(1)}/{re.sub(r'[.]git$', '', m.group(2))}"


def stats_repo(it):
    """The repository whose stats an entry shows: its repo_url, else its homepage, if either is a
    repository's own address (not a folder or file inside it)."""
    for url in (it.get("repo_url"), it.get("homepage_url")):
        if re.fullmatch(r"https?://github\.com/[^/#?]+/[^/#?]+/?", url or ""):
            return repo_of(url)
    return None


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def from_graphql(node):
    target = (node.get("defaultBranchRef") or {}).get("target") or {}
    return {"repo": node["nameWithOwner"], "stars": node["stargazerCount"], "archived": node["isArchived"],
            "last_commit": (target.get("committedDate") or "")[:10],
            "topics": [n["topic"]["name"] for n in node["repositoryTopics"]["nodes"]],
            "description": node.get("description") or ""}


def batch_graphql(repos):
    """{repo: stats} for the repos GraphQL resolves; the rest are left out."""
    parts = []
    for i, repo in enumerate(repos):
        owner, name = repo.split("/", 1)
        parts.append(f"r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {FIELDS} }}")
    r = gh("api", "graphql", "-f", "query=query { " + "\n".join(parts) + " }")
    try:
        data = json.loads(r.stdout).get("data") or {}
    except ValueError:
        data = {}
    return {repo: from_graphql(data[f"r{i}"]) for i, repo in enumerate(repos) if data.get(f"r{i}")}


def one_rest(repo):
    r = gh("api", f"repos/{repo}", "--jq",
           "[.full_name, .stargazers_count, .archived, (.topics // []), (.description // \"\"), .default_branch] | @json")
    if r.returncode != 0:
        return None, r.stderr.strip()[:80]
    full, stars, archived, topics, desc, branch = json.loads(r.stdout)
    c = gh("api", f"repos/{full}/commits/{branch}", "--jq", ".commit.committer.date")
    return {"repo": full, "stars": stars, "archived": archived, "last_commit": c.stdout.strip()[:10],
            "topics": topics, "description": desc}, ""


def main():
    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    today = datetime.date.today().isoformat()
    wanted = []  # (slug, repo)
    for c in data["categories"]:
        for s in c["subcategories"]:
            for it in s["items"]:
                repo = stats_repo(it)
                if repo:
                    wanted.append((it["logo"][:-4], repo))
    repos = sorted({r for _, r in wanted})
    got = {}
    for i in range(0, len(repos), BATCH):
        got.update(batch_graphql(repos[i:i + BATCH]))
    missing = []
    for repo in repos:
        if repo not in got:
            stat, why = one_rest(repo)
            if stat:
                got[repo] = stat
            else:
                missing.append(f"{repo}\t{why}")
    rows = []
    for slug, repo in wanted:
        st = got.get(repo)
        if st:
            desc = " ".join(st["description"].split())
            rows.append(f"{slug}\t{st['repo']}\t{st['stars']}\t{st['last_commit']}\t{'yes' if st['archived'] else ''}\t"
                        f"{' '.join(st['topics'])}\t{desc}\t{today}")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("slug\trepo\tstars\tlast_commit\tarchived\ttopics\tdescription\tfetched\n")
        f.write("\n".join(sorted(rows)) + "\n")
    print(f"{len(rows)} repos -> {OUT}")
    for m in missing:
        print("missing:", m)
    sys.exit(1 if missing and not rows else 0)


if __name__ == "__main__":
    main()
