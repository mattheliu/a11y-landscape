"""Check data.yml before it is built: required fields, allowed values, both languages, dates.

Prints one line per problem and exits 1 if there is any; CI runs it on every pull request.
Warnings (printed, not failing) cover things a person should look at but that are not wrong:
long descriptions, two entries with the same homepage or repository, new http:// homepages,
and, with --against, entries whose page id (#e-<logo slug>) is gone, which breaks links into the page.

Usage: python3 -I scripts/validate_data.py [data.yml] [--against <git ref, e.g. origin/main>]
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402
from make_atlas import CORNER, entry_names  # noqa: E402  the cornerstone criteria the page knows
from fetch_github_stats import repo_of, stats_repo  # noqa: E402
from textkit import CJK, MARK_CHARS, OWN, split_bilingual  # noqa: E402

KINDS = {"project", "product", "org", "standard", "law", "dataset", "event", "fund", "service", "program", "gap"}
STATUSES = {"active", "archived", "ending", "unknown", "open"}  # "open" is only for gaps
PROJECTS = {"open-source", "archived"}
REGION_RE = re.compile(r"global|[A-Z]{2}")
URL_RE = re.compile(r"https?://[^\s\"<>]+")
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]*\.svg")  # long slugs are cut at 60 characters, so may end in "-"
ITEM_KEYS = {"name", "homepage_url", "logo", "repo_url", "project", "description", "second_path", "extra"}
EXTRA_KEYS = {"summary_tags", "annotations", "specification"}
ANNOTATION_KEYS = {"kind", "region", "status", "source", "cornerstone", "review_by"}  # a misspelt review_by would be ignored
GAP_NAME_RE = re.compile(r"空位[:：]\s*\S.*?\s+Gap:\s*\S")  # as make_atlas.entry_names reads it
GAPS_CATEGORY = "缺口与空位 Gaps"
# homepages still on http:// because the site has no working https (checked 2026-12-27); any other
# http:// homepage gets a warning
HTTP_ONLY = {
    "http://www.npc.gov.cn/c2/c30834/202306/t20230628_430340.html",
    "http://www.linux-speakup.org/",
    "http://www.dmrjkj.com/",
    "http://www.blc.org.cn/",
    "http://www.shlst.com.cn/",
    "http://wza.isc.org.cn/",
    "http://www.yijiayi.org.cn/",
    "http://www.cappd.org.cn/",
}


def same_url(u):
    """Key for spotting two entries with the same link: scheme, www. and a trailing slash do not count."""
    return re.sub(r"^https?://(www\.)?", "", u.strip().lower()).rstrip("/")


def strings(x):
    """Every string in an entry, however deep."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def entries(data):
    for c in data["categories"]:
        for s in c["subcategories"]:
            for it in s["items"]:
                yield c, s, it


