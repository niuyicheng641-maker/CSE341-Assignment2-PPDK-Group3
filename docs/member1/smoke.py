"""Exercise a fresh seeded demo with the built app served on port 8042."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os

out = Path(__file__).parent
rows = json.loads(Path('database/seed/activities.json').read_text(encoding='utf8'))
rows.sort(key=lambda row:(row['pk'].split('-l')[-1] if row['pk'].endswith(('-l2','-l3')) else '1',row['pk']))
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('TEST_BROWSER'),args=['--disable-gpu'])
    ctx = browser.new_context(viewport={"width":1280,"height":880})
    page = ctx.new_page()
    page.set_default_timeout(5500)
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    def snap(name):
        if os.environ.get('CAPTURE'):
            page.evaluate('document.fonts.ready')
            page.screenshot(path=str(out/(name+'.png')),full_page=True,animations='disabled')
    def mobile(on):
        page.set_viewport_size(dict(width=390,height=844) if on else dict(width=1280,height=880))
    def width():
        assert page.evaluate('document.body.scrollWidth<=window.innerWidth')
    page.goto(os.getenv('GARDEN_URL','http://127.0.0.1:8042')+'/login')
    page.locator('#username').wait_for()
    page.wait_for_load_state('networkidle')
    snap('sign-in')
    mobile(True)
    width()
    snap('small-login')
    mobile(False)
    page.locator('#username').fill('teacher1')
    page.locator('#password').fill('Teach@12345')
    page.locator('button[type=submit]').click()
    page.locator('button').filter(has_text='Open').first.click()
    page.get_by_label('Select Aiman').wait_for()
    snap('avatars')
    page.get_by_label('Select Aiman').click()
    page.get_by_text('Start learning',exact=False).click()
    cards=page.locator('.cards button:not(.trophy)')
    cards.first.wait_for()
    assert cards.count()==7
    assert page.get_by_label('High contrast').get_attribute('aria-pressed')=='true'
    snap('contrast')
    page.get_by_label('High contrast').click()
    snap('garden')
    page.get_by_label('Mute sound').click()
    assert page.get_by_label('Mute sound').get_attribute('aria-pressed')=='true'
    page.get_by_label('Mute sound').click()
    page.get_by_label('Reduce motion').click()
    assert page.locator('.garden.reduced').count()==1
    def balance():
        return int(page.locator('.bank').inner_text().split()[-1])
    base=balance()
    for n,row in enumerate(rows):
        if n%7==0:
            page.locator('.levels button').nth(n//7).click()
        cards.filter(has_text=row['fields']['title']).click()
        assert page.locator('.progress').inner_text().endswith('1 / '+str(len(row['fields']['steps'])))
        if n==1:
            ctx.set_offline(True)
            mobile(True)
            snap('phone')
        for k,step in enumerate(row['fields']['steps']):
            options=page.locator('.choices button')
            if n==0 and k==0:
                options.nth((step['correct']+1)%len(step['choices'])).click()
                page.get_by_text('Try again',exact=True).wait_for()
            assert options.count()==len(step['choices'])
            width()
            options.nth(step['correct']).click()
            if n==4 and k==2: snap('wash')
            if not page.locator(".primary").count(): print(n,k,step,page.locator("body").inner_text(),errors);snap("fail")
            page.locator('.primary').click()
            width()
        if n==1:
            page.get_by_text('Stars pending',exact=False).wait_for()
            assert balance()==base
            ctx.set_offline(False)
        page.get_by_text('Stars saved',exact=False).wait_for()
        base+=2 if n==0 else 3
        assert balance()==base
        if n==1: snap('reward')
        page.locator('.primary').click()
        if n==1: snap('small-garden')
        if n==6:
            page.locator('.trophy').click()
            assert page.locator('article.won').count()==8
            mobile(False)
            snap('badges')
            page.locator('.back').click()
            mobile(True)
        print(row['pk'],'OK')
    assert not errors,errors
    page.reload()
    cards.first.wait_for()
    assert balance()==base
    page.locator('.trophy').click()
    page.locator('article.won').first.wait_for()
    assert page.locator('article.won').count()==8
    print('Login, avatar, contrast, mute switch, reduced motion, retry, offline replay, widths, badges and persisted balance OK')
    browser.close()
