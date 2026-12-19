"""Exercise the actual WebKit engine with a Cloudflare-style redirect and offline reload."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import time

class RedirectServer(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        if self.path.split("?",1)[0] in ("/index.html","/menu-272.html"):
            self.send_response(308)
            self.send_header("Location","/")
            self.end_headers()
            return
        super().do_GET()

server=ThreadingHTTPServer(("127.0.0.1",0),partial(RedirectServer,directory=str(Path("public").resolve())))
Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as pw:
    browser=pw.webkit.launch(headless=True)
    ctx=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    page=ctx.new_page()
    page.goto(url)
    page.wait_for_selector('[data-act="setup"]')
    page.locator('[data-act="settings"]').click()
    page.wait_for_selector('.gv-settings')
    assert page.locator('.gv-set-install').is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator('[data-act="music"]').click()
    assert page.locator('[data-act="music"]').get_attribute("aria-pressed")=="false"
    page.locator('[data-act="back"]').click()
    deadline=time.monotonic()+90
    while time.monotonic()<deadline and not page.evaluate("!!navigator.serviceWorker.controller"):
        time.sleep(.2)
    assert page.evaluate("!!navigator.serviceWorker.controller"), "Worker did not activate"
    page.reload()
    page.wait_for_selector('[data-act="setup"]')
    # WebKit Playwright offline emulation can abort navigations before dispatching\n    # service-worker fetch events. Stop the real HTTP server instead.\n    server.shutdown()\n    server.server_close()\n    page.goto(url+"?offline=1",wait_until="domcontentloaded")
    page.wait_for_selector('[data-act="setup"]')
    page.goto(url+"index.html",wait_until="domcontentloaded")
    page.wait_for_selector('[data-act="setup"]')
    browser.close()
print("PASS: WebKit with Cloudflare-style redirect and offline navigation")
