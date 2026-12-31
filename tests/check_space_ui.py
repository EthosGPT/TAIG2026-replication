"""Exercise both language settings, three scenarios and offline data boundaries."""
from pathlib import Path
import csv
import os
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
def check(page, uri):
    errors, requests = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append(r.url))
    page.set_default_timeout(8000)
    page.goto(uri)
    page.wait_for_selector('#outcomes strong')
    assert page.locator('#outcomes strong').all_text_contents() == ['0.6054%', '10.70%', '4.14%']
    assert page.locator('#site option').count() == 3
    assert page.locator('input[type=file]').count() == 0
    assert page.locator('#city').evaluate('(el)=>el.width>100 && el.height>80')
    def move(id, x):
        page.locator('#'+id).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", x)
    def dims(width):
        page.set_viewport_size({'width':width, 'height':850})
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(1))))")
        status = page.evaluate("""()=>{
          const b = el=>el.getBoundingClientRect(), world=b(document.querySelector('.world')),
            flags=Array.from(document.querySelectorAll('.flag')).map(b);
          return {w:document.documentElement.scrollWidth,flags:flags.every(a=>
            a.left>=world.left-1 && a.right<=world.right+1) && flags[0].right<=flags[2].left,
            controls:Array.from(document.querySelectorAll('.seg button,.options button')).every(x=>x.scrollWidth<=x.clientWidth+1)}
        }""")
        assert status['w'] <= width and status['flags'] and status['controls'],(width,status)
    for idx in range(3):
        page.select_option('#site',str(idx))
        for k in ('survey','old','new','gain'):
            page.click(f'[data-plan={k}]')
            assert page.locator('tr.active').get_attribute('data-row')==k
        assert page.locator('[data-plan=fit]').is_enabled()==(idx==0)
        if idx==0:
            page.click('[data-plan=fit]')
            assert page.locator('#outcomes strong').all_text_contents()==['0.6054%', '9.87%', '3.89%']
        for w in [0,100,50]:
            move('weight',w)
            assert page.inner_text('#qpc')==str(w)+'%'
        move('innov',80)
        move('split',75)
        assert page.locator('.flag b').all_text_contents()==['60.0%', '20.0%', '20.0%']
        page.click('[data-plan=old]')
        page.click('tr[data-row=custom] button')
        assert page.inner_text('#inv')=='80.0%' and page.inner_text('#hire')=='75.0%'
        for tab in (1,2,0):
            page.click(f'[data-tab="{tab}"]')
            assert page.locator('#plot svg').is_visible()
            assert 'NaN' not in page.inner_html('main')
        with page.expect_download() as downloaded:
            page.click('#export')
        rows=list(csv.DictReader(downloaded.value.path().read_text().splitlines()))
        assert len(rows)==(6 if idx==0 else 5) and sum(r['selected']=='true' for r in rows)==1
        assert all(abs(sum(float(r[k+'_pct']) for k in ('hiring','joint','aid'))-100)<1e-5 for r in rows)
        move('innov',0)
        assert page.locator('#split').is_disabled()
        page.click('#reset')
        assert page.locator('tr.active').get_attribute('data-row')=='new'
    page.click('#guide')
    assert page.locator('dialog').is_visible()
    page.click('#begin')
    assert page.locator('#site').input_value()=='0'
    page.click('#motion')
    page.click('#motion')
    for key in ['ArrowLeft','ArrowUp','Home','ArrowRight','ArrowDown']:
        page.press('#city', key)
    page.click('#home')
    for language in ('zh-CN','en'):
        page.click('#lang')
        assert page.locator('html').get_attribute('lang')==language
        for w in (320,360,390,600,768,885,1040,1280,1440):
            dims(w)
        for t in (1,2,0):
            page.click(f'[data-tab="{t}"]')
            dims(360)
            dims(1280)
    page.click('#playStory')
    page.click('#follow')
    assert page.locator('#story').is_visible() and page.inner_text('#follow')=='Play'
    assert page.locator('tr.active').get_attribute('data-row')=='old'
    page.select_option('#pace','2')
    page.click('#next')
    assert page.locator('tr.active').get_attribute('data-row')=='new'
    page.click('#next')
    move('scrub',200)
    assert page.inner_text('#when')=='Model time 20'
    assert abs(float(page.locator('#mark-hi').get_attribute('cx'))-82.4)<.001
    for part, key in [('highAt','hi'), ('lowAt','lo')]:
        expected=page.evaluate(f"Ethos.path(Ethos.analyze().new)[20].{key}.toFixed(2)")
        assert page.inner_text('#'+part).endswith(expected+'%')
    page.click('#lang')
    dims(320)
    assert page.inner_text('#when')=='模型时间 20'
    assert page.locator('#cursor').get_attribute('transform').startswith('translate(')
    page.click('#next')
    assert page.locator('tr.active').get_attribute('data-row')=='fit'
    page.click('#next')
    assert page.locator('#story').is_hidden()
    page.emulate_media(reduced_motion='reduce')
    page.select_option('#site','1')
    page.click('#playStory')
    assert page.inner_text('#follow')=='播放'
    for _ in range(3):
        page.click('#next')
    assert page.locator('tr.active').get_attribute('data-row')=='gain'
    page.click('#dismiss')
    page.click('#lang')
    page.click('#methods summary')
    assert page.locator('#methods p').first.is_visible()
    assert not errors and all(r.startswith('file:') for r in requests), (errors,requests)
    print('PASS. Three synthetic communities, nine widths, two languages, four chapters, time cursor, charts, controls, local export and network isolation.')

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--disable-gpu'])
        page=b.new_page(offline=True,accept_downloads=True,viewport={'width':1280,'height':925})
        check(page, (Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'space/index.html').resolve().as_uri())
        b.close()
