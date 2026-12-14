"""Check that every homepage_url / repo_url in data.yml responds.

Prints a report of failures. 401/403/429/503 are reported as "blocked" (often bot
protection, needs a manual look) rather than broken.

Python's bundled TLS fails on some servers (e.g. TLSV1_ALERT_PROTOCOL_VERSION), so any
connection-level error is retried once with the system curl before it counts as broken.

Usage: python3 -I scripts/check_urls.py > fragments/url-report.txt
"""
import concurrent.futures as cf
import os
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import yamlio  # noqa: E402

UA = "Mozilla/5.0 (compatible; a11y-landscape-linkcheck/0.1)"
CTX = ssl.create_default_context()


def encode(url):
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, urllib.parse.quote(parts.path, safe="/%:@"),
                                    parts.query, parts.fragment))


def fetch(url):
    url = encode(url)
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
                return r.status, r.geturl()
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (400, 403, 404, 405, 501):
                continue
            return e.code, url
        except Exception as e:  # noqa: BLE001
            if method == "HEAD":
                continue
            return curl_status(url) or (f"ERR {type(e).__name__}: {str(e)[:80]}", url)
    return "ERR", url


def curl_status(url):
    try:
        out = subprocess.run(["curl", "-sS", "-L", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "25",
                              "-A", UA, url], capture_output=True, text=True, timeout=40)
        code = int(out.stdout.strip() or 0)
    except (subprocess.SubprocessError, ValueError, OSError):
        return None
    return (code, url) if code else None


def main():
    data = yamlio.load(os.path.join(ROOT, "data.yml"))
    targets = []
    for c in data["categories"]:
        for s in c["subcategories"]:
            for it in s["items"]:
                for field in ("homepage_url", "repo_url"):
                    if it.get(field):
                        targets.append((it["name"], field, it[field]))
    results = []
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        futs = {ex.submit(fetch, u): (n, f, u) for n, f, u in targets}
        for fut in cf.as_completed(futs):
            n, f, u = futs[fut]
            status, final = fut.result()
            results.append((n, f, u, status, final))
    ok = [r for r in results if isinstance(r[3], int) and r[3] < 400]
    blocked = [r for r in results if r[3] in (401, 403, 429, 503)]
    broken = [r for r in results if r not in ok and r not in blocked]
    print(f"checked {len(results)} urls: ok {len(ok)}, blocked {len(blocked)}, broken {len(broken)}")
    for label, rows in (("BROKEN", broken), ("BLOCKED", blocked)):
        for n, f, u, st, _ in sorted(rows):
            print(f"{label}\t{st}\t{f}\t{n}\t{u}")


if __name__ == "__main__":
    main()
