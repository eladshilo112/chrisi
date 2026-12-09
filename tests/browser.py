"""Run with Playwright Chromium installed. Optional first argument points at an extracted release."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
library = json.loads((root/'skills/chris-arb/references/library.json').read_text(encoding='utf8'))
assert len(library['cards']) == len({c['title'] for c in library['cards']}) == 48
assert all(len(set(c['sources'])) == 2 and set(c['sources']) <= library['sources'].keys()
           for c in library['cards'])
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1280,'height':890},offline=True)
    page.set_default_timeout(3500)
    problems = []
    page.on('pageerror',lambda e: problems.append(str(e)))
    page.on('request',lambda r: problems.append(r.url) if not r.url.startswith('file:') else None)
    page.on('dialog',lambda d: d.accept())
    page.goto((root/'Chrisi.html').as_uri())
    page.wait_for_selector('#app')
    assert json.loads(page.locator('#knowledge').text_content()) == library
    click, fill = page.click,page.fill

    def ask(text):
        fill('#q',text)
        click('#send')
        page.wait_for_selector('#send:enabled')
        return page.locator('.coach').last.inner_text()

    page.check('#persist')
    for q,expected in [('יקר לי','ציפית'),('התקציב קשיח','היקף'),('רק בחודש הבא','פריסה'),
                       ('איך אדע שזה יעבוד','תוצאה'),('אין לי אישור','מי מוסמך'),
                       ('אפשר להוריד עוד?','מי מוסמך'),('קיבלתי אישור חדש להנחה','הנחה')]:
        response=ask(q)
        assert expected in response,(q,response)
    page.reload()
    click('#list button')
    assert page.locator('.coach').count()==7
    assert 'להפסיק' in ask('ביקשו שלא אפנה יותר')
    assert 'להפסיק' in ask('עבר המועד, תנסח תזכורת')
    click('#new')
    assert 'מגייס' in ask('איך לפנות למגייסת?')
    assert 'חכה' in ask('סיכמנו שיחזרו אלי מחר')
    ask('<img src=https://example.org onerror=alert(1)>')
    assert page.locator('#feed img').count()==0
    click('#new')
    click('#openBooks')
    assert page.locator('#results details').count()==48
    fill('#lookup','ZOPA')
    assert page.locator('#results details').count()==1
    assert page.locator('#results a').count()==2
    click('#results button')
    click('#send')
    assert 'ZOPA' in page.locator('.coach').last.inner_text()
    click('#openCalc')
    for key,value in [('amount','100'),('alt','90'),('cost','5'),('limit','95')]:
        fill('#'+key,value)
    click('#evaluate')
    assert 'שיטת מס' in page.inner_text('#numbers')
    page.check('#same')
    click('#evaluate')
    assert 'אין מידע' in page.inner_text('#numbers')
    fill('#other','95')
    click('#evaluate')
    assert 'יחידה' in page.inner_text('#numbers')
    page.select_option('#side','buyer')
    click('#evaluate')
    assert '-15' in page.inner_text('#numbers') and 'פער בין הספים' in page.inner_text('#numbers')
    click('#calculator summary')
    for key,value in zip(['amoney','atime','arisk','bmoney','btime','brisk'],['8','6','7','6','8','9']):
        fill('#'+key,value)
    page.check('#feasible')
    click('#compare')
    assert 'שקולות' in page.inner_text('#scores')
    fill('#wmoney','40')
    click('#compare')
    assert '100' in page.inner_text('#scores')
    page.keyboard.press('Escape')
    expect(page.locator('#limit')).to_have_value('')
    page.set_viewport_size({'width':390,'height':844})
    click('#menu')
    click('#openBooks')
    fill('#lookup','תזרים')
    assert page.evaluate("document.querySelector('#library').scrollWidth<=document.querySelector('#library').clientWidth")
    if len(sys.argv)>2:
        page.screenshot(path=sys.argv[2])
    click('#library [data-close]')
    click('#menu')
    click('#openCalc')
    expect(page.locator('#calculator')).to_be_visible()
    click('#calculator [data-close]')
    page.set_viewport_size({'width':1280,'height':890})
    click('#openBooks')
    if len(sys.argv)>3:
        page.screenshot(path=sys.argv[3])
    assert not problems,problems
    browser.close()
print('PASS: offline browser, decision changes, saved chat, boundaries, injection, library, rehearsal, offers, packages and mobile')
