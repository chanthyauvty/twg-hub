#!/usr/bin/env python3
# Build the GitHub Pages copy of the Hub from ../Index.html (the Apps Script page).
# The page is the same; only HUB_API_URL is filled in, plus the install (PWA) tags. Run after every change:
#   python3 github-pages/build.py && cd github-pages && git add -A && git commit -m "update" && git push
import base64, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://script.google.com/macros/s/AKfycbxozkyK0VtM8IPLhBGFX8mc7cN0Txsi_G6KTZRFt69Xep1YslOeOl28vpqqR1SAMY8-/exec"
src = open(os.path.join(HERE, "..", "Index.html"), encoding="utf-8").read()
assert src.count('var HUB_API_URL="";') == 1
out = src.replace('var HUB_API_URL="";', 'var HUB_API_URL="' + API + '";')
head = ('<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#0f2a4a">\n'
        '<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-180.png">\n'
        '<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="បច្ចេកទេសជីវវិទ្យា">\n')
out = out.replace('<title>', head + '<title>', 1)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
# app icons from the Hub's leaf emblem (HUB_LOGO in the page), full-bleed square: phones apply their own rounded mask.
# Rendered with headless Chrome (sips can't read SVG), then resized with sips.
import urllib.parse, tempfile
m = re.search(r'var HUB_LOGO="data:image/svg\+xml,([^"]+)"', src)
svg = urllib.parse.unquote(m.group(1)).replace(' rx=\'15\'', ' rx=\'0\'')
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
with tempfile.TemporaryDirectory() as tmp:
    page = os.path.join(tmp, "icon.html")
    open(page, "w").write('<html><body style="margin:0;overflow:hidden">' + svg.replace('<svg ', '<svg width="512" height="512" style="display:block" ', 1) + '</body></html>')
    big = os.path.join(HERE, "icon-512.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=512,512", "--screenshot=" + big, "file://" + page], check=True, capture_output=True)
for size in (192, 180):
    subprocess.run(["sips", "-z", str(size), str(size), big, "--out", os.path.join(HERE, "icon-%d.png" % size)], check=True, capture_output=True)
print("built index.html (%d KB) + icons" % (len(out.encode()) // 1024))
