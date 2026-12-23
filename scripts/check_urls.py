"""Check that every homepage_url / repo_url in data.yml responds.

Prints a report of failures in three groups:
- BROKEN: the server answered and the page is gone or wrong (404, 410, 402, 5xx), the name
  does not resolve, or the certificate is invalid. These need a fix in data.yml.
- UNREACHABLE: no answer in time (timeouts, resets, refused connections). The site may be
  down, or only unreachable from where the check runs: sites in China often time out from
  GitHub's US servers. A link that stays here for weeks is worth a look.
- BLOCKED: the server turned the script away (401, 403, 406, 412, 418, 429, 503, 567, 999),
  usually bot protection. Open these in a browser before changing anything.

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


BLOCKED_CODES = {401, 403, 406, 412, 418, 429, 503, 567, 999}
NO_ANSWER = ("timed out", "timeout", "connection reset", "connection refused", "remote end closed",
             "eof occurred", "connection aborted", "network is unreachable")


def group(status):
    if isinstance(status, int):
        return "ok" if status < 400 else "blocked" if status in BLOCKED_CODES else "broken"
    return "unreachable" if any(k in str(status).lower() for k in NO_ANSWER) else "broken"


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
    groups = {g: [r for r in results if group(r[3]) == g] for g in ("ok", "broken", "unreachable", "blocked")}
    print(f"checked {len(results)} urls: " + ", ".join(f"{g} {len(rows)}" for g, rows in groups.items()))
    for g in ("broken", "unreachable", "blocked"):
        for n, f, u, st, _ in sorted(groups[g], key=lambda r: (r[0], r[1])):
            print(f"{g.upper()}\t{st}\t{f}\t{n}\t{u}")


if __name__ == "__main__":
    main()
