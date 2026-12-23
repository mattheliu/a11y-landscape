"""Check data.yml before it is built: required fields, allowed values, both languages, dates.

Prints one line per problem and exits 1 if there is any; CI runs it on every pull request.
Warnings (printed, not failing) cover things a person should look at but that are not wrong.

Usage: python3 -I scripts/validate_data.py [data.yml]
"""
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402
from textkit import CJK, split_bilingual  # noqa: E402

KINDS = {"project", "product", "org", "standard", "law", "dataset", "event", "fund", "service", "program", "gap"}
STATUSES = {"active", "archived", "ending", "unknown", "open"}  # "open" is only for gaps
PROJECTS = {"open-source", "archived"}
REGION_RE = re.compile(r"global|[A-Z]{2}")
URL_RE = re.compile(r"https?://[^\s\"<>]+")
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]*\.svg")  # long slugs are cut at 60 characters, so may end in "-"
ITEM_KEYS = {"name", "homepage_url", "logo", "repo_url", "project", "description", "second_path", "extra"}
GAPS_CATEGORY = "缺口与空位 Gaps"


def main():
    data = yamlio.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data.yml"))
    errors, warnings = [], []
    paths = {f'{c["name"]} / {s["name"]}' for c in data["categories"] for s in c["subcategories"]}
    seen_names, seen_logos = {}, {}
    for c in data["categories"]:
        gap_cat = c["name"] == GAPS_CATEGORY
        for s in c["subcategories"]:
            for it in s["items"]:
                name = it.get("name") or "?"

                def err(msg, name=name):
                    errors.append(f"{name}: {msg}")

                for k in it:
                    if k not in ITEM_KEYS:
                        err(f"unknown field `{k}`")
                if not it.get("name"):
                    err("no name")
                key = " ".join(name.lower().split())
                if key in seen_names:
                    err(f"same name as {seen_names[key]!r}")
                seen_names[key] = name
                for f in ("homepage_url", "repo_url"):
                    if f in it and not URL_RE.fullmatch(it[f] or ""):
                        err(f"`{f}` is not an http(s) URL: {it[f]!r}")
                if "homepage_url" not in it:
                    err("no homepage_url")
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
                    warnings.append(f"{name}: description is {len(it['description'])} characters (aim for about 220)")
                for p in it.get("second_path") or []:
                    if p not in paths:
                        err(f"second_path {p!r} is not an existing 'category / subcategory'")
                extra = it.get("extra") or {}
                if not extra.get("summary_tags"):
                    err("no extra.summary_tags")
                a = extra.get("annotations") or {}
                if a.get("kind") not in KINDS:
                    err(f"annotations.kind must be one of {sorted(KINDS)}: {a.get('kind')!r}")
                if a.get("status") not in STATUSES:
                    err(f"annotations.status must be one of {sorted(STATUSES)}: {a.get('status')!r}")
                elif (a.get("status") == "open") != gap_cat:
                    err("annotations.status `open` is for gaps only, and every gap is `open`")
                if gap_cat and not it.get("second_path"):
                    err("a gap needs second_path: the subcategory where it is drawn")
                if not REGION_RE.fullmatch(a.get("region") or ""):
                    err(f"annotations.region must be `global` or a two-letter code: {a.get('region')!r}")
                if not URL_RE.fullmatch(a.get("source") or ""):
                    err(f"annotations.source must be an http(s) URL: {a.get('source')!r}")
                if "review_by" in a:
                    try:
                        datetime.date.fromisoformat(a["review_by"])
                    except (TypeError, ValueError):
                        err(f"annotations.review_by must be a date like 2027-01-31: {a['review_by']!r}")
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"{len(seen_names)} entries checked: {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
