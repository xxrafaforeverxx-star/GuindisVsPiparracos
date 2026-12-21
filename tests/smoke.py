"""Real-browser regressions against the generated PWA, without external services."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
import os
import time
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        # Reproduce Cloudflare Pages canonical HTML redirects in every browser test.
        if self.path.split("?",1)[0] in ("/index.html","/menu-272.html"):
            self.send_response(308)
            self.send_header("Location","/")
            self.end_headers()
            return
        super().do_GET()

server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(Path("public").resolve())))
Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"

def wait_state(page, expression, timeout=30):
    # CDP evaluates the probe directly, without using eval inside the CSP-protected page.
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        if page.evaluate(expression): return
        time.sleep(.1)
    raise AssertionError('State not reached: '+expression)
with sync_playwright() as pw:
    executable=os.getenv("CHROMIUM_PATH")
    browser=pw.chromium.launch(headless=True, **({"executable_path":executable} if executable else {}))
    ctx=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    page=ctx.new_page()
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("console",lambda m: errors.append(m.text) if "Content Security Policy" in m.text and m.type=="error" else None)
    page.goto(url)
    page.wait_for_selector('[data-act="setup"]')
    assert page.evaluate("!navigator.audioSession || navigator.audioSession.type === 'ambient'")
    # New settings: toggle both, check persistence and mobile layout.
    page.locator('[data-act="settings"]').click()
    page.wait_for_selector('.gv-settings')
    assert page.locator('.gv-set-toggle').count()==2
    assert page.locator('.gv-set-install').is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.evaluate("document.querySelector('.gv-set-footer').getBoundingClientRect().bottom <= innerHeight")
    assert page.locator('[data-act="music"]').get_attribute("aria-pressed")=="true"
    page.locator('[data-act="music"]').click()
    assert page.locator('[data-act="music"]').get_attribute("aria-pressed")=="false"
    page.locator('[data-act="sound"]').click()
    assert page.locator('[data-act="sound"]').get_attribute("aria-pressed")=="false"
    page.reload()
    page.locator('[data-act="settings"]').click()
    assert page.locator('[data-act="music"]').get_attribute("aria-pressed")=="false"
    assert page.locator('[data-act="sound"]').get_attribute("aria-pressed")=="false"
    page.locator('[data-act="back"]').click()
    page.locator('[data-act="setup"]').first.click()
    malicious='<img src=x onerror=alert(1)>'
    page.locator('[data-name="0"]').fill(malicious[:24])
    page.locator('[data-name="1"]').fill("María")
    # Ensure no markup gets injected into the setup or later player cards.
    page.evaluate("music=false;sound=false;Math.random=()=>0.99999;save()")
    page.locator('[data-act="start"]').click()
    wait_state(page,"game && screen==='play'")
    page.evaluate("document.querySelector('.legend-reveal')?.royalClose?.(); game.drinkLedger={};game.current=31;game.scored=false;game.deck=[31,31,31,31];game.turn=0;render();save()")
    assert page.locator('#app img[src="x"]').count()==0
    before=page.evaluate("game.records[0].points")
    page.locator('[data-act="pass-card"]').click()
    page.locator('.gv-modal .gv-yes').click()
    assert page.evaluate("game.records[0].points")==before-1
    assert page.evaluate("drinkTotals()[0]")==1
    # Guard a card using a saved wildcard.
    page.evaluate("game.current=31;game.turn=0;game.scored=false;game.wild[0]=1;render();save()")
    page.locator('[data-act="pass-card"]').click()
    page.locator('.gv-shield-choice').click()
    wait_state(page,"game.wild[0]===0 && game.turn===1")
    assert page.evaluate("game.records[0].points")==before-1
    assert page.evaluate("drinkTotals()[0]")==1
    # Duel score: +3/-1 exactly once.
    page.evaluate("game.mode='classic';game.current=32;game.turn=0;game.scored=false;game.target=20;render();save()")
    page.locator('[data-act="arena"]').click()
    page.locator('[data-winner="0"]').click()
    assert page.evaluate("game.records[0].points")==before+2
    assert page.evaluate("game.records[1].points")==-1
    # Resume with validated data; verify the score stays intact.
    page.reload()
    page.locator('[data-act="resume"]').click()
    assert page.evaluate("game.records[0].points")==before+2
    assert page.evaluate("drinkTotals()[0]")==1
    page.evaluate("game.current=null;render();save()")
    page.wait_for_selector('.fp-final')
    assert 'PTS' in page.locator('.fp-score').inner_text()
    # Wait for the worker to finish installing the entire release, then test offline.
    wait_state(page,"navigator.serviceWorker.controller !== null", timeout=60)
    assert page.evaluate("""async () => {const names=await caches.keys();const key=names.find(n=>n.startsWith("guindis-v2.27.2-"));const cache=await caches.open(key);const r=await cache.match(location.origin+"/");return !!r && !r.redirected && !(await cache.match(location.origin+"/index.html"));}""")
    ctx.set_offline(True)
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector('[data-act="setup"]')
    page.goto(url+"index.html",wait_until="domcontentloaded")
    page.wait_for_selector('[data-act="setup"]')
    ctx.set_offline(False)
    # Corrupted state must not insert HTML and must not prevent starting a new game.
    page.evaluate("""localStorage.setItem('guindis-v1',JSON.stringify({names:['<svg/onload=alert(1)>','Test'],teams:['evil'],game:{players:['A','B'],deck:[31],current:31,turn:0,records:[{points:'<img src=x onerror=alert(1)>'}],target:'bad'}}))""")
    page.reload()
    page.locator('[data-act="resume"]').click()
    assert page.evaluate("game.records[0].points")==0
    assert page.locator('#app img[src="x"]').count()==0
    assert not errors, errors
    browser.close()
server.shutdown()
print("PASS: setup, valid/malformed storage, pass penalty, wildcard, duel, final screen, offline, CSP")
