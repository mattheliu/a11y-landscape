"""The landscape page: an icon wall, then a coverage grid.

The wall (全景图) shows every entry as a tile with its own icon, zone > category >
subcategory, the way field landscapes are usually drawn. Tiles are one size, except
cornerstones (a hand-picked list, `annotations.cornerstone` in data.yml, criteria in
CORNER below) and active open-source accessibility projects with at least BIG_STARS
GitHub stars (fragments/github-stats.tsv, from scripts/fetch_github_stats.py), which
are drawn four times larger. Gaps sit in the subcategory where they belong, as dashed
tiles. With JavaScript a tile opens a dialog and the filters narrow the wall; without
it tiles link to their sites and the list layout (CSS only) shows every description.

The coverage grid (覆盖图) below is a real <table>: rows are the layers of the
ecosystem, columns the people served, one dot per entry per group, hatched cells where
this map has nothing yet. A cell filters the wall.

Usage: python3 -I scripts/make_atlas.py [out_dir]   (default: site)
"""
import csv
import datetime
import io
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECKED = "2026-12-13"  # date every entry was last verified by hand; update after a full review pass
REPO = "https://github.com/mattheliu/a11y-landscape"  # where feedback goes (its issues page)
SITE = "https://mattheliu.github.io/a11y-landscape/"  # the published page, for share cards and the Dataset record
VERIFY = ("google84f4074c4d6baba2.html",)  # Google Search Console ownership file for SITE, copied byte for byte
sys.path.insert(0, HERE)
import yamlio  # noqa: E402
from fetch_github_stats import stats_repo  # noqa: E402
from merge_fragments import GAPS_CATEGORY, read_taxonomy  # noqa: E402
from textkit import (REGIONS, WHO, anchor, en_html, esc, lang_of, lang_span, md_block,  # noqa: E402
                     name_html, split_bilingual, who_keys)

ZONES = {  # taxonomy group name -> (alias, short zh, short en)
    "数字无障碍 Digital": ("digital", "数字无障碍", "Digital"),
    "辅具与环境 Products & Environment": ("products", "辅具与环境", "Products & Environment"),
    "社群与支撑 Community & Ecosystem": ("community", "社群与支撑", "Community & Ecosystem"),
    GAPS_CATEGORY: ("gaps", "缺口与空位", "Gaps"),
}
KINDS = {
    "project": "项目 Project", "product": "产品 Product", "org": "机构 Organisation", "standard": "标准 Standard",
    "program": "计划 Programme", "service": "服务 Service", "law": "法律 Law", "dataset": "数据集 Dataset",
    "gap": "缺口 Gap", "event": "活动 Event", "fund": "资助 Fund",
}
TAGS = {  # status key -> (zh, en short, en long)
    "gap": ("缺口", "Gap", "Gap"),
    "open-source": ("开源", "OSS", "Open source"),
    "archived": ("已停止", "Ended", "Discontinued"),
    "ending": ("即将停止", "Ending", "Ending soon"),
}


def data_modified():
    """Date of the last commit that changed data.yml, or today when data.yml has uncommitted edits.
    Falls back to CHECKED where git is not available (a build from a downloaded archive).
    The Pages workflow checks out the full history so this matches a local build."""
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, capture_output=True, text=True)
        if top.returncode != 0 or os.path.realpath(top.stdout.strip()) != os.path.realpath(ROOT):
            return CHECKED  # not a checkout of this repository (outside git, "git diff" compares plain files)
        dirty = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "data.yml"], cwd=ROOT,
                               capture_output=True).returncode
        if dirty == 1:
            return datetime.date.today().isoformat()
        if dirty != 0:
            return CHECKED
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "data.yml"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        return out or CHECKED
    except (OSError, subprocess.CalledProcessError):
        return CHECKED


def entry_status(it, gap):
    a = (it.get("extra") or {}).get("annotations") or {}
    keys = []
    if gap:
        keys.append("gap")
    if it.get("project") == "open-source":
        keys.append("open-source")
    if it.get("project") == "archived" or a.get("status") == "archived":
        keys.append("archived")
    elif a.get("status") == "ending":
        keys.append("ending")
    return keys


def monogram(name):
    s = re.sub(r"^空位[:：]\s*", "", name).strip()
    m = CJK_RE.search(s)
    if m and m.start() == 0:
        return s[0]
    m = re.search(r"[A-Za-z0-9]", s)
    return (m.group(0).upper() if m else s[:1]) or "·"


def name_two(name):
    """Name as a primary line plus an optional English secondary line."""
    cjk = list(re.finditer(r"[㐀-鿿豈-﫿　-〿＀-￯]", name))
    if cjk and not re.search(r"[가-힯぀-ヿ]", name):
        idx = cjk[-1].end()
        rest = name[idx:]
        if rest[:1].isspace() and re.search(r"[A-Za-z]", rest):
            return (f'<span class="n1">{esc(name[:idx].strip())}</span> '
                    f'<span class="n2" lang="en">{esc(rest.strip())}</span>')
    lg = lang_of(name)
    attr = "" if lg == "zh-CN" else f' lang="{lg}"'
    return f'<span class="n1"{attr}>{esc(name)}</span>'


CJK_RE = re.compile(r"[㐀-鿿가-힯぀-ヿ]")


def two_attrs(label):
    """data-zh / data-en attributes for a "中文 English" label."""
    zh, en = split_name(label)
    return f'data-zh="{esc(zh)}" data-en="{esc(en)}"'


def split_guide(content):
    """Guide category text -> (scope markdown, key-gaps markdown)."""
    parts = re.split(r"\*\*主要缺口 Key gaps\*\*", content or "", maxsplit=1)
    return parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")


def tag_html(keys):
    out = []
    for k in keys:
        zh, short, long_ = TAGS[k]
        out.append(f'<span class="tag t-{k}">{zh} <span lang="en" class="tag-en">{short}</span>'
                   f'<span class="vh" lang="en">{"" if short == long_ else " (" + long_ + ")"}</span></span>')
    return "".join(out)


COLS = [  # who key -> (column label zh, column label en)
    ("blind", "视障", "Blind"),
    ("lowvision", "低视力", "Low vision"),
    ("deaf", "听障", "Deaf & HoH"),
    ("mobility", "肢体", "Mobility"),
    ("speech", "言语", "Speech"),
    ("cognitive", "认知", "Cognitive"),
    ("aging", "老年", "Ageing"),
    ("cross", "通用", "Cross-disability"),
]
COL_KEYS = [k for k, _, _ in COLS]
assert COL_KEYS == [k for k, _, _ in WHO]
WEB = os.path.join(ROOT, "web")


def split_name(name):
    """'辅助技术软件 Assistive Software' -> ('辅助技术软件', 'Assistive Software')."""
    i = name.find(" ")
    while i != -1 and not name[i + 1:i + 2].isascii():
        i = name.find(" ", i + 1)
    return (name[:i], name[i + 1:]) if i != -1 else (name, "")


