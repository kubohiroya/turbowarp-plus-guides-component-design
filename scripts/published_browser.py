"""Browser smoke check against the public course and the production Editor.
Does not require an account or add any learner data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import re
import json
import os
from urllib.request import urlopen

ROOT = 'https://kubohiroya.github.io/turbowarp-plus-guides-component-design/'
OUT = Path('browser-evidence')
OUT.mkdir(exist_ok=True)
UNITS = json.loads(Path('story/course.json').read_text())['lessons']
PART = int(os.environ.get('PART', '1'))
assert 1 <= PART <= 3
SELECTED = UNITS[(PART-1)*5:PART*5]

def check(browser, unit):
    ident = unit['id']
    with urlopen(ROOT + 'talk-lessons/' + ident + '.json', timeout=30) as response:
        manifest = json.load(response)
    expected = manifest['sections'][0]['steps'][0]['text']
    context = browser.new_context(viewport={'width':1440,'height':1000})
    try:
        page = context.new_page()
        errors = []
        def report(e):
            errors.append(str(e))
            print(ident, 'Editor page error:', str(e), flush=True)
        page.on('pageerror', report)
        context.on('page', lambda p: p.on('pageerror', report))
        page.goto(ROOT, wait_until='domcontentloaded')
        link = page.locator(f'a[href*="work%2F{ident}-4.0.sb3"]').first
        assert link.count(), 'lesson link missing on public course: ' + ident
        editor_url = link.get_attribute('href')
        print('Editor link:', editor_url, flush=True)
        page.goto(editor_url, wait_until='domcontentloaded', timeout=90000)
        review = page.get_by_role('button', name=re.compile('すべて有効にして実行|Enable all|Allow all'))
        run = page.get_by_role('button', name='実行画面を開く', exact=True)
        clicked = False
        # Only the published course's declared Kamishibai extension is involved.
        for _ in range(90):
            if review.count() and review.first.is_visible():
                print('Confirm course extension review', flush=True)
                review.first.click()
            if len(context.pages) > 1:
                break
            if not clicked and run.count() and run.first.is_visible() and run.first.is_enabled():
                try:
                    run.first.click(timeout=1500)
                    clicked = True
                except Exception as e:
                    # Loading/review overlays can temporarily cover the launcher.
                    # Recheck the actual state rather than force-clicking through.
                    print(ident, 'waiting for stage launcher:', str(e).splitlines()[0], flush=True)
            page.wait_for_timeout(1000)
        assert len(context.pages) > 1, 'public Editor did not open stage'
        stage = context.pages[-1]
        stage.wait_for_load_state('domcontentloaded')
        stage.locator('canvas').first.wait_for(timeout=90000)
        def readable():
            return expected in stage.locator('body').inner_text(timeout=3000)
        for _ in range(15):
            if readable(): break
            stage.wait_for_timeout(1000)
        if not readable():
            flag = stage.locator('img[class*="green-flag_green-flag"]').first
            if flag.count(): flag.click()
        for _ in range(45):
            if readable(): break
            stage.wait_for_timeout(1000)
        stage.screenshot(path=str(OUT/(ident+'.png')))
        (OUT/(ident+'-body.txt')).write_text(stage.locator('body').inner_text(),encoding='utf-8')
        (OUT/(ident+'-errors.json')).write_text(json.dumps(errors,ensure_ascii=False),encoding='utf-8')
        assert readable(), 'expected opening conversation not visible: ' + ident
        if ident == 'simplicity':
            next_text = manifest['sections'][0]['steps'][1]['text']
            stage.bring_to_front()
            def advanced():
                return next_text in stage.locator('body').inner_text()
            def wait_next():
                for _ in range(10):
                    if advanced(): return
                    stage.wait_for_timeout(500)
            # Use the displayed tap affordance first; keyboard requires actual focus
            # in the pop-out stage or the guide.
            hint = stage.get_by_text('タップで次へ', exact=True)
            if hint.count() and hint.last.is_visible():
                try:
                    hint.last.click(timeout=3000)
                    wait_next()
                except Exception as e:
                    print('Tap hint:', str(e), flush=True)
            if not advanced():
                line = stage.get_by_text(expected, exact=True)
                if line.count() and line.last.is_visible():
                    try:
                        line.last.click(timeout=3000)
                        wait_next()
                    except Exception as e:
                        print('Tap line:', str(e), flush=True)
            if not advanced():
                stage.keyboard.press('Space')
                wait_next()
            stage.screenshot(path=str(OUT/'simplicity-after-next.png'))
            (OUT/'simplicity-after-next.txt').write_text(stage.locator('body').inner_text(), encoding='utf-8')
            print('After next:', stage.locator('body').inner_text()[:1800], flush=True)
            assert advanced(), 'conversation did not advance'
        print('PASS published opening:', ident, flush=True)
    finally:
        context.close()

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    try:
        for unit in SELECTED:
            check(browser, unit)
    finally:
        browser.close()
