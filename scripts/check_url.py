"""Data check: can a script reach this URL? Prints status, size, content type and time.
Usage: python scripts/check_url.py <url> [save_path]"""
import sys, time
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
           "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
           "Accept-Language": "en-US,en;q=0.9"}
url = sys.argv[1]
start = time.perf_counter()
try:
    r = requests.get(url, headers=HEADERS, timeout=90, stream=True)
    data = r.content
    print(f"HTTP {r.status_code} | {len(data):,} bytes | {r.headers.get('Content-Type')} | {time.perf_counter() - start:.1f}s | {url}")
    if len(sys.argv) > 2 and r.ok:
        open(sys.argv[2], "wb").write(data)
except Exception as e:
    print(f"FAILED {type(e).__name__}: {str(e)[:150]} | {time.perf_counter() - start:.1f}s | {url}")
