"""teach 카드 HTML 넘침 검사 + (선택) 페이지별 1080x1350 PNG 저장.

usage:
  python3 check_and_export.py concept.html
  python3 check_and_export.py concept.html --png out_dir/
exit code 1 if any page overflows or a column is under 88% filled.
"""
import sys, pathlib, argparse
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("html")
ap.add_argument("--png", help="output folder for page PNGs")
ap.add_argument("--pdf", help="output PDF path (uses print CSS; A4 when html has class a4)")
a = ap.parse_args()

url = pathlib.Path(a.html).resolve().as_uri()
with sync_playwright() as pw:
    try:
        b = pw.chromium.launch()
    except Exception:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1600})
    pg.goto(url + "?check&all&export", wait_until="networkidle")
    pg.wait_for_function("window.__ready === true", timeout=20000)
    bad = pg.evaluate("window.__overflow")
    under = pg.evaluate("window.__underfill")
    n = pg.locator(".page").count()
    print(f"pages: {n}  overflow: {bad if bad else 'none'}")
    print(f"underfill(<88%, page.col): {under if under else 'none'}")
    if a.png:
        out = pathlib.Path(a.png); out.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            pg.locator(".page").nth(i).screenshot(path=str(out / f"page_{i+1:02d}.png"))
        print(f"saved {n} PNGs -> {out}")
    if a.pdf:
        p2 = b.new_page(); p2.goto(url, wait_until="networkidle")
        p2.wait_for_function("window.__ready === true", timeout=20000)
        p2.pdf(path=a.pdf, prefer_css_page_size=True, print_background=True)
        print(f"saved PDF -> {a.pdf}")
    b.close()
sys.exit(1 if (bad or under) else 0)
