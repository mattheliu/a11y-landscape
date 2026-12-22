"""Fetch each item's own icon (where it has one) into icons/<slug>.png.

The icons are trademarks of their owners and are used only to identify the item.
They are NOT covered by the CC BY 4.0 data licence. icons/SOURCES.tsv records where
each icon came from.

Rules (conservative on purpose):
- Only the item's own icon. No icon when the homepage is a page on a host shared
  with other items (the icon would be the publisher's, e.g. Apple, W3C), or on a
  hosting/store/paper platform (GitHub, app stores, arXiv, ...).
- No icons for gaps, laws or standards (documents have no icon of their own; the
  site icon would be the publisher's), and none from government or
  intergovernmental sites (national emblems and UN/WHO emblems have legal use
  restrictions) or from standards bodies with restrictive logo policies.
- GitHub: only the avatar of an *organisation* whose login matches the item name,
  and not a company account (that avatar is the publisher's logo). Personal
  accounts are skipped (their avatar may be a person's photo).
- Icons used by 3+ unrelated sites are dropped as platform defaults.
- Everything is rasterised to PNG (max 128 px); no third-party SVG is served.
- icons/OVERRIDES.tsv: `slug<TAB>skip<TAB>reason` or `slug<TAB>https://...<TAB>reason`.
  URL overrides are the item's own icon found elsewhere: its app's icon in an app store, its
  extension's icon, or a logo file in its own repository.

Usage: python3 -I scripts/fetch_icons.py <download_dir> [--only slugs.txt]
       (download_dir must be a separate directory for untrusted downloads)
       --only refreshes just the listed slugs and keeps every other icon and SOURCES row as it is.
"""
import concurrent.futures as cf
import hashlib
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402
from merge_fragments import GAPS_CATEGORY, norm_name, tokens  # noqa: E402

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Safari/605.1.15"
META = b"\n@@curl-meta@@ "
MAX_PX, MIN_PX = 128, 32
SKIP_KINDS = {"gap", "law", "standard"}
GOV = re.compile(r"(\.gov(\.[a-z]{2})?|\.gob\.[a-z]{2}|\.gouv\.fr|\.gc\.ca|^canada\.ca|\.go\.(jp|kr)|"
                 r"\.gv\.at|\.bund\.de|\.admin\.ch|\.europa\.eu|\.mil|\.int)$")
RESTRICTED = {"un.org", "unicef.org", "unesco.org", "undp.org", "ilo.org", "worldbank.org",
              "w3.org", "iso.org", "iec.ch", "etsi.org", "cencenelec.eu", "ieee.org", "gov.cn"}
PLATFORMS = {"github.com", "gitlab.com", "gitlab.gnome.org", "codeberg.org", "gitee.com", "gitcode.com", "sourceforge.net", "udacity.com", "coursera.org", "edx.org",
             "bitbucket.org", "apps.apple.com", "play.google.com", "chromewebstore.google.com",
             "chrome.google.com", "addons.mozilla.org", "microsoftedge.microsoft.com",
             "marketplace.visualstudio.com", "figma.com", "npmjs.com", "pypi.org", "arxiv.org", "doi.org",
             "dl.acm.org", "huggingface.co", "zenodo.org", "kaggle.com", "medium.com", "youtube.com",
             "sites.google.com", "notion.site", "linkedin.com", "x.com", "twitter.com", "facebook.com",
             "docs.google.com", "store.steampowered.com", "itch.io", "kickstarter.com", "indiegogo.com",
             "apps.microsoft.com", "f-droid.org", "flathub.org", "snapcraft.io", "readthedocs.io",
             "web.archive.org", "researchgate.net", "semanticscholar.org", "link.springer.com",
             "sciencedirect.com", "nature.com", "cordis.europa.eu", "wikipedia.org", "amazon.com"}


def host_of(url):
    return (urllib.parse.urlsplit(url).hostname or "").lower().removeprefix("www.")


def on(host, domains):
    return any(host == d or host.endswith("." + d) for d in domains)


def is_root(url):
    path = urllib.parse.urlsplit(url).path
    return re.fullmatch(r"/?([a-z]{2}(-[a-zA-Z]{2,4})?/?)?(index\.html?)?", path) is not None


