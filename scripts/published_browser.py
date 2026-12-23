"""Browser smoke check against the public course and the production Editor.
Does not require an account or add any learner data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin
import json
from urllib.request import urlopen

ROOT = 'https://kubohiroya.github.io/turbowarp-plus-guides-component-design/'
OUT = Path('browser-evidence')
OUT.mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(viewport={'width':1440,'height':1000})
    page = context.new_page()
    page.on('pageerror', lambda e: print('Editor page error:', e, flush=True))
    page.goto(ROOT, wait_until='domcontentloaded')
    link = page.locator('a[href*="work%2Fsimplicity-4.0.sb3"]').first
    assert link.count(), 'first lesson link missing on public course'
    editor_url = link.get_attribute('href')
    print('Editor link:', editor_url, flush=True)
    page.goto(editor_url, wait_until='domcontentloaded', timeout=90000)
    review = page.get_by_role('button', name=re.compile('すべて有効にして実行|Enable all|Allow all'))
    run = page.get_by_role('button', name='実行画面を開く', exact=True)
    # Only the public course's own declared Kamishibai extension is involved.
    # The browser uses an isolated account-free context.
    for _ in range(90):
        if review.count() and review.first.is_visible():
            print('Confirm course extension review', flush=True)
            review.first.click()
        if len(context.pages) > 1:
            break
        if run.count() and run.first.is_visible() and run.first.is_enabled():
            run.first.click()
        page.wait_for_timeout(1000)
    assert len(context.pages) > 1, 'public Editor did not open stage'
    stage = context.pages[-1]
    stage.wait_for_load_state('domcontentloaded')
    stage.locator('canvas').first.wait_for(timeout=90000)
    # The course may autoplay or require a flag click. If the first line is not
    # already visible, start the project using the published stage control.
    expected = re.compile('星1個につき2点|ちょうどよいシンプルさ|必要なルール')
    def readable():
        return bool(expected.search(stage.locator('body').inner_text(timeout=3000)))
    for _ in range(15):
        if readable(): break
        stage.wait_for_timeout(1000)
    if not readable():
        flag = stage.locator('img[class*="green-flag_green-flag"]').first
        if flag.count(): flag.click()
    for _ in range(45):
        if readable(): break
        stage.wait_for_timeout(1000)
    stage.screenshot(path=str(OUT/'conversation.png'))
    (OUT/'conversation-body.txt').write_text(stage.locator('body').inner_text(),encoding='utf-8')
    print('Conversation body:',stage.locator('body').inner_text()[:1800],flush=True)
    assert readable(), 'expected conversation text not visible on the public stage'
    print('PASS first conversation', flush=True)
    context.close()
    browser.close()
