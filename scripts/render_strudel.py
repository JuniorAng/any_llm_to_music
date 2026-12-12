#!/usr/bin/env python3
"""Headless-render a Strudel pattern to WAV (blob-capture mode)."""
import base64
import sys
import urllib.parse
import time
from playwright.sync_api import sync_playwright

code = sys.argv[1]
secs = sys.argv[2] if len(sys.argv) > 2 else '30'
out = sys.argv[3] if len(sys.argv) > 3 else '/tmp/strudel-sketch.wav'
url = ('http://localhost:3000/render.html?code=' + urllib.parse.quote(code)
       + '&secs=' + secs)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(accept_downloads=True)
    page = ctx.new_page()
    page.on('pageerror', lambda e: print('[PAGEERROR]', str(e)[:400]))

    page.goto(url, wait_until='domcontentloaded')
    deadline = time.time() + 300
    while time.time() < deadline:
        st = page.evaluate("document.getElementById('status').textContent")
        if 'DONE' in st or 'ERROR' in st:
            break
        time.sleep(3)
    print('final status:', page.evaluate("document.getElementById('status').textContent"))
    b64 = page.evaluate('window.__wavB64 || ""')
    if b64:
        data = base64.b64decode(b64)
        with open(out, 'wb') as f:
            f.write(data)
        print('SAVED:', out, len(data), 'bytes')
    else:
        print('NO WAV CAPTURED')
    browser.close()
