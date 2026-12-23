"""List entries whose `annotations.review_by` date has come: their wording depends on an event
(a deadline, a release, a conference) and should be checked again.

Prints the due entries, soonest first, and the next ones coming up. With --fail, exits 1 when
any entry is due, so a scheduled CI run turns red and GitHub notifies the maintainer.
With --markdown, prints a Markdown table (for the CI job summary).

Usage: python3 -I scripts/review_due.py [--date 2027-01-02] [--within 30] [--fail] [--markdown]
"""
import argparse
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402
from textkit import split_bilingual  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help="treat this as today (YYYY-MM-DD)")
    ap.add_argument("--within", type=int, default=30, help="also list entries due within this many days")
    ap.add_argument("--fail", action="store_true", help="exit 1 if any entry is due")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()
    today = datetime.date.fromisoformat(args.date)
    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    rows = []
    for c in data["categories"]:
        for s in c["subcategories"]:
            for it in s["items"]:
                a = (it.get("extra") or {}).get("annotations") or {}
                if a.get("review_by"):
                    when = datetime.date.fromisoformat(a["review_by"])
                    _, en = split_bilingual(it.get("description", ""))
                    rows.append((when, it["name"], en, a.get("source", "")))
    rows.sort()
    due = [r for r in rows if r[0] <= today]
    soon = [r for r in rows if today < r[0] <= today + datetime.timedelta(days=args.within)]
    if args.markdown:
        print(f"### Entries to check again ({len(due)} due on {today}, {len(soon)} more within {args.within} days)\n")
        if due or soon:
            print("| Review by | Entry | What to check (current wording) |\n|---|---|---|")
            for when, name, en, src in due + soon:
                flag = "**due**" if when <= today else "soon"
                text = en.replace("|", "\\|")
                print(f"| {when} ({flag}) | [{name.replace('|', '/')}]({src}) | {text} |")
        print("\nUpdate the description (both languages) and move `review_by` to the next date, or remove it once the wording no longer depends on a date.")
    else:
        for label, group in (("due", due), (f"due within {args.within} days", soon)):
            print(f"{len(group)} {label}:")
            for when, name, en, _ in group:
                print(f"  {when}  {name}\n      {en[:200]}")
    sys.exit(1 if args.fail and due else 0)


if __name__ == "__main__":
    main()