def curl(url, out=None, max_bytes=2_000_000, timeout=20):
    """Return (http_code, effective_url, body_bytes_or_None)."""
    cmd = ["curl", "-sS", "-L", "--max-time", str(timeout), "--max-filesize", str(max_bytes),
           "-A", UA, "-H", "Accept-Language: zh-CN,zh;q=0.9,en;q=0.8",
           "-w", META.decode() + "%{http_code} %{url_effective}", "-o", out or "-", url]
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout + 10)
    except subprocess.SubprocessError:
        return 0, url, None
    cut = p.stdout.rfind(META)
    if cut < 0:
        return 0, url, None
    body = None if out else p.stdout[:cut]
    m = re.match(r"(\d{3}) (\S+)", p.stdout[cut + len(META):].decode("utf-8", "replace").strip())
    if not m:
        return 0, url, body
    return int(m.group(1)), m.group(2), body


class LinkParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "link":
            a = {k.lower(): (v or "") for k, v in attrs}
            self.links.append(a)


def candidates_from_html(body, base):
    p = LinkParser()
    try:
        p.feed(body.decode("utf-8", "replace")[:600_000])
    except Exception:  # noqa: BLE001
        return [], None
    out, manifest = [], None
    for a in p.links:
        rel = a.get("rel", "").lower().split()
        href = a.get("href", "").strip()
        if not href or href.startswith("data:"):
            continue
        url = urllib.parse.urljoin(base, href)
        if "manifest" in rel:
            manifest = url
        if "mask-icon" in rel or not any(r in ("icon", "apple-touch-icon", "apple-touch-icon-precomposed") for r in rel):
            continue
        typ = a.get("type", "").lower()
        sizes = [int(x) for x in re.findall(r"(\d+)x\d+", a.get("sizes", ""))]
        if typ == "image/svg+xml" or re.search(r"\.svg(\?|$)", href, re.I):
            score = 1000
        elif "apple-touch-icon" in " ".join(rel):
            score = max(sizes or [180])
        else:
            score = max(sizes or [32 if re.search(r"\.ico(\?|$)", href, re.I) else 48])
        out.append((score, url))
    return out, manifest


def candidates_from_manifest(url, dl):
    code, final, body = curl(url, max_bytes=300_000)
    if code != 200 or not body:
        return []
    try:
        data = json.loads(body.decode("utf-8", "replace"))
    except ValueError:
        return []
    out = []
    for ic in data.get("icons", []) if isinstance(data, dict) else []:
        if not isinstance(ic, dict) or not ic.get("src") or "maskable" in str(ic.get("purpose", "")):
            continue
        sizes = [int(x) for x in re.findall(r"(\d+)x\d+", str(ic.get("sizes", "")))]
        out.append((min(max(sizes or [64]), 512), urllib.parse.urljoin(final, ic["src"])))
    return out


def sniff(path):
    with open(path, "rb") as f:
        head = f.read(512)
    if head.startswith(b"\x89PNG"):
        return "png"
    if head.startswith(b"\xff\xd8"):
        return "jpg"
    if head[:4] in (b"GIF8",):
        return "gif"
    if head[:4] == b"\x00\x00\x01\x00":
        return "ico"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if b"<svg" in head.lower() or (head.lstrip().startswith(b"<?xml") and b"<svg" in open(path, "rb").read(4096).lower()):
        return "svg"
    return None


def px(path):
    p = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True)
    w = re.search(r"pixelWidth: (\d+)", p.stdout)
    h = re.search(r"pixelHeight: (\d+)", p.stdout)
    return (int(w.group(1)), int(h.group(1))) if w and h else (0, 0)


def to_png(src, kind, dst, workdir):
    """Rasterise/convert src into a PNG at dst (max MAX_PX). Returns original pixel size or None."""
    if kind == "svg":
        subprocess.run(["qlmanage", "-t", "-s", str(MAX_PX), "-o", workdir, src], capture_output=True, timeout=60)
        out = os.path.join(workdir, os.path.basename(src) + ".png")
        if not os.path.exists(out):
            return None
        shutil.move(out, dst)
        return (MAX_PX, MAX_PX)
    tmp = dst + ".tmp.png"
    subprocess.run(["sips", "-s", "format", "png", src, "--out", tmp], capture_output=True, timeout=60)
    if not os.path.exists(tmp):
        return None
    w, h = px(tmp)
    if min(w, h) < MIN_PX:
        os.remove(tmp)
        return (w, h) if w else None
    if max(w, h) > MAX_PX:
        subprocess.run(["sips", "-Z", str(MAX_PX), tmp], capture_output=True, timeout=60)
    shutil.move(tmp, dst)
    return (w, h)


def try_download(url, slug, dl, tag):
    raw = os.path.join(dl, f"{slug}.{tag}.raw")
    code, final, _ = curl(url, out=raw, max_bytes=1_000_000)
    if code != 200 or not os.path.exists(raw) or os.path.getsize(raw) < 64:
        return None
    kind = sniff(raw)
    if not kind:
        return None
    src = raw + "." + kind
    os.replace(raw, src)
    dst = os.path.join(dl, f"{slug}.{tag}.png")
    size = to_png(src, kind, dst, dl)
    if not size or not os.path.exists(dst):
        return None
    return {"png": dst, "url": final, "kind": kind, "size": f"{size[0]}x{size[1]}"}