def page_ids(ref):
    """Entry name -> page id in data.yml at a git ref, or None if that file cannot be read."""
    try:
        blob = subprocess.run(["git", "-C", ROOT, "show", f"{ref}:data.yml"],
                              check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    with tempfile.NamedTemporaryFile("wb", suffix=".yml", delete=False) as f:
        f.write(blob)
    try:
        old = yamlio.load(f.name)
    finally:
        os.unlink(f.name)
    return {it.get("name"): "e-" + (it.get("logo") or "")[:-4] for _, _, it in entries(old)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("path", nargs="?", default=os.path.join(ROOT, "data.yml"))
    ap.add_argument("--against", metavar="REF", help="git ref to compare page ids with, e.g. origin/main")
    args = ap.parse_args()
    data = yamlio.load(args.path)
    errors, warnings = [], []
    paths = {f'{c["name"]} / {s["name"]}' for c in data["categories"] for s in c["subcategories"]}
    seen_names, seen_logos, seen_home, seen_repo = {}, {}, {}, {}
    for c, s, it in entries(data):
        gap_cat = c["name"] == GAPS_CATEGORY
        name = it.get("name") or "?"

        def err(msg, name=name):
            errors.append(f"{name}: {msg}")

        def warn(msg, name=name):
            warnings.append(f"{name}: {msg}")

        for k in it:
            if k not in ITEM_KEYS:
                err(f"unknown field `{k}`")
        if not it.get("name"):
            err("no name")
        if any(MARK_CHARS.search(t) for t in strings(it)):
            err("contains one of ⟦ ‖ ⟧, which the build uses to mark the Chinese and English halves of the page")
        own, en = entry_names(name, gap_cat)
        if gap_cat and not GAP_NAME_RE.match(name):
            err("a gap's name must be `空位：<Chinese> Gap: <English>`")
        elif own and not en:
            warn("no English name: the English page shows the name as it is; add the English after the last Chinese character")
        elif own and not gap_cat:
            m = OWN.search(own)
            missing = [w for w in re.findall(r"[A-Za-z0-9][\w./+-]*", own[:m.start()] if m else "") if w not in en]
            if missing:
                warn(f"English name {en!r} leaves out {' '.join(missing)}, which the Chinese name starts with")
        key = " ".join(name.lower().split())
        if key in seen_names:
            err(f"same name as {seen_names[key]!r}")
        seen_names[key] = name
        for f in ("homepage_url", "repo_url"):
            if f in it and not URL_RE.fullmatch(it[f] or ""):
                err(f"`{f}` is not an http(s) URL: {it[f]!r}")
        if "homepage_url" not in it:
            err("no homepage_url")
        home, repo = it.get("homepage_url") or "", it.get("repo_url") or ""
        # a gap links its strongest evidence, which may well be an entry's own page
        if home and not gap_cat:
            if same_url(home) in seen_home:
                warn(f"same homepage as {seen_home[same_url(home)]!r}: give each its own page if there is one")
            seen_home.setdefault(same_url(home), name)
        if home.startswith("http://") and home not in HTTP_ONLY:
            warn(f"homepage is http://; use https:// if the site serves it: {home}")
        if repo:
            if repo_of(repo) and not stats_repo({"repo_url": repo}):
                warn(f"repo_url points inside a repository: {repo}; a part of a bigger project gets no repo_url")
            if same_url(repo) in seen_repo:
                warn(f"same repo_url as {seen_repo[same_url(repo)]!r}: both show that repository's stars and last commit")
            seen_repo.setdefault(same_url(repo), name)
        logo = it.get("logo", "")
        if not SLUG_RE.fullmatch(logo):
            err(f"`logo` should be <slug>.svg in lowercase with hyphens: {logo!r}")
        elif logo in seen_logos:
            err(f"same logo slug as {seen_logos[logo]!r}")
        seen_logos[logo] = name
        if "project" in it and it["project"] not in PROJECTS:
            err(f"`project` must be one of {sorted(PROJECTS)}: {it['project']!r}")
        zh, en = split_bilingual(it.get("description", ""))
        if not en or not CJK.search(zh):
            err("description must be Chinese, then ` / `, then English")
        elif len(it["description"]) > 400 and not gap_cat:  # gaps carry their evidence, so run longer
            warn(f"description is {len(it['description'])} characters (aim for about 220)")
        for p in it.get("second_path") or []:
            if p not in paths:
                err(f"second_path {p!r} is not an existing 'category / subcategory'")
        extra = it.get("extra") or {}
        for k in extra:
            if k not in EXTRA_KEYS:
                err(f"unknown field `extra.{k}`")
        if not extra.get("summary_tags"):
            err("no extra.summary_tags")
        a = extra.get("annotations") or {}
        for k in a:
            if k not in ANNOTATION_KEYS:
                err(f"unknown field `annotations.{k}` (known: {', '.join(sorted(ANNOTATION_KEYS))})")
        if a.get("kind") not in KINDS:
            err(f"annotations.kind must be one of {sorted(KINDS)}: {a.get('kind')!r}")
        if a.get("status") not in STATUSES:
            err(f"annotations.status must be one of {sorted(STATUSES)}: {a.get('status')!r}")
        elif (a.get("status") == "open") != gap_cat:
            err("annotations.status `open` is for gaps only, and every gap is `open`")
        if gap_cat and not it.get("second_path"):
            err("a gap needs second_path: the subcategory where it is drawn")
        if "cornerstone" in a:
            if a["cornerstone"] not in CORNER:
                err(f"annotations.cornerstone must be one of {sorted(CORNER)}: {a['cornerstone']!r}")
            elif gap_cat:
                err("a gap cannot be a cornerstone")
            elif a.get("status") == "archived" or it.get("project") == "archived":
                warn("cornerstone on an ended entry: ended entries are drawn grey and never enlarged")
        if not REGION_RE.fullmatch(a.get("region") or ""):
            err(f"annotations.region must be `global` or a two-letter code: {a.get('region')!r}")
        if not URL_RE.fullmatch(a.get("source") or ""):
            err(f"annotations.source must be an http(s) URL: {a.get('source')!r}")
        if "review_by" in a:
            try:
                datetime.date.fromisoformat(a["review_by"])
            except (TypeError, ValueError):
                err(f"annotations.review_by must be a date like 2027-01-31: {a['review_by']!r}")

    compared = ""
    if args.against:
        before = page_ids(args.against)
        if before is None:
            compared = f"; no data.yml at {args.against} to compare page ids with"
        else:
            now_ids = {"e-" + (it.get("logo") or "")[:-4]: it.get("name") for _, _, it in entries(data)}
            name_now = {v: k for k, v in now_ids.items()}
            gone = 0
            for old_name, old_id in before.items():
                if old_id in now_ids:
                    continue
                gone += 1
                if old_name in name_now:
                    warnings.append(f"{old_name}: page id changed from #{old_id} to #{name_now[old_name]}; "
                                    "links to the old one stop working, so keep the old logo slug unless the change is needed")
                else:
                    warnings.append(f"{old_name}: removed (page id #{old_id}); links to it stop working")
            compared = f"; compared with {args.against}: {gone} page ids gone"
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"{len(seen_names)} entries checked: {len(errors)} errors, {len(warnings)} warnings{compared}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
