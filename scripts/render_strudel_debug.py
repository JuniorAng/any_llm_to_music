#!/usr/bin/env python3
"""Debug render: print all console + status text, wait, then report."""
import sys
import urllib.parse
import time
from playwright.sync_api import sync_playwright

code = sys.argv[1]
secs = sys.argv[2] if len(sys.argv) > 2 else '30'
url = ('http://localhost:3000/render.html?code=' + urllib.parse.quote(code)
       + '&secs=' + secs)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(accept_downloads=True)
    page = ctx.new_page()
    page.on('console', lambda m: print('[page]', m.text[:400]))
    page.on('pageerror', lambda e: print('[PAGEERROR]', str(e)[:500]))
    dl_seen = {}
    page.on('download', lambda d: dl_seen.setdefault('dl', d))
    page.goto(url, wait_until='domcontentloaded')
    for i in range(60):
        time.sleep(5)
        st = page.evaluate("document.getElementById('status').textContent")
        print(f'[{i*5}s] status: {st}')
        if 'DONE' in st or 'ERROR' in st or dl_seen:
            break
    if dl_seen:
        d = dl_seen['dl']
        d.save_as('/tmp/lofi_sketch.wav')
        print('SAVED /tmp/lofi_sketch.wav |', d.suggested_filename)
    else:
        print('NO DOWNLOAD. final status:', page.evaluate("document.getElementById('status').textContent"))
    browser.close()
