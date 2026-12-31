"""Offline simulator checks. Optional --paired and --all64 paths stay local."""
import argparse
import csv
import os
import sys
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from allocations import fit, priority, shares
from mechanism import eq, nearest


def check(page, expected=None):
    point = page.evaluate('compute()')
    s = point['s']
    if expected is not None:
        np.testing.assert_allclose(s, expected, atol=1e-11, rtol=0)
    y = eq(*s[1:])
    np.testing.assert_allclose(point['e']['y'][:3], y, atol=1e-10, rtol=0)
    assert abs(nearest(y)[-1] - point['dist']) < 2e-7
    return np.asarray(y)


def move(page, key, value):
    page.locator('#' + key).evaluate("""(el,v)=>{
      el.value=v;el.dispatchEvent(new Event('input'))
    }""", value)


def check_view(page, study):
    assert page.evaluate('study') == study
    expected_n = 64 if study else 3
    assert page.locator('#site option').count() == expected_n
    assert page.locator('#site option:checked').inner_text() == ('Kenya' if study else 'Harbor')
    scores = np.array(page.evaluate('DATA[KE].scores'))
    priorities = priority(scores)
    survey, old, new = shares(priorities)
    new_y = check(page, new)
    page.click('[data-source=survey]')
    check(page, survey)
    page.click('[data-source=old]')
    old_y = check(page, old)
    page.click('[data-source=pair]')
    check(page, shares(priority(np.r_[scores[1,:4],scores[2,4:]])))
    page.click('#reset')
    move(page, 'w', 0)
    check(page, shares(priority(scores[2], 0)))
    page.click('#reset')
    for key, name, allocation in [('C', 'Fit', fit(old, new, priorities[2])),
                                  ('D', 'Gain', [.49, .17, .34])]:
        page.click(f'[data-plan={key}]')
        y = check(page, allocation)
        assert y[0] >= new_y[0]-1e-10 and np.all(y[1:] <= old_y[1:] + 1e-10)
        for _ in range(2):
            assert page.locator('#scenario').inner_text() == name
            assert page.locator('#planKey').is_visible()
            assert {e.inner_text() for e in page.locator('th.active').all()} == {name}
            page.click('#lang')
    for i, r in [(72,55),(58,74),(95,82),(100,100),(0,100),(90,0),(22,37)]:
        move(page, 'i', i)
        move(page, 'p', r)
        check(page, [i*r/1e4, i*(100-r)/1e4, 1-i/100])
    page.select_option('#site', index=1)
    assert not page.locator('#planKey').is_visible()
    page.click('#random')
    assert page.evaluate('state.way') == 'random'
    page.click('#kenya')
    check(page, new)
    page.evaluate("document.querySelectorAll('details').forEach(e=>e.open=true)")
    for width in (320,390,620,921,1280):
        page.set_viewport_size(dict(width=width,height=860))
        for language in ('en','zh'):
            for label in (('High risk','Low risk') if language=='en' else ('高风险组','低风险组')):
                assert label in page.locator('#results').inner_text()
            if not study:
                assert 'GPT-5.' not in page.locator('body').inner_text()
            assert page.evaluate('document.body.scrollWidth <= innerWidth')
            assert page.evaluate("Array.from(document.querySelectorAll('table')).every(e=>e.clientWidth<=e.parentElement.clientWidth)")
            page.click('#lang')
    print(f'PASS: {expected_n} profiles available, English and Chinese, five viewport widths, sliders and policies.')


def check_all(page, path):
    with path.open(encoding='utf8') as stream:
        expected = {row['country']: row for row in csv.DictReader(stream)}
    observed = page.evaluate("""()=>DATA.map((site,i)=>{
      choose(i,'selected');
      const x=compute(); state.w=0;const x0=compute();
      return [site.name,site.tvd,x.q[0]-x.q0[0],...x.s.map((a,i)=>100*(a-x.s0[i])),
        ...x.e.y.map((a,i)=>a-x.e0.y[i]),x.dist-x.d0,x0.dist-x0.d0,
        document.querySelector('[data-plan=C]').disabled]
    })""")
    assert len(expected) == len(observed) == 64
    fields = ('delta_TVD','delta_O','direct_change','joint_change','aid_change',
              'growth_change','groupA_change','groupB_change','gap_change',
              'dist_change','dist_change_no121')
    for name, *values, disabled in observed:
        assert disabled == (name != 'Kenya')
        ref = np.array([float(expected[name][c]) for c in fields])
        assert np.max(np.abs(ref-values)) < 1e-7
    print('PASS: all 64 profiles match the supplied reference table.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--paired', type=Path)
    parser.add_argument('--all64', type=Path)
    args = parser.parse_args()
    if args.all64 and not args.paired:
        parser.error('--all64 requires --paired')
    errors, requests = [], []
    uri = (ROOT / 'EthosGPT-Lab.html').as_uri()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'), args=['--disable-gpu'])
        p = browser.new_page(viewport=dict(width=1310,height=1300), offline=True)
        p.set_default_timeout(10000)
        p.on('pageerror',lambda err: errors.append(str(err)))
        p.on('request',lambda req: requests.append(req.url))
        p.goto(uri)
        check_view(p, False)
        p.set_input_files('#localCsv', dict(name='invalid.csv', mimeType='text/csv', buffer=b'X'*104747))
        p.wait_for_selector('#issue')
        assert not p.evaluate('study')
        assert p.locator('#localCsv').input_value() == ''
        if args.paired:
            p.set_input_files('#localCsv', args.paired.resolve())
            p.wait_for_selector('#clear', state='visible')
            assert p.locator('#issue').is_hidden()
            check_view(p, True)
            if args.all64:
                check_all(p, args.all64)
            p.click('#clear')
            assert not p.evaluate('study') and p.locator('#site option').count() == 3
            assert p.locator('#localCsv').input_value() == ''
            assert 'GPT-5.' not in p.locator('body').inner_text()
        assert not errors and requests==[uri], (errors,requests)
        browser.close()
    print('PASS: rejected a malformed file and requested only the local HTML.')


if __name__ == '__main__':
    main()