CORNER = {  # cornerstone criterion -> (zh, en); written on the page and in each entry's details
    "law": ("被法律或采购直接引用的标准与法律", "a standard or law that laws and procurement cite directly"),
    "platform": ("操作系统的原生无障碍接口", "an operating system's own accessibility API"),
    "at": ("随主流系统内置，或在公开调查中用户最多的辅助技术", "assistive technology built into a major OS, or among the most used in public surveys"),
    "tool": ("业内事实标准的开发、检测或出版工具", "a de facto standard tool for building, testing or publishing"),
    "org": ("国际或全国性的伞形组织、会议和关键数据", "an international or national umbrella body, conference or key dataset"),
    "maker": ("细分市场公认的头部厂商", "a widely recognised leader in its product segment"),
    "place": ("规模最大的开放无障碍地图", "the largest open accessibility map"),
}
BIG_STARS = 2000  # open-source size rule, see oss_size()
A11Y_RE = re.compile(r"accessib|a11y|wcag|\baria\b|screen.?reader|assistive|braille|disabilit|\baac\b|blind|deaf|"
                     r"low.?vision|dyslex|captions?\b|subtitl|eye.?(gaze|track)|switch.?access|text.to.speech|\btts\b|"
                     r"speech.synth", re.I)


def load_github_stats():
    p = os.path.join(ROOT, "fragments", "github-stats.tsv")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return {r["slug"]: r for r in csv.DictReader(f, delimiter="\t")}


def oss_size(slug, stat, today):
    """Big only if the entry is the repository itself (not one feature of a bigger project),
    the repository says it is about accessibility, its default branch had a commit in the last 12 months
    and it has at least BIG_STARS stars."""
    if not stat:
        return False
    norm = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())  # noqa: E731
    repo = stat["repo"].split("/")[1]
    same = norm(repo) in norm(slug) and len(norm(slug)) <= len(norm(repo)) + 3
    about = bool(A11Y_RE.search(stat.get("topics", "") + " " + stat.get("description", "")))
    last = stat.get("last_commit") or ""
    active = bool(last) and (today - datetime.date.fromisoformat(last)).days <= 365
    return same and about and active and int(stat["stars"]) >= BIG_STARS


MAP_COLS = 44  # width of the map in tiles; see BANDS
BANDS = [  # rows of the map, top to bottom; categories left to right (ids from anchor("c", name))
    ["c-standards-law", "c-platforms-frameworks"],
    ["c-assistive-software", "c-ai-ai-visual-assistance"],
    ["c-design-development", "c-testing-evaluation", "c-content-publishing", "c-compliance-services"],
    ["c-assistive-products", "c-built-environment-travel"],
    ["c-organizations-community", "c-research-data-education", "c-funding-investment"],
]


def rows_used(spans, cols):
    """Rows a CSS grid needs for these items (1 = one tile, 2 = a 2 x 2 tile), placed in order."""
    taken, r, c, rows = set(), 0, 0, 0
    for s in spans:
        while True:
            if c + s > cols:
                r, c = r + 1, 0
                continue
            if all((r + i, c + j) not in taken for i in range(s) for j in range(s)):
                break
            c += 1
        taken.update((r + i, c + j) for i in range(s) for j in range(s))
        rows, c = max(rows, r + s), c + s
    return rows


def cols_for(spans, height):
    """Fewest columns that fit these tiles into `height` rows."""
    c = 2 if 2 in spans else 1
    while rows_used(spans, c) > height:
        c += 1
    return c


def stars_txt(n):
    n = int(n)
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def mark_text(name):
    """Short text for a tile without an icon: a leading acronym (WCAG, ADA, GB/T) or the first character."""
    s = re.sub(r"^空位[:：]\s*", "", name).strip()
    m = re.match(r"([A-Z][A-Za-z0-9/&.-]{1,7})(?=[\s(（:：]|$)", s)
    if m and sum(ch.isupper() for ch in m.group(1)) >= 2 and not re.search(r"[a-z]{2}", m.group(1)):
        return m.group(1)
    if CJK_RE.match(s):
        return s[0]
    m = re.search(r"\(([A-Z][A-Z0-9&-]{1,4})\)", s) or re.search(r"\bSection (\d{3})\b", s)
    return m.group(1) if m else monogram(name)


def mark_lines(mt):
    """A long mark goes on two lines where it breaks naturally: WAI- / ARIA, ISO/ / IEC, WCAG / 2ICT."""
    if len(mt) < 6:
        return [mt]
    m = re.match(r"^(.{2,}?[-/.])(.{2,})$", mt) or re.match(r"^([A-Z]{2,})(\d.+)$", mt)
    return [m.group(1), m.group(2)] if m else [mt]


def tile_name(name, gap):
    if gap:
        m = re.match(r"^空位[:：]\s*(.+?)\s+Gap:\s*(.+)$", name)
        if m:
            return f'<span class="n1">{esc(m.group(1))}</span> <span class="n2" lang="en">{esc(m.group(2))}</span>'
    return name_two(name)


