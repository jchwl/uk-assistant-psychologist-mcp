"""Check that every URL in resources.json resolves without dead/soft-404 pages.

Uses only the Python standard library so it runs cleanly with no extra packages.
Exit code is 0 when all links succeed, or 1 if any link fails.
"""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

RESOURCES_PATH = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "ap_resources_mcp"
    / "resources.json"
)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
TIMEOUT_SECONDS = 15
MAX_WORKERS = 6
RETRY_DELAY_SECONDS = 1.5

DEAD_URL_MARKERS = ("websiteunavailable", "/404", "page-not-found")
SOFT_404_TITLE_RE = re.compile(r"\b404\b|page not found", re.IGNORECASE)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


def _check_once(entry: dict, ctx: ssl.SSLContext) -> tuple[bool, str]:
    url = entry["url"]
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS, context=ctx) as resp:
        status = getattr(resp, "status", 200)
        final_url = resp.geturl()
        body = resp.read(32768).decode("utf-8", errors="ignore")

    if status >= 400:
        return False, f"HTTP {status}"

    final_path = urllib.parse.urlsplit(final_url).path.lower()
    for marker in DEAD_URL_MARKERS:
        if marker in final_path:
            return False, f"dead redirect -> {final_url}"

    match = TITLE_RE.search(body)
    if match:
        title = re.sub(r"\s+", " ", match.group(1)).strip()
        if SOFT_404_TITLE_RE.search(title):
            return False, f"soft-404 title: {title!r}"

    return True, f"HTTP {status}"


def check_entry(entry: dict) -> tuple[str, bool, str, str]:
    ctx = ssl.create_default_context()
    last_detail = ""
    for attempt in range(2):
        try:
            ok, detail = _check_once(entry, ctx)
            if ok:
                return entry["id"], True, detail, entry["url"]
            last_detail = detail
            # Do not retry definitive soft-404 or 4xx responses except 429.
            if not detail.startswith("HTTP 429") and not detail.startswith("HTTP 5"):
                return entry["id"], False, detail, entry["url"]
        except urllib.error.HTTPError as exc:
            last_detail = f"HTTP {exc.code}"
            if exc.code not in (429, 500, 502, 503, 504):
                return entry["id"], False, last_detail, entry["url"]
        except Exception as exc:  # noqa: BLE001 - report any network/SSL/timeout failure
            last_detail = str(exc)

        if attempt == 0:
            time.sleep(RETRY_DELAY_SECONDS)

    return entry["id"], False, last_detail, entry["url"]


def main() -> int:
    resources = json.loads(RESOURCES_PATH.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = list(pool.map(check_entry, resources))

    ok_count = 0
    for resource_id, ok, detail, url in results:
        status_label = "OK" if ok else "FAIL"
        if ok:
            ok_count += 1
        print(f"{status_label:<4} {resource_id} ({detail}) {url}")

    total = len(results)
    print(f"\n{ok_count}/{total} links OK")
    return 0 if ok_count == total else 1


if __name__ == "__main__":
    sys.exit(main())