GH_TYPES = {}


def gh_type(login, dl):
    path = os.path.join(dl, "gh-types.json")
    if not GH_TYPES and os.path.exists(path):
        GH_TYPES.update(json.load(open(path)))
    if login.lower() in GH_TYPES:
        return GH_TYPES[login.lower()]
    for _ in range(3):
        p = subprocess.run(["gh", "api", f"users/{login}", "--jq", ".type"], capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            GH_TYPES[login.lower()] = p.stdout.strip()
            break
        if "Not Found" in p.stderr:
            GH_TYPES[login.lower()] = "NotFound"
            break
    return GH_TYPES.get(login.lower(), "Unknown")


def gh_owner(url):
    u = urllib.parse.urlsplit(url or "")
    if (u.hostname or "").lower() not in ("github.com", "www.github.com"):
        return None
    parts = [p for p in u.path.split("/") if p]
    return parts[0] if parts else None


# Company accounts: their avatar is the publisher's logo, not the project's own icon.
CORPORATE_OWNERS = {"microsoft", "google", "google-research", "googlechrome", "github", "apple", "facebook",
                    "facebookresearch", "meta", "amazon", "aws", "awslabs", "ibm", "adobe", "cvs-health",
                    "salesforce", "intel", "nvidia", "alibaba", "tencent", "baidu", "huawei", "samsung", "sap"}


def owner_matches(owner, name):
    if owner.lower() in CORPORATE_OWNERS:
        return False
    o = re.sub(r"[^a-z0-9]", "", owner.lower())
    compact = re.sub(r"[^a-z0-9]", "", norm_name(name.encode("ascii", "ignore").decode()))
    if len(o) >= 3 and (o in compact or (len(compact) >= 4 and compact in o)):
        return True
    return any(len(t) >= 4 and t in o for t in tokens(name))


def plan(item, cat, host_count):
    """Return (strategy, reason). strategy: 'site', 'github:<owner>', or None."""
    a = (item.get("extra") or {}).get("annotations") or {}
    if cat == GAPS_CATEGORY or a.get("kind") in SKIP_KINDS:
        return None, f"kind {a.get('kind') or 'gap'}"
    url = item["homepage_url"]
    host = host_of(url)
    owner = gh_owner(url) or gh_owner(item.get("repo_url"))
    gh = f"github:{owner}" if owner and owner_matches(owner, item["name"]) else None
    if GOV.search(host) or on(host, RESTRICTED):
        return None, "government / intergovernmental / restricted-logo host"
    if on(host, PLATFORMS):
        return gh, "platform host" if not gh else "github org"
    if host_count[host] > 1 and not is_root(url):
        return gh, "shared host, not the item's own site"
    return "site", ("site" + (f"+{gh}" if gh else ""))


def fetch_site(item, slug, dl):
    url = item["homepage_url"]
    code, final, body = curl(url, max_bytes=1_500_000)
    cands = []
    if code == 200 and body:
        cands, manifest = candidates_from_html(body, final)
        if manifest and max([s for s, _ in cands] or [0]) < 128:
            cands += candidates_from_manifest(manifest, dl)
    base = final if code else url
    origin = "{0.scheme}://{0.netloc}/".format(urllib.parse.urlsplit(base))
    cands += [(170, origin + "apple-touch-icon.png"), (31, origin + "favicon.ico")]
    seen = set()
    for i, (_, cu) in enumerate(sorted(cands, key=lambda c: -c[0])):
        if cu in seen or not cu.startswith(("http://", "https://")):
            continue
        seen.add(cu)
        got = try_download(cu, slug, dl, f"s{i}")
        if got:
            return got
        if len(seen) >= 6:
            break
    return None


def fetch_github(owner, slug, dl):
    if gh_type(owner, dl) != "Organization":
        return None
    got = try_download(f"https://avatars.githubusercontent.com/{owner}?s={MAX_PX}", slug, dl, "gh")
    if got and got["size"] == "420x420":
        return None  # GitHub's generated identicon (ignores ?s=), not a real icon
    if got:
        got["url"] = f"https://github.com/{owner} (organisation avatar)"
    return got


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    dl = os.path.abspath(sys.argv[1])
    only = None
    if "--only" in sys.argv:
        with open(sys.argv[sys.argv.index("--only") + 1], encoding="utf-8") as f:
            only = {line.strip() for line in f if line.strip() and not line.startswith("#")}
    os.makedirs(dl, exist_ok=True)
    icons_dir = os.path.join(ROOT, "icons")
    os.makedirs(icons_dir, exist_ok=True)
    overrides = {}
    ov_path = os.path.join(icons_dir, "OVERRIDES.tsv")
    if os.path.exists(ov_path):
        for line in open(ov_path, encoding="utf-8"):
            if line.strip() and not line.startswith("#"):
                slug, action, *rest = line.rstrip("\n").split("\t")
                overrides[slug] = action

    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    items = [(c["name"], it) for c in data["categories"] for s in c["subcategories"] for it in s["items"]]
    host_count = {}
    for _, it in items:
        h = host_of(it["homepage_url"])
        host_count[h] = host_count.get(h, 0) + 1

    def work(entry):
        cat, it = entry
        slug = it["logo"][:-4]
        if overrides.get(slug) == "skip":
            return slug, it, None, "override: skip"
        if overrides.get(slug, "").startswith("http"):
            return slug, it, try_download(overrides[slug], slug, dl, "ov"), "override url"
        strategy, reason = plan(it, cat, host_count)
        got = None
        if strategy == "site":
            got = fetch_site(it, slug, dl)
            owner = gh_owner(it["homepage_url"]) or gh_owner(it.get("repo_url"))
            if not got and owner and owner_matches(owner, it["name"]):
                got = fetch_github(owner, slug, dl)
        elif strategy and strategy.startswith("github:"):
            got = fetch_github(strategy.split(":", 1)[1], slug, dl)
        return slug, it, got, reason

    if only is not None:
        missing = only - {it["logo"][:-4] for _, it in items}
        if missing:
            sys.exit(f"--only lists unknown slugs: {sorted(missing)}")
        items = [(c, it) for c, it in items if it["logo"][:-4] in only]
    results = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(work, items):
            results.append(r)
    json.dump(GH_TYPES, open(os.path.join(dl, "gh-types.json"), "w"))

    # drop platform defaults: same image on 3+ unrelated hosts
    by_hash = {}
    for slug, it, got, _ in results:
        if got:
            got["sha"] = hashlib.sha256(open(got["png"], "rb").read()).hexdigest()
            by_hash.setdefault(got["sha"], set()).add(host_of(got["url"].split(" ")[0]))
    rows, kept, dropped = [], set(), []
    for slug, it, got, reason in results:
        if got and len(by_hash[got["sha"]]) >= 3 and not reason.startswith("override"):
            dropped.append((slug, got["url"]))
            got = None
            reason = "dropped: same icon on 3+ sites (platform default)"
        if got:
            shutil.copyfile(got["png"], os.path.join(icons_dir, slug + ".png"))
            kept.add(slug + ".png")
            rows.append([slug, it["name"], got["url"], got["kind"], got["size"], reason])
        else:
            rows.append([slug, it["name"], "", "", "", reason])
    if only is not None:  # keep everything outside the list exactly as it was
        done = {r[0] for r in rows}
        with open(os.path.join(icons_dir, "SOURCES.tsv"), encoding="utf-8") as f:
            old = [line.rstrip("\n").split("\t") for line in f if not line.startswith("#")][1:]
        rows += [r for r in old if r[0] not in done]
        kept |= {r[0] + ".png" for r in old if r[0] not in done and r[2]}
        for slug in only - {k[:-4] for k in kept}:
            p = os.path.join(icons_dir, slug + ".png")
            if os.path.exists(p):
                os.remove(p)
    else:
        for f in os.listdir(icons_dir):
            if f.endswith(".png") and f not in kept:
                os.remove(os.path.join(icons_dir, f))
    with open(os.path.join(icons_dir, "SOURCES.tsv"), "w", encoding="utf-8") as f:
        f.write("# Icons are trademarks of their owners, used only to identify the item; not covered by CC BY 4.0.\n")
        f.write("slug\tname\ticon_source\tformat\toriginal_px\tnote\n")
        for r in sorted(rows):
            f.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
    if only is not None:
        mine = [r for r in rows if r[0] in only]
        failed = sorted(r[0] for r in mine if not r[2] and r[5] != "override: skip")
        print(f"icons: {sum(1 for r in mine if r[2])} of {len(only)} listed fetched, {len(kept)} in total"
              + (f"; failed (network hiccups are common, run again): {failed}" if failed else ""))
    else:
        print(f"icons: {len(kept)} of {len(items)} items; dropped as platform defaults: {len(dropped)}")


if __name__ == "__main__":
    main()