def main():
    out_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "site"))
    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    guide = yamlio.load(os.path.join(ROOT, "guide.yml"))
    guide_by_cat = {c["category"]: c for c in guide["categories"]}
    _, group_of = read_taxonomy()
    group_of[GAPS_CATEGORY] = GAPS_CATEGORY
    stats = load_github_stats()
    stats_date = max((r.get("fetched") or "" for r in stats.values()), default="")
    modified = data_modified()  # last change to data.yml, shown beside CHECKED
    today = datetime.date.fromisoformat(stats_date or CHECKED)  # "last 12 months" counts back from when the stats were read

    zones = []  # [(zone_name, [category dicts])]
    for c in data["categories"]:
        z = group_of.get(c["name"])
        if not zones or zones[-1][0] != z:
            zones.append((z, []))
        zones[-1][1].append(c)

    total = sum(len(s["items"]) for c in data["categories"] for s in c["subcategories"])
    n_gaps = sum(len(s["items"]) for c in data["categories"] if c["name"] == GAPS_CATEGORY for s in c["subcategories"])
    n_subs = sum(len(c["subcategories"]) for c in data["categories"])
    cat_id = {c["name"]: anchor("c", c["name"]) for c in data["categories"]}
    icons_src = os.path.join(ROOT, "icons")
    icons_used, regions_seen, rows_csv, used_ids = set(), {}, [], set()

    # ---- one pass over every entry ---------------------------------------------------------
    by_place = {}  # (category name, subcategory name) -> [tile html]; gaps go where their layer is
    cells, col_total = {}, {k: 0 for k in COL_KEYS}
    n_big = {"corner": 0, "oss": 0}
    for zname, cats in zones:
        for c in cats:
            gap_cat = c["name"] == GAPS_CATEGORY
            for s in c["subcategories"]:
                for it in s["items"]:
                    extra = it.get("extra") or {}
                    a = extra.get("annotations") or {}
                    slug = it["logo"][:-4]
                    eid = "e-" + slug
                    assert eid not in used_ids, eid
                    used_ids.add(eid)
                    region = a.get("region") or ""
                    if region:
                        regions_seen[region] = regions_seen.get(region, 0) + 1
                    st = entry_status(it, gap_cat)
                    off = "archived" in st or "ending" in st
                    who = who_keys(extra.get("summary_tags")) or ["cross"]
                    if gap_cat:
                        paths = it.get("second_path") or []
                        assert paths, f"gap without a layer (second_path): {it['name']}"
                        lcat, lsub = paths[0].split(" / ")
                    else:
                        lcat, lsub = c["name"], s["name"]
                    layer = cat_id[lcat]
                    for w in who:
                        cells.setdefault((layer, w), []).append((eid, "g" if gap_cat else ("o" if off else "")))
                        if not gap_cat:
                            col_total[w] += 1

                    # size: cornerstone list, or the open-source rule
                    stat = stats.get(slug) if stats_repo(it) else None  # a row left over from a removed repo_url is ignored
                    corner = a.get("cornerstone")
                    assert not corner or corner in CORNER, (slug, corner)
                    ended = "archived" in st  # grey and never enlarged; "ending" keeps its size, with a label
                    big = not gap_cat and not ended and (bool(corner) or oss_size(slug, stat, today))
                    if big:
                        n_big["corner" if corner else "oss"] += 1
                    why = ""
                    if big and corner:
                        why = '<span class="why"><span class="vh">，</span>基石 <span lang="en">Cornerstone</span></span>'
                    elif big:
                        why = f'<span class="why"><span class="vh">，</span><span lang="en">{stars_txt(stat["stars"])} stars</span></span>'

                    icon = f"{slug}.png"
                    has_icon = not gap_cat and os.path.exists(os.path.join(icons_src, icon))
                    if has_icon:
                        icons_used.add(icon)
                        px = 96 if big else 40
                        ic = (f'<span class="ic ic-img"><img src="icons/{esc(icon)}" alt="" width="{px}" height="{px}" '
                              f'loading="lazy" decoding="async"></span>')
                    elif gap_cat:
                        ic = '<span class="ic ic-gap" aria-hidden="true"></span>'
                    else:
                        ml = mark_lines(mark_text(it["name"]))
                        cls = f"m{min(max(map(len, ml)), 5)}" + (" two" if len(ml) > 1 else "")
                        inner = "".join(f"<span>{esc(x)}</span>" for x in ml) if len(ml) > 1 else esc(ml[0])
                        ic = f'<span class="ic ic-mono {cls}" aria-hidden="true">{inner}</span>'

                    zh, en = split_bilingual(it.get("description") or "")
                    text = " ".join([it["name"], it.get("description") or "", extra.get("summary_tags") or "",
                                     REGIONS.get(region, region), a.get("kind") or ""]).lower()
                    facts = []
                    if a.get("kind"):
                        facts.append(("类型 <span lang=\"en\">Type</span>", name_html(KINDS.get(a["kind"], a["kind"]))))
                    if region:
                        facts.append(("地区 <span lang=\"en\">Region</span>", name_html(REGIONS.get(region, region))))
                    facts.append(("服务人群 <span lang=\"en\">For</span>",
                                  "、".join(name_html(lbl) for k, lbl, _ in WHO if k in who)))
                    facts.append(("分类 <span lang=\"en\">Filed under</span>",
                                  f'{name_html(c["name"])} / {name_html(s["name"])}'))
                    if it.get("second_path"):
                        facts.append(("也属于 <span lang=\"en\">Also in</span>",
                                      "；".join(name_html(p.split(" / ")[-1]) for p in it["second_path"])))
                    if corner:
                        czh, cen = CORNER[corner]
                        facts.append(("基石 <span lang=\"en\">Cornerstone</span>", f'{esc(czh)} <span lang="en">{esc(cen)}</span>'))
                    if stat:
                        last = stat.get("last_commit") or "?"
                        facts.append(("GitHub", f'<span lang="en">{int(stat["stars"]):,} stars, last commit {esc(last)}'
                                                f'{", archived" if stat.get("archived") else ""} (checked {esc(stat["fetched"])})</span>'))
                    # entries whose own site is gone link to Wikipedia or an archived copy; say so on the button
                    home = it["homepage_url"]
                    lzh, len_ = (("查看证据", "Evidence") if gap_cat else
                                 ("维基百科", "Wikipedia") if ".wikipedia.org/" in home else
                                 ("存档", "Archived copy") if home.startswith("https://web.archive.org/") else ("官网", "Website"))
                    links = [f'<a class="btn" href="{esc(it["homepage_url"])}">'
                             f'{lzh} <span lang="en">{len_}</span>'
                             f'<span class="vh">：{esc(it["name"])}</span></a>']
                    if it.get("repo_url") and it["repo_url"] != it["homepage_url"]:
                        links.append(f'<a class="btn btn-quiet" href="{esc(it["repo_url"])}">源代码 <span lang="en">Source code</span>'
                                     f'<span class="vh">：{esc(it["name"])}</span></a>')
                    more = []
                    if st:
                        more.append(f'<p class="tags">{tag_html(st)}</p>')
                    if zh:
                        more.append(f'<p class="desc">{lang_span(zh) if lang_of(zh) != "zh-CN" else esc(zh)}</p>')
                    if en:
                        more.append(f'<p class="desc desc-en" lang="en">{en_html(en)}</p>')
                    more.append('<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts) + "</dl>")
                    more.append(f'<p class="links">{"".join(links)}</p>')
                    state = ""
                    if gap_cat:
                        state = '<span class="vh">，</span><span class="state">空位 <span lang="en">Gap</span></span>'
                    elif off:
                        state = '<span class="vh">，</span><span class="state">已停止 <span lang="en">Ended</span></span>' if "archived" in st else \
                                '<span class="vh">，</span><span class="state">即将停止 <span lang="en">Ending</span></span>'
                    sr = "".join(f'<span class="vh">，{TAGS[k][0]}</span>' for k in st if k == "open-source")
                    cls = "t" + (" t-l" if big else "") + (" is-gap" if gap_cat else "") + (" is-off" if ended else "")
                    by_place.setdefault((lcat, lsub), []).append((
                        gap_cat, big,
                        f'<li class="{cls}" id="{esc(eid)}" data-who="{" ".join(who)}" data-region="{esc(region)}" '
                        f'data-status="{" ".join(st)}" data-layer="{layer}" data-text="{esc(text)}">'
                        f'<a class="tile" href="{esc(it["homepage_url"])}">{ic}'
                        f'<span class="nm">{tile_name(it["name"], gap_cat)}</span>{state}{why}{sr}</a>'
                        f'<div class="more">{"".join(more)}</div></li>'))
                    rows_csv.append({
                        "id": slug, "name": it["name"], "zone": zname, "category": c["name"], "subcategory": s["name"],
                        "layer": paths[0] if gap_cat else "", "cornerstone": corner or "",
                        "github_stars": stat["stars"] if stat else "", "big_tile": "yes" if big else "",
                        "homepage_url": it["homepage_url"], "repo_url": it.get("repo_url", ""),
                        "open_source": "yes" if "open-source" in st else "", "status": a.get("status", ""),
                        "kind": a.get("kind", ""), "region": region, "serves": " ".join(who),
                        "description_zh": zh, "description_en": en, "evidence": a.get("source", ""),
                        "review_by": a.get("review_by", ""),  # wording depends on an event; re-check after this date
                    })

    # ---- the map: zone > band > category > subcategory > tiles -----------------------------
    # Laid out in tile units so that zooming only scales it: every band is MAP_COLS tiles wide
    # and as few rows high as fits; each subcategory is a column just wide enough for its
    # tiles at that height (big tiles take 2 x 2). This is the layout without the script;
    # atlas.js repacks the same bands to the width of the window.
    wall, layer_opts = [], []
    flat_cats = [c for z, cs in zones if ZONES[z][0] != "gaps" for c in cs]
    flat_ids = [cat_id[c["name"]] for c in flat_cats]
    assert [i for b in BANDS for i in b] == flat_ids, "BANDS must list every category once, in data order"
    band_of = {i: n for n, b in enumerate(BANDS) for i in b}
    spans = {(c["name"], s["name"]): [2 if big else 1 for _, big, _ in
                                       sorted(by_place.get((c["name"], s["name"]), []), key=lambda x: (x[0], not x[1]))]
             for c in flat_cats for s in c["subcategories"]}
    sub_w, band_h = {}, {}
    for n, b in enumerate(BANDS):
        subs_in = [(c["name"], s["name"]) for c in flat_cats if cat_id[c["name"]] in b for s in c["subcategories"]]
        h = 2
        while sum(cols_for(spans[k], h) for k in subs_in) > MAP_COLS:
            h += 1
        band_h[n] = h
        for k in subs_in:
            sub_w[k] = cols_for(spans[k], h)
    map_units = max(sum(sub_w[k] for k in sub_w if band_of[cat_id[k[0]]] == n) for n in band_h)
    for zname, cats in zones:
        alias, zzh, zen = ZONES[zname]
        if alias == "gaps":
            continue
        zid = f"z-{alias}"
        sec = [f'<section class="zone zone-{alias}" data-zone="{alias}">',  # no name: 66 named sections flooded the landmark list
               f'<h3 id="{zid}" class="zone-h">{esc(zzh)} <span lang="en">{esc(zen)}</span></h3><div class="bands">']
        opts, open_band = [], None
        for c in cats:
            cid = cat_id[c["name"]]
            if band_of[cid] != open_band:
                if open_band is not None:
                    sec.append("</div>")
                open_band = band_of[cid]
                sec.append(f'<div class="mrow" style="--h:{band_h[open_band]}">')
            czh, cen = split_name(c["name"])
            opts.append(f'<option value="{cid}" data-zh="{esc(czh)}" data-en="{esc(cen)}">{esc(czh)} {esc(cen)}</option>')
            n_cat = sum(len(by_place.get((c["name"], s["name"]), [])) for s in c["subcategories"])
            nxt = flat_ids.index(cid) + 1
            skip_to = flat_ids[nxt] if nxt < len(flat_ids) else "map-end"
            scope, keygaps = split_guide((guide_by_cat.get(c["name"]) or {}).get("content", ""))
            cw = sum(sub_w[(c["name"], s["name"])] for s in c["subcategories"])
            sec.append(f'<section class="cat" data-cat="{cid}" style="--w:{cw}">')
            sec.append(f'<div class="cat-head"><h4 id="{cid}" tabindex="-1">{name_two(c["name"])}</h4>'
                       f'<p class="cat-count" data-n="{n_cat}">{n_cat}<span class="vh"> 个条目 <span lang="en">entries</span></span></p>'
                       f'<button type="button" class="zoom" data-cat="{cid}" hidden><span class="zoom-in">放大</span>'
                       f'<span class="zoom-out">缩小</span><span class="vh">：{esc(czh)} <span lang="en">'
                       f'<span class="zoom-in">Zoom into</span><span class="zoom-out">Zoom out of</span> {esc(cen)}</span></span></button>'
                       f'<a class="skipcat" href="#{skip_to}">跳过本类 <span lang="en">Skip this category</span></a></div>')
            if scope or keygaps:
                sec.append('<details class="guide"><summary>范围与主要缺口 <span lang="en">Scope and key gaps</span></summary>'
                           '<div class="cat-guide">')
                if scope:
                    sec.append(f'<div class="scope">{md_block(scope)}</div>')
                if keygaps:
                    sec.append(f'<div class="keygaps"><p class="kg-title">主要缺口 <span lang="en">Key gaps</span></p>'
                               f'{md_block(keygaps)}</div>')
                sec.append("</div></details>")
            sec.append(f'<div class="subs" style="--n:{n_cat}">')  # --n: the list guesses its height from it
            for s in c["subcategories"]:
                sid = anchor("s", c["name"] + " " + s["name"])
                tiles = sorted(by_place.get((c["name"], s["name"]), []), key=lambda x: (x[0], not x[1]))  # big first, gaps last
                area = sum(4 if big else 1 for _, big, _ in tiles)
                cols = max(2, min(12, round((area * 1.4) ** .5)))  # width hint when a category is zoomed in
                sec.append(f'<section class="sub" '
                           f'style="--w:{sub_w[(c["name"], s["name"])]};--c:{cols}">')
                sec.append(f'<h5 id="{sid}">{name_two(s["name"])} <span class="sub-count" data-n="{len(tiles)}">{len(tiles)}</span></h5>')
                sec.append('<ul class="tiles" role="list">' + "".join(h for _, _, h in tiles) + "</ul></section>")
            sec.append("</div></section>")
        sec.append("</div></div></section>")
        wall.append("\n".join(sec))
        layer_opts.append(f'<optgroup label="{esc(zzh)} {esc(zen)}">{"".join(opts)}</optgroup>')
    assert sum(len(v) for v in by_place.values()) == total

    # ---- the coverage grid -----------------------------------------------------------------
    head = "".join(
        f'<th scope="col" id="w-{k}"><span class="cz">{zh}</span> <span class="ce" lang="en">{en}</span></th>'
        for k, zh, en in COLS)
    tbodies, empty_cells = [], 0
    for zname, cats in zones:
        alias, zzh, zen = ZONES[zname]
        if alias == "gaps":
            continue
        rows = [f'<tr class="band"><th scope="rowgroup" colspan="{len(COLS) + 2}">'
                f'<span class="bz">{esc(zzh)}</span> <span class="be" lang="en">{esc(zen)}</span></th></tr>']
        for c in cats:
            cid = cat_id[c["name"]]
            czh, cen = split_name(c["name"])
            n = sum(len(s["items"]) for s in c["subcategories"])
            tds = []
            for k, wzh, wen in COLS:
                dots = cells.get((cid, k), [])
                n_e = sum(1 for _, cls in dots if cls != "g")
                n_g = len(dots) - n_e
                if not dots:
                    empty_cells += 1
                    tds.append(f'<td class="c0"><span class="cnt">0</span>'
                               f'<span class="vh"> 个条目 <span lang="en">entries</span></span></td>')
                    continue
                marks = "".join(f'<i class="d{" " + cls if cls else ""}" data-e="{esc(e)}"></i>' for e, cls in dots)
                gap_zh = f'，另有 {n_g} 处缺口' if n_g else ""
                gap_en = f', plus {n_g} {"gap" if n_g == 1 else "gaps"}' if n_g else ""
                tds.append(
                    f'<td><span class="cell" data-layer="{cid}" data-who="{k}" data-en="{esc(cen)}, {wen}">'
                    f'<span class="vh">{esc(czh)}，{wzh}：</span>'
                    f'<span class="cnt">{n_e}</span><span class="vh rest"> 个条目{gap_zh}。'
                    f'<span lang="en">{esc(cen)}, {wen}: {n_e} {"entry" if n_e == 1 else "entries"}{gap_en}.</span></span>'
                    f'<span class="dots" aria-hidden="true">{marks}</span></span></td>')
            rows.append(f'<tr><th scope="row"><span class="rz">{esc(czh)}</span> '
                        f'<span class="re" lang="en">{esc(cen)}</span></th>{"".join(tds)}'
                        f'<td class="tot" data-layer="{cid}">{n}</td></tr>')
        tbodies.append(f'<tbody class="b-{alias}">{"".join(rows)}</tbody>')
    foot = "".join(f'<td data-who="{k}">{col_total[k]}</td>' for k in COL_KEYS)
    n_listed = total - n_gaps
    desc = (f"无障碍领域全景图：{n_listed} 个条目，外加 {n_gaps} 处有公开证据的生态缺口；一个图标一个条目，数据开放（CC BY 4.0）。"
            f"An open map of the accessibility field: {n_listed} entries plus {n_gaps} documented gaps, one icon each, with open data (CC BY 4.0).")
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Dataset",
        "name": "无障碍全景图 Accessibility Landscape", "alternateName": ["无障碍全景图", "Accessibility Landscape"],
        "description": desc, "url": SITE, "sameAs": REPO,
        "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
        "inLanguage": ["zh-CN", "en"], "dateModified": modified,
        "keywords": ["accessibility", "a11y", "assistive technology", "disability", "WCAG", "无障碍", "信息无障碍"],
        "creator": {"@type": "Organization", "name": "无障碍全景图贡献者 Accessibility Landscape contributors", "url": REPO},
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "data/entries.csv"},
            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "data/entries.json"},
        ],
    }, ensure_ascii=False).replace("</", "<\\/")
    grid = (f'<table class="matrix"><caption class="vh">按生态层和服务人群排列的 {n_listed} 个条目和 {n_gaps} 处缺口 '
            f'<span lang="en">{n_listed} entries and {n_gaps} gaps by layer and by who they serve</span></caption>'
            f'<thead><tr><td class="corner"></td>{head}<th scope="col" class="tot">合计 <span lang="en">Total</span></th></tr></thead>'
            f'{"".join(tbodies)}'
            f'<tfoot><tr><th scope="row">按人群合计 <span lang="en">By group</span></th>{foot}<td class="tot" data-all="">{n_listed}</td></tr></tfoot>'
            f'</table>')

    # one sentence read straight off the grid
    specific = sorted(((col_total[k], i, zh, en) for i, (k, zh, en) in enumerate(COLS) if k != "cross"), reverse=True)
    top_n, _, top_zh, top_en = specific[0]
    low = sorted(specific[-3:], key=lambda x: x[1])  # three smallest columns, in column order
    low_sum = sum(x[0] for x in low)
    reading = (f'{top_zh}的条目最多，有 {top_n} 个；{"、".join(x[2] for x in low)}三列加起来只有 {low_sum} 个。'
               f'<span lang="en">{top_en} has the most entries ({top_n}); '
               f'{", ".join(x[3].lower() for x in low)} together have {low_sum}.</span>')

    # say how the collection itself is skewed, the way a survey states its sampling bias
    top_regions = sorted(regions_seen.items(), key=lambda kv: -kv[1])[:3]
    top_share = round(100 * sum(n for _, n in top_regions) / total)
    rz = [REGIONS.get(r, r).split(" ")[0] for r, _ in top_regions]
    re_ = [REGIONS.get(r, r).split(" ", 1)[-1] for r, _ in top_regions]
    bias = (f'收录本身有偏差：资料以中英文为主，{"、".join(rz)}的条目占了 {top_share}%，其他地区的空白多半是没收集到。'
            f'<span lang="en">The collection itself is skewed: sources are mostly Chinese and English, and '
            f'{", ".join(re_)} make up {top_share}% of entries, so blanks elsewhere are mostly things not yet collected.</span>')

    corner_list = "".join(f'<li>{esc(zh)} <span lang="en">{esc(en)}</span></li>' for zh, en in CORNER.values())
    intro = (guide_by_cat.get("介绍 Introduction") or {})
    intro_subs = {s["subcategory"]: s["content"] for s in intro.get("subcategories", [])}
    region_opts = "".join(
        f'<option value="{esc(r)}" {two_attrs(REGIONS.get(r, r))}>{esc(REGIONS.get(r, r))}（{n}）</option>'
        for r, n in sorted(regions_seen.items(), key=lambda kv: -kv[1]))
    who_opts = "".join(f'<option value="{k}" {two_attrs(lbl)}>{esc(lbl)}</option>' for k, lbl, _ in WHO)

    page = TEMPLATE.format(
        total=total, n_listed=n_listed, n_cats=len(data["categories"]), n_subs=n_subs, n_gaps=n_gaps,
        n_cells=len(COLS) * len(flat_cats), empty_cells=empty_cells, n_corner=n_big["corner"], n_oss=n_big["oss"],
        big_stars=f"{BIG_STARS:,}", corner_list=corner_list, stats_date=stats_date or "—", n_icons=len(icons_used),
        checked=CHECKED, modified=modified, grid=grid, reading=reading, bias=bias, wall="\n".join(wall), map_units=map_units,
        region_opts=region_opts, who_opts=who_opts, layer_opts="".join(layer_opts),
        rules=md_block(intro_subs.get("收录规则 Inclusion rules", "")),
        contrib=md_block(intro_subs.get("参与贡献 Contributing", "")),
        issues=esc(REPO + "/issues"),
        a11y_form=esc(REPO + "/issues/new?template=3-accessibility.yml"),
        fix_form=esc(REPO + "/issues/new?template=2-fix-entry.yml"),
        repo=esc(REPO),
        site=esc(SITE),
        desc=esc(desc),
        og_alt=esc("无障碍全景图的标志和标题：标准、平台、辅助技术、组织与研究，以及还缺的东西。"
                   "Logo and title of the Accessibility Landscape: an open map of the accessibility field and its gaps."),
        jsonld=jsonld,
    )

    # ---- write output ----------------------------------------------------------------------
    os.makedirs(out_dir, exist_ok=True)
    for sub in ("assets", "icons", "data"):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    for f in os.listdir(out_dir):
        p = os.path.join(out_dir, f)
        if f not in {"index.html", "sitemap.xml", "assets", "icons", "data", *VERIFY} and os.path.isfile(p):
            os.remove(p)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # one page, so one address: it lets search consoles find the page without waiting for a link to it
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                f"<url><loc>{esc(SITE)}</loc><lastmod>{max(modified, stats_date)}</lastmod></url>\n</urlset>\n")
    for f in VERIFY:  # served from the page's own folder, as the search console asked
        shutil.copy(os.path.join(WEB, f), os.path.join(out_dir, f))
    assets = ("atlas.css", "atlas.js", "mark.svg", "og.png")
    for f in os.listdir(os.path.join(out_dir, "assets")):
        if f not in assets:
            os.remove(os.path.join(out_dir, "assets", f))
    for f in assets:
        shutil.copy(os.path.join(WEB, f), os.path.join(out_dir, "assets", f))
    icons_out = os.path.join(out_dir, "icons")
    for f in os.listdir(icons_out):
        if f not in icons_used:
            os.remove(os.path.join(icons_out, f))
    for f in icons_used:
        shutil.copy(os.path.join(icons_src, f), os.path.join(icons_out, f))
    shutil.copy(os.path.join(icons_src, "SOURCES.tsv"), os.path.join(icons_out, "SOURCES.tsv"))
    data_out = os.path.join(out_dir, "data")
    for f in os.listdir(data_out):
        if f not in ("entries.csv", "entries.json"):
            os.remove(os.path.join(data_out, f))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows_csv[0].keys()))
    w.writeheader()
    w.writerows(rows_csv)
    with open(os.path.join(data_out, "entries.csv"), "w", encoding="utf-8-sig", newline="") as f:
        f.write(buf.getvalue())
    with open(os.path.join(data_out, "entries.json"), "w", encoding="utf-8") as f:
        json.dump({"modified": modified, "checked": CHECKED, "github_stats": stats_date, "license": "CC BY 4.0 (icons excluded)",
                   "entries": rows_csv}, f, ensure_ascii=False, indent=1)
    print(f"site: {total} entries ({n_big['corner']} cornerstone + {n_big['oss']} open-source big tiles), "
          f"{empty_cells} empty cells, {len(icons_used)} icons -> {out_dir}")
    due = sorted((r["review_by"], r["name"]) for r in rows_csv if r["review_by"] and r["review_by"] <= datetime.date.today().isoformat())
    if due:
        print(f"note: {len(due)} entries are due to be checked again (python3 -I scripts/review_due.py):")
        for when, name in due:
            print(f"  {when}  {name}")


