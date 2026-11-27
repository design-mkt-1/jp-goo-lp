"""One check for the whole UK page, no real request leaves the machine.

  python tools/check.py            (serves the repo itself on a free port)

1. Smoke: 390, 320 and 1440 wide, no console error, no horizontal scroll,
   the offer and the wheel are inside the first screen, controls 44px.
2. Links: after the spin, CLAIM BONUS and the main button open sign-up on
   jack-pot-uk.top with the btag; Log in opens the casino.

Needs: pip install playwright && python -m playwright install chromium
"""
import functools
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CASINO = 'https://jack-pot-uk.top/en'
SIGNUP = CASINO + '?modal=signUp&btag=3217_14252_996c8bda-a492-4e60-8c89-69ad9319434d'

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, 'http://127.0.0.1:%d/' % httpd.server_address[1]



def main():
    httpd, url = serve()
    fails = []
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # 1. smoke
        for w, h in ((390, 844), (320, 568), (1440, 900)):
            page = browser.new_page(viewport={'width': w, 'height': h})
            errors = []
            page.on('console', lambda m: m.type == 'error' and errors.append(m.text))
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(url)
            page.wait_for_load_state('networkidle')
            scroll = page.evaluate('document.documentElement.scrollWidth - innerWidth')
            offer = page.locator('#offer').bounding_box()
            wheel = page.locator('#wheel').bounding_box()
            if errors: fails.append('%d: console %s' % (w, errors))
            if scroll > 0: fails.append('%d: horizontal scroll %dpx' % (w, scroll))
            if offer['y'] + offer['height'] > h: fails.append('%d: offer below the fold' % w)
            if wheel['y'] > h / 2: fails.append('%d: wheel starts below half the screen' % w)
            small = page.evaluate('''[...document.querySelectorAll('button, a[href], .consent')]
                .filter(e => e.offsetParent)
                .map(e => [e.textContent.trim().slice(0, 20) || e.getAttribute('aria-label'), e.getBoundingClientRect().height])
                .filter(([, h]) => h < 44)''')
            if small: fails.append('%d: controls under 44px %s' % (w, small))
            page.close()

        # 2. win dialog: CLAIM BONUS and Log in go to the UK casino
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        page.goto(url)
        page.wait_for_load_state('networkidle')
        page.click('#spin')
        page.wait_for_selector('#win[open]', timeout=8000)
        if page.get_attribute('#claim', 'href') != SIGNUP: fails.append('claim href %r' % page.get_attribute('#claim', 'href'))
        if page.get_attribute('.hbtn--login', 'href') != CASINO: fails.append('login href')
        page.route(CASINO + '/**', lambda r: r.fulfill(body='casino'))
        page.click('#win [data-close]')
        page.click('#spin')   # after the spin the main button goes to sign-up too
        page.wait_for_url(SIGNUP, timeout=5000)
        page.close()
        browser.close()
    httpd.shutdown()

    for f in fails: print('FAIL', f)
    print('all checks passed' if not fails else '%d failure(s)' % len(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
