"""Merge fragments/*.yml into one data file.

data.yml was made this way once, in December 2026, and has been edited by hand ever since; the
fragments are kept as a record and are not kept in step with it. So the merge goes to a file you
name, and data.yml is replaced only when asked for in so many words, and only if it has no
uncommitted changes. Either way the script says how the merge differs from data.yml.

- Orders categories/subcategories as in fragments/TAXONOMY.md (+ the gaps category).
- Drops exact duplicates (same normalised name or same homepage); the duplicate's
  location is kept as a `second_path` on the first occurrence.
- Assigns each item a `logo` slug (`<slug>.svg`); the page looks for its icon at icons/<slug>.png.

Usage: python3 -I scripts/merge_fragments.py --out /tmp/merged.yml
       python3 -I scripts/merge_fragments.py --out data.yml --replace-data   (throws away hand edits)
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402

ALLOWED_PROJECT = {"open-source", "archived"}
GAPS_CATEGORY = "缺口与空位 Gaps"


def read_taxonomy():
    order, group_of = [], {}
    group = None
    for line in open(os.path.join(ROOT, "fragments", "TAXONOMY.md"), encoding="utf-8"):
        if line.startswith("## Group:"):
            group = line.split(":", 1)[1].strip()
        elif line.startswith("- "):
            order.append((line[2:].strip(), []))
            group_of[order[-1][0]] = group
        elif line.startswith("  - "):
            order[-1][1].append(line[4:].strip())
    return order, group_of


def norm_name(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\s\-_.,:;()（）/·'\"]+", "", s)


def norm_url(u):
    u = u.strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u.rstrip("/")


STOP = {"the", "and", "for", "of", "de", "la", "le"}


def tokens(name):
    ascii_part = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return {t for t in re.findall(r"[a-z0-9]{2,}", ascii_part) if t not in STOP}


def same_entity(a, b):
    """Names that share a homepage are merged only if one name's tokens contain the other's."""
    ta, tb = tokens(a), tokens(b)
    if ta and tb:
        return ta <= tb or tb <= ta
    na, nb = norm_name(a), norm_name(b)
    return na in nb or nb in na


def slug(name, used):
    ascii_part = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_part).strip("-").lower()[:60] or "item"
    base, n = s, 2
    while s in used:
        s = f"{base}-{n}"
        n += 1
    used.add(s)
    return s


def flat_entries(data):
    """Entry name -> {field: value}, with extra.annotations.* and extra.* flattened, for comparing two data files."""
    out = {}
    for c in data.get("categories", []):
        for s in c["subcategories"]:
            for it in s["items"]:
                row = {k: v for k, v in it.items() if k != "extra"}
                extra = dict(it.get("extra") or {})
                for k, v in (extra.pop("annotations", None) or {}).items():
                    row[f"annotations.{k}"] = v
                for k, v in extra.items():
                    row[f"extra.{k}"] = v
                row["(place)"] = f'{c["name"]} / {s["name"]}'
                out[it["name"]] = row
    return out


def main():
    ap = argparse.ArgumentParser(description="Merge fragments/*.yml into one data file (see the module notes).")
    ap.add_argument("--out", required=True, help="where to write the merge; data.yml only with --replace-data")
    ap.add_argument("--replace-data", action="store_true",
                    help="allow --out to be data.yml, replacing every hand edit made since the first merge")
    args = ap.parse_args()
    data_path = os.path.join(ROOT, "data.yml")
    out_path = os.path.abspath(args.out)
    if os.path.exists(out_path) and os.path.samefile(out_path, data_path):
        if not args.replace_data:
            sys.exit("Refusing to write data.yml: it has been edited by hand since the fragments were merged.\n"
                     "Write the merge somewhere else with --out, or add --replace-data if you really mean to replace it.")
        dirty = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "data.yml"],
                               capture_output=True, text=True)
        if dirty.returncode != 0 or dirty.stdout.strip():
            sys.exit("Refusing to replace data.yml: it has uncommitted changes (or git could not tell). Commit them first.")
    current = flat_entries(yamlio.load(data_path)) if os.path.exists(data_path) else {}

    order, _ = read_taxonomy()
    taxonomy = {c: list(subs) for c, subs in order}
    cat_order = [c for c, _ in order]
    buckets = {(c, s): [] for c, subs in order for s in subs}
    problems, seen_name, seen_url, used_slugs = [], {}, {}, set()

    frags = sorted(glob.glob(os.path.join(ROOT, "fragments", "*.yml")))
    for path in frags:
        fname = os.path.basename(path)
        for cat in yamlio.load(path) or []:
            cname = cat["name"]
            if cname == GAPS_CATEGORY and cname not in taxonomy:
                taxonomy[cname] = []
                cat_order.append(cname)
            if cname not in taxonomy:
                problems.append(f"{fname}: unknown category {cname!r}")
                continue
            for sub in cat.get("subcategories", []):
                sname = sub["name"]
                if sname not in taxonomy[cname]:
                    if cname == GAPS_CATEGORY:
                        taxonomy[cname].append(sname)
                        buckets[(cname, sname)] = []
                    else:
                        problems.append(f"{fname}: unknown subcategory {cname} / {sname}")
                        continue
                for it in sub.get("items", []) or []:
                    name = (it.get("name") or "").strip()
                    url = (it.get("homepage_url") or "").strip()
                    if not name or not url.startswith(("http://", "https://")):
                        problems.append(f"{fname}: missing name/homepage in {cname} / {sname}: {it!r}"[:200])
                        continue
                    key_n, key_u = norm_name(name), norm_url(url)
                    dup = seen_name.get(key_n)
                    if dup is None and cname != GAPS_CATEGORY:
                        cand = seen_url.get(key_u)
                        if cand is not None and cand["_cat"] != GAPS_CATEGORY:
                            if same_entity(name, cand["name"]):
                                dup = cand
                            else:
                                problems.append(f"shared homepage kept separate: {name!r} / {cand['name']!r}")
                    if dup is not None:
                        here = f"{cname} / {sname}"
                        if (dup["_cat"], dup["_sub"]) != (cname, sname):
                            sp = dup.setdefault("second_path", [])
                            if here not in sp:
                                sp.append(here)
                        problems.append(f"dedupe: {name!r} ({fname}) duplicates {dup['name']!r}")
                        continue
                    if it.get("project") and it["project"] not in ALLOWED_PROJECT:
                        problems.append(f"{fname}: {name}: project={it['project']!r} removed")
                        it.pop("project")
                    it["logo"] = slug(name, used_slugs) + ".svg"
                    it["_cat"], it["_sub"] = cname, sname
                    seen_name[key_n] = it
                    seen_url.setdefault(key_u, it)
                    buckets[(cname, sname)].append(it)

    # validate second_path after everything is known
    valid_paths = {f"{c} / {s}" for c, subs in taxonomy.items() for s in subs}
    key_order = ["name", "homepage_url", "logo", "repo_url", "project", "description",
                 "second_path", "extra"]
    categories = []
    total = 0
    for c in cat_order:
        subs_out = []
        for s in taxonomy[c]:
            items = sorted(buckets.get((c, s), []), key=lambda i: norm_name(i["name"]))
            out = []
            for it in items:
                sp = [p for p in it.get("second_path", []) if p in valid_paths and p != f"{c} / {s}"]
                bad = [p for p in it.get("second_path", []) if p not in valid_paths]
                for p in bad:
                    problems.append(f"{it['name']}: invalid second_path {p!r} removed")
                it["second_path"] = sp
                clean = {k: it[k] for k in key_order if it.get(k) not in (None, "", [], {})}
                for k, v in it.items():
                    if k not in clean and not k.startswith("_") and k not in key_order and v not in (None, "", [], {}):
                        clean[k] = v
                out.append(clean)
            if out:
                subs_out.append({"name": s, "items": out})
                total += len(out)
            else:
                problems.append(f"empty subcategory skipped: {c} / {s}")
        if subs_out:
            categories.append({"name": c, "subcategories": subs_out})

    header = (
        "# 无障碍全景图 Accessibility Landscape — data file\n"
        "# Generated by scripts/merge_fragments.py from fragments/*.yml, then edited by hand.\n"
        "# Data license: CC BY 4.0 (see LICENSE-DATA.md). `logo` is only a slug; icons live in icons/ and are not CC BY.\n"
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header + yamlio.dump({"categories": categories}) + "\n")
    with open(os.path.join(ROOT, "fragments", "merge-report.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(problems) + "\n")
    print(f"items: {total}, categories: {len(categories)}, problems: {len(problems)} (see fragments/merge-report.txt)")
    merged = flat_entries({"categories": categories})
    only_merge = sorted(set(merged) - set(current))
    only_data = sorted(set(current) - set(merged))
    fields, changed = {}, 0
    for n in set(merged) & set(current):
        diff = [k for k in set(merged[n]) | set(current[n]) if merged[n].get(k) != current[n].get(k)]
        changed += bool(diff)
        for k in diff:
            fields[k] = fields.get(k, 0) + 1
    print(f"compared with data.yml as it was: {len(only_merge)} entries only in the merge, "
          f"{len(only_data)} only in data.yml, {changed} that differ")
    for k, n in sorted(fields.items(), key=lambda kv: -kv[1]):
        note = " (logo is the page id: links to these would break)" if k == "logo" else ""
        print(f"  {k}: {n} entries{note}")
    for n in only_data[:10]:
        print("  only in data.yml:", n)


if __name__ == "__main__":
    main()