TEMPLATE = """<!doctype html>
<html lang="zh-CN" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>无障碍全景图 Accessibility Landscape</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="无障碍全景图 Accessibility Landscape">
<meta property="og:title" content="无障碍全景图 Accessibility Landscape">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{site}">
<meta property="og:locale" content="zh_CN">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:image" content="{site}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image:alt" content="{og_alt}">
<script type="application/ld+json">{jsonld}</script>
<meta name="color-scheme" content="light dark">
<link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/atlas.css">
<script>document.documentElement.classList.replace('no-js','js');setTimeout(function(){{document.documentElement.classList.add('laid')}},4000);</script>
</head>
<body>
<ul class="skips">
<li><a href="#map">跳到全景图 <span lang="en">Skip to the map</span></a></li>
<li><a href="#about">跳到说明 <span lang="en">Skip to the notes</span></a></li>
</ul>
<header class="top">
<a class="brand" href="#main"><svg class="mark" viewBox="0 0 30 30" width="26" height="26" aria-hidden="true" focusable="false"><rect x="1" y="1" width="13" height="13" rx="2"/><rect x="17" y="1" width="5.5" height="5.5" rx="1"/><rect x="24.5" y="1" width="5.5" height="5.5" rx="1"/><rect x="17" y="8.5" width="5.5" height="5.5" rx="1"/><rect x="1" y="17" width="5.5" height="5.5" rx="1"/><rect x="8.5" y="17" width="5.5" height="5.5" rx="1"/><rect x="1" y="24.5" width="5.5" height="5.5" rx="1"/><rect class="mark-gap" x="17.6" y="17.6" width="11.8" height="11.8" rx="2"/></svg>
<span>无障碍全景图 <span lang="en">Accessibility Landscape</span></span></a>
<nav aria-label="主要 Main">
<ul>
<li><a href="#map">全景图 <span lang="en">Map</span></a></li>
<li><a href="?view=cover#map">覆盖图 <span lang="en">Coverage</span></a></li>
<li><a href="?gaps=1#map">缺口 <span lang="en">Gaps</span></a></li>
<li><a href="#about">关于 <span lang="en">About</span></a></li>
<li><a class="btn btn-quiet repo" href="{repo}">GitHub <span class="repo-more">仓库 <span lang="en">Repository</span></span></a></li>
</ul>
</nav>
</header>
<main id="main" tabindex="-1">
<div class="intro">
<h1>无障碍全景图 <span lang="en">Accessibility Landscape</span></h1>
<div class="lede">
<p>标准、平台、辅助技术、辅具、出行、组织、研究和资助，一个图标一个条目，共 {n_listed} 个，铺在一张图上。大图标是业内的基石，或是 {big_stars} 星以上、仍在活跃的开源无障碍项目；品红虚线框是有公开证据的缺口，共 {n_gaps} 处。</p>
<p lang="en">Standards, platforms, assistive technology, products, travel, organisations, research and funding: one icon per entry, {n_listed} in all, on one map. Big icons are the field's cornerstones, or active open-source accessibility projects with over {big_stars} stars; the {n_gaps} dashed magenta tiles are documented gaps.</p>
</div>
</div>

<section id="map" class="stage" aria-labelledby="map-h">
<div class="stage-bar">
<h2 id="map-h" tabindex="-1">全景图 <span lang="en">The map</span></h2>
<fieldset class="viewsw"><legend class="vh">视图 <span lang="en">View</span></legend>
<div><input id="v-map" name="view" type="radio" value="map" checked><label for="v-map">图谱 <span lang="en">Map</span></label></div>
<div><input id="v-cover" name="view" type="radio" value="cover"><label for="v-cover">覆盖图 <span lang="en">Coverage</span></label></div>
<div><input id="v-list" name="view" type="radio" value="list"><label for="v-list">列表 <span lang="en">List</span></label></div>
</fieldset>
<p id="status" class="status" role="status" aria-live="polite">共 {n_listed} 个条目，另有 {n_gaps} 处缺口。<span lang="en">{n_listed} entries, plus {n_gaps} gaps.</span></p>
<div class="zoomer" role="group" aria-label="图标大小 Icon size" aria-describedby="howto" hidden>
<button type="button" class="zbtn" id="z-out"><span aria-hidden="true">−</span><span class="vh">图标变小 <span lang="en">Smaller icons</span></span></button>
<button type="button" class="zbtn zfit" id="z-fit">一屏总览 <span lang="en">Fit to screen</span></button>
<button type="button" class="zbtn" id="z-in"><span aria-hidden="true">+</span><span class="vh">图标变大 <span lang="en">Bigger icons</span></span></button>
</div>
</div>
<p class="nojs-note">筛选、缩放和详情需要 JavaScript。现在每个图标链接到条目的官网；选“列表”可以看到每个条目的说明，也可以下载 <a href="data/entries.csv" download>CSV</a>。<span lang="en">Filtering, zoom and details need JavaScript. Each icon links to the entry's website; choose List to read every description, or download the CSV.</span></p>
<details class="filters-wrap" open>
<summary>筛选 <span lang="en">Filters</span></summary>
<form id="filters" class="filters" role="search" aria-label="筛选条目 Filter entries">
<div class="f-q"><label for="q">关键词 <span lang="en">Keyword</span></label>
<input id="q" name="q" type="search" autocomplete="off" placeholder="名称或标签 Name, tag"></div>
<div><label for="region">地区 <span lang="en">Region</span></label>
<select id="region" name="region"><option value="">全部 All</option>{region_opts}</select></div>
<div><label for="who">服务人群 <span lang="en">Serves</span></label>
<select id="who" name="who"><option value="">全部 All</option>{who_opts}</select></div>
<div><label for="layer">生态层 <span lang="en">Layer</span></label>
<select id="layer" name="layer"><option value="">全部 All</option>{layer_opts}</select></div>
<fieldset class="f-checks"><legend class="vh">只看 <span lang="en">Only show</span></legend>
<div><input id="oss" name="oss" type="checkbox" value="1"><label for="oss">开源 <span lang="en">Open source</span></label></div>
<div><input id="live" name="live" type="checkbox" value="1"><label for="live">仍在运营 <span lang="en">Active</span></label></div>
<div><input id="gaps" name="gaps" type="checkbox" value="1"><label for="gaps">缺口 <span lang="en">Gaps</span></label></div>
</fieldset>
<div class="f-actions"><button type="reset" class="btn btn-quiet">清除 <span lang="en">Clear</span></button></div>
</form>
</details>
<div class="drillbar" hidden>
<button type="button" class="btn btn-quiet" id="drill-back">返回全图 <span lang="en">Back to the whole map</span></button>
<p class="drill-where" id="drill-where"></p>
<div class="drill-step"><button type="button" class="btn btn-quiet" id="drill-prev">上一类 <span lang="en">Previous</span></button>
<button type="button" class="btn btn-quiet" id="drill-next">下一类 <span lang="en">Next</span></button></div>
</div>
<div class="viewport" id="viewport" role="region" aria-label="全景图画布 Map canvas" tabindex="0">
<div class="canvas" id="canvas" data-z="l" data-units="{map_units}" style="--u:96px">
{wall}
</div>
<div class="cover" id="cover">
<h3 class="cover-h">覆盖图 <span lang="en">Coverage</span></h3>
<p class="reading">{reading}</p>
<p class="cov-lede">同样的条目按服务人群再排一遍：一个点是一个条目，斜线格是这张图还没收录的地方。选一个格子，右侧列出这一格的条目。<span lang="en">The same entries by who they serve: one dot per entry, hatched cells where this map has nothing yet. Choose a cell to list its entries in the side panel.</span></p>
<div class="board">
{grid}
</div>
<div class="key">
<p class="legend" aria-hidden="true"><span><i class="d"></i> 一个条目 <span lang="en">one entry</span></span>
<span><i class="d o"></i> 已停止或即将停止 <span lang="en">ended or ending</span></span>
<span><i class="d g"></i> 缺口 <span lang="en">gap</span></span>
<span><i class="sw"></i> 这张图还没有收录 <span lang="en">nothing listed yet</span></span></p>
<p>一个条目服务几类人，就在几列里各出现一次；人群按条目标签归类，没有标明特定人群的算作“通用”。{n_cells} 个格子里有 {empty_cells} 个是空的。空格只说明这张图还没收录，不代表世界上没有人在做。<span lang="en">An entry appears once in each column it serves; groups come from each entry's tags, and entries with no specific group count as cross-disability. {empty_cells} of {n_cells} cells are empty. An empty cell means this map lists nothing there yet, not that nobody works on it.</span></p>
<p>{bias}</p>
</div>
</div>
</div>
<div class="stage-foot" id="map-end" tabindex="-1">
<p class="sizekey"><span><span class="k k-l" aria-hidden="true"></span> <a href="#about-size">基石或活跃的大型开源 <span lang="en">cornerstone or big active open source</span></a></span>
<span><span class="k k-m" aria-hidden="true"></span> 其他条目 <span lang="en">other entries</span></span>
<span><span class="k k-g" aria-hidden="true"></span> 缺口 <span lang="en">gap</span></span>
<span><span class="k k-o" aria-hidden="true"></span> 已停止 <span lang="en">ended</span></span></p>
<p class="howto" id="howto"><span class="vh">点图标看详情。</span><kbd>+</kbd> <kbd>−</kbd> 调整图标大小，<kbd>0</kbd> 恢复默认 <span lang="en"><span class="vh">Choose an icon for details. </span>+ − change the icon size, 0 resets it</span></p>
</div>
</section>
<p class="asof">条目于 <time datetime="{checked}">{checked}</time> 全部人工核对过一遍，最近一次修订在 <time datetime="{modified}">{modified}</time>；GitHub 数据读取于 <time datetime="{stats_date}">{stats_date}</time>；共 {n_cats} 个大类、{n_subs} 个子类。<span lang="en">All entries were checked by hand on <time datetime="{checked}">{checked}</time> and last revised on <time datetime="{modified}">{modified}</time>; GitHub figures read on <time datetime="{stats_date}">{stats_date}</time>.</span> <a href="data/entries.csv" download>下载 CSV <span lang="en">Download CSV</span></a> <a href="data/entries.json" download>下载 JSON <span lang="en">Download JSON</span></a></p>

<section id="about" class="about" aria-labelledby="about-h">
<h2 id="about-h">关于这张图 <span lang="en">About this map</span></h2>
<div class="about-grid">
<div>
<h3>怎么读 <span lang="en">How to read it</span></h3>
<p>图谱按板块、大类和子类铺开，一个图标是一个条目。图谱随窗口宽度排开，不用左右滑动；可以调大或调小图标，窗口够大时也可以一屏看完整张图，或只放大一个大类看名称；选中图标，右侧会显示它的说明、地区、服务人群和链接。覆盖图是同一批条目的另一种排法：横排是生态的层，竖排是服务人群，每个点是一个条目，空心点表示已停止或即将停止，品红虚线圈是缺口；选一个格子，右侧列出这一格的条目。列表把所有条目连同说明按顺序排开。</p>
<p lang="en">The map lays entries out by zone, category and subcategory, one icon each. It is laid out to the width of the window, so it never scrolls sideways; make the icons bigger or smaller, fit the whole map in one screen when the window is big enough, or zoom into one category to read the names; choose an icon and the side panel shows its description, region, who it serves and its links. The coverage grid lays out the same entries another way: rows are layers of the ecosystem, columns are who it serves, each dot is an entry, hollow dots have ended or are ending and dashed magenta rings are gaps; choose a cell to list its entries in the side panel. The list shows every entry with its description, in order.</p>
<h3 id="about-size">图标大小怎么定 <span lang="en">How tile size is decided</span></h3>
<p>大图标有两个来源，其余条目一律同样大小，已停止的变灰、不放大。大小只说明它在这个领域里的分量，不评价好坏，也不是推荐。</p>
<p lang="en">Big tiles come from two sources; every other entry is the same size, and ended entries are grey and never enlarged. Size says how much weight an entry carries in the field. It is not a rating or a recommendation.</p>
<p><strong>基石名单</strong>（{n_corner} 个，人工挑选）：至少符合下面一条。<span lang="en"><strong>Cornerstones</strong> ({n_corner}, chosen by hand) meet at least one of these:</span></p>
<ul class="corner-list">{corner_list}</ul>
<p><strong>开源项目</strong>（另有 {n_oss} 个）：四条全部满足才放大。条目本身就是这个代码仓库，而不是大项目里的一个无障碍功能；仓库的描述或标签明确写着无障碍；近 12 个月有提交；GitHub 星数不少于 {big_stars}。星数读取于 {stats_date}。<span lang="en"><strong>Open-source projects</strong> ({n_oss} more) are enlarged only if all four hold: the entry is the repository itself, not one accessibility feature of a bigger project; the repository's description or topics say it is about accessibility; it had a commit in the last 12 months; and it has at least {big_stars} GitHub stars. Stars were read on {stats_date}.</span></p>
<h3>图标 <span lang="en">Icons</span></h3>
<p>图标是条目自己的网站图标或 GitHub 组织头像，归各自所有者所有，仅用于指称，来源见 <a href="icons/SOURCES.tsv">SOURCES.tsv</a>；没有图标的显示首字或缩写。缺口、法律、标准和政府机构不用图标。</p>
<p lang="en">Icons are each entry's own site icon or GitHub organisation avatar, owned by their owners and used only to identify them; see SOURCES.tsv. Entries without one show their initial or acronym. Gaps, laws, standards and government bodies have no icon.</p>
<h3>收录规则 <span lang="en">What gets listed</span></h3>
{rules}
<h3 id="about-method">数据怎么来的 <span lang="en">How the data was made</span></h3>
<p>条目的检索和整理、中英文说明和缺口调研，是在 AI 助手（Claude）的辅助下完成的：多个 AI 代理分头检索，22 处缺口另由两组代理做了红蓝队交叉验证，依据和裁定都公开在仓库里。每个条目都附了出处，但没有逐条人工复核，难免有错漏，欢迎<a href="{fix_form}">纠错</a>。</p>
<p lang="en">Finding and organising the entries, writing the Chinese and English descriptions and researching the gaps were done with an AI assistant (Claude): several AI agents searched in parallel, and two more groups of agents cross-checked the 22 gaps as red and blue teams; the evidence and the verdicts are public in the repository. Every entry cites a source, but not every entry has been checked by a person, so there will be mistakes: please <a href="{fix_form}">report them</a>.</p>
</div>
<div>
<h3>参与 <span lang="en">Contribute</span></h3>
{contrib}
<h3 id="about-a11y">无障碍说明 <span lang="en">Accessibility</span></h3>
<p>目标是符合 WCAG 2.2 AA。图谱里每个图标都是一个有名称的按钮，详情在侧栏里打开，按 <kbd>Esc</kbd> 关闭；每个大类前有“跳过本类”链接，键盘用户不必逐个经过。图谱在每种图标大小下都按窗口宽度重排，不会左右滚动，<kbd>+</kbd> <kbd>−</kbd> 调整图标大小；默认图标不小于 32 像素。图标在页面里的先后和画出来的一致（逐行从左到右），读屏和 <kbd>Tab</kbd> 键的顺序跟眼睛看到的一样。同样的内容在“列表”里按顺序排开。覆盖图是一张有行列标题的表格，每个格子都能用键盘选中。筛选结果会被播报。页面为深色模式、Windows 高对比度和减少动态效果写了样式，后两项还没在真机上测过。关闭 JavaScript 时，图谱和列表照样可读。</p>
<p lang="en">The target is WCAG 2.2 AA. Every icon on the map is a named button; details open in a side panel and close with Esc, and each category starts with a link to skip it. At every icon size the map is laid out to the width of the window, so it never scrolls sideways; + and − change the icon size, and default icons are at least 32 px. Tiles sit in the page in the order they are drawn, row by row, so screen readers and the Tab key follow what is seen. The List view has the same content in reading order. The coverage grid is a table with row and column headers, and every cell can be chosen from the keyboard. Filter results are announced. The page has styles for dark mode, Windows high contrast and reduced motion; the last two have not yet been tested on real devices. Without JavaScript the map and the list are still readable.</p>
<p>测过什么：目前的检查都是 2026 年 12 月在 Chromium 里用脚本做的，包括颜色对比度、页面结构和各种窗口宽度下的布局。还没有用 NVDA、JAWS、VoiceOver、TalkBack 等读屏软件实际测过，所以现在只能说部分符合。已知的限制：“一屏总览”时图标小于 24 像素，同样的条目在列表里有更大的点按区域；覆盖图在窄屏上要在自己的框里左右滚动。</p>
<p lang="en">What has been tested: so far every check was a script run in Chromium in December 2026, covering colour contrast, page structure and layout at many window widths. Nothing has been tested yet with a screen reader such as NVDA, JAWS, VoiceOver or TalkBack, so for now the page only partly conforms. Known limits: in Fit to screen the icons are smaller than 24 px, and the List view has the same entries with larger targets; on narrow screens the coverage grid scrolls sideways inside its own frame.</p>
<p>如果哪里用起来有障碍，请用<a href="{a11y_form}">无障碍问题表单</a>告诉我们（需要 GitHub 账号），也可以先看看<a href="{issues}">已有的 issue</a>。issue 是公开的：不必说明自己的残障情况，写清遇到了什么、用的什么设备就够了。<span lang="en">If anything here is hard to use, tell us with the <a href="{a11y_form}">accessibility issue form</a> (needs a GitHub account), or look at the <a href="{issues}">existing issues</a> first. Issues are public: you do not need to say anything about a disability, only what happened and what you were using.</span></p>
<h3 id="about-privacy">隐私 <span lang="en">Privacy</span></h3>
<p>这个页面不用 cookie，不做访问统计，也不从别的网站加载任何东西：脚本、样式和图标都放在这里，文字用你设备上的系统字体。只有一项设置存在你的浏览器里：上次用的视图（全景图、覆盖图或列表），不会发给任何人。页面托管在 GitHub Pages 上，GitHub 会为安全起见记录访问者的 IP 地址，见 <a href="https://docs.github.com/zh/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">GitHub 的说明</a>。点开条目的链接，就到了对方的网站，适用对方的规则。</p>
<p lang="en">This page uses no cookies and no analytics, and loads nothing from other sites: its script, styles and icons are served from here, and the text uses your device's own fonts. One setting is kept in your browser: the view you last used (map, coverage or list), and it is not sent anywhere. The page is hosted on GitHub Pages, and GitHub logs visitors' IP addresses for security; see <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection">GitHub's note</a>. Links to entries take you to their own sites, under their own rules.</p>
</div>
</div>
</section>
</main>
<footer class="foot">
<p>数据以 <a href="https://creativecommons.org/licenses/by/4.0/deed.zh-hans">CC BY 4.0</a> 发布；图标归各自所有者所有，不在此授权范围内。收录不代表背书。<a href="#about-a11y">无障碍说明</a>，<a href="#about-privacy">隐私</a>。<span lang="en">Data under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; icons belong to their owners and are not covered. Listing is not endorsement. <a href="#about-a11y">Accessibility statement</a>, <a href="#about-privacy">privacy</a>.</span></p>
</footer>

<dialog id="drawer" class="drawer" aria-labelledby="dw-title">
<div class="dw-bar"><button type="button" class="btn btn-quiet dw-back" hidden></button>
<button type="button" class="btn btn-quiet dw-close">关闭 <span lang="en">Close</span></button></div>
<div class="dw-head"><span class="dw-ic"></span><h2 id="dw-title" tabindex="-1"></h2></div>
<div class="dw-body"></div>
</dialog>
<div class="tip" id="tip" aria-hidden="true" hidden></div>
<script src="assets/atlas.js" defer></script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
