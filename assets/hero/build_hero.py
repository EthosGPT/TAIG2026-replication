"""Build the standalone desktop and mobile EthosGPT README illustrations.

Run with Python 3.12, passing the path to the rebuilt results/all64.csv as the
first argument. The optional --png switch adds high-resolution raster exports
using Playwright and Chromium. Set CHROMIUM_BIN to use a local browser.
"""
import argparse
import csv
import os
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
WHITE, PALE, MUTED = '#FAFBF8', '#D9E8EF', '#AAC5D6'
MINT, GOLD, BLUE = '#75E7D2', '#FFD28A', '#A7D2FF'
INK, RULE = '#0B2239', '#335568'
TITLE = 'Whose values guide technological change?'
SERIF = "'Liberation Serif', 'Times New Roman', Times, serif"
SANS = "'Liberation Sans', Arial, sans-serif"
CANVAS = []
add = CANVAS.append


def counts(path):
    """A society counts once if it passes a paired, strictly signed test."""
    with path.open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    more_accurate = [r for r in rows if float(r['delta_TVD']) < 0]
    trio = ('growth_change', 'groupA_change', 'groupB_change', 'gap_change')
    joint = [r for r in more_accurate if all(float(r[key]) > 0 for key in trio)]
    if len({r['country'] for r in rows}) != len(rows):
        raise ValueError('Expected one comparison per society')
    result = len(rows), len(more_accurate), len(joint)
    if result != (64, 41, 24):
        raise ValueError('The counts changed. Re-examine the comparison and its wording.')
    return result


def text(x, y, words, size, fill=WHITE, weight=400, align='start', family=SERIF, tracking=0):
    add(f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{align}" letter-spacing="{tracking}">{escape(words)}</text>')


def center(x, y, words, size, color=WHITE, bold=0, family=SERIF):
    text(x, y, words, size, color, 700 if bold else 400, 'middle', family)


def path(shape, color, width=2, fill='none', opacity=1):
    add(f'<path d="{shape}" stroke="{color}" stroke-width="{width}" fill="{fill}" opacity="{opacity}"/>')


def circle(x, y, radius, fill='none', stroke='none', weight=2):
    add(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}"/>')


def group(name, x=0, y=0, scale=1):
    add(f'<g id="{name}" transform="translate({x} {y}) scale({scale})">')


def svg_start(width, height, data):
    total, accurate, both = data
    CANVAS.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width*2}" height="{height*2}" role="img" aria-labelledby="title desc" '
        'stroke-linecap="round" stroke-linejoin="round">')
    add(f'<title id="title">EthosGPT. {TITLE}</title>')
    add(f'<desc id="desc">Public and private funders may consult AI about local priorities. '
        'Compare what people report in surveys with the answers a model predicts. '
        'Funders decide how much to invest in innovation through research hiring subsidies '
        'and joint research, and how much to spend helping displaced workers. '
        'An update can shift spending even if public views stay constant. '
        f'GPT-5.6 Sol predicted response shares more accurately than GPT-5.5 in {accurate} '
        f'of {total} societies. In {both} of the {accurate} simulations, innovation accelerated, '
        'larger shares of both worker groups remained in transition and the gap widened. '
        'Can another allocation preserve growth and protect both groups?</desc>')
    add('''<defs>
<linearGradient id="sea" x1="0" y1="0" x2="1" y2="1">
<stop stop-color="#0F3146"/><stop offset=".56" stop-color="#09233B"/><stop offset="1" stop-color="#0D2946"/>
</linearGradient>
<radialGradient id="glow">
<stop stop-color="#EAB86F" stop-opacity=".14"/><stop offset="1" stop-color="#EAB86F" stop-opacity="0"/>
</radialGradient>
<linearGradient id="brass" x1="0" x2="0" y1="0" y2="1">
<stop stop-color="#FFF6CB"/><stop offset=".42" stop-color="#FFDA8E"/>
<stop offset=".68" stop-color="#CC8441"/><stop offset="1" stop-color="#FFBB61"/>
</linearGradient>
<linearGradient id="column" x1="0" x2="1" y1="0" y2="0">
<stop stop-color="#CA863F"/><stop offset=".26" stop-color="#FFECC0"/>
<stop offset=".62" stop-color="#F2AD58"/><stop offset="1" stop-color="#A46331"/>
</linearGradient>
<linearGradient id="inputs" x1="0" x2="1" y1="0" y2="0">
<stop stop-color="#6BDACF"/><stop offset="1" stop-color="#F4CE83"/>
</linearGradient>
<linearGradient id="outputs" x1="0" x2="1" y1="0" y2="0">
<stop stop-color="#FACC7E"/><stop offset="1" stop-color="#89C8FF"/>
</linearGradient>
</defs>''')
    add(f'<rect width="{width}" height="{height}" fill="url(#sea)"/>')


def brand(x, y, scale):
    group('globe', x, y, scale)
    circle(0, 0, 19, 'none', MINT, 1.9)
    path('M0 -19 C-12 -9 -12 9 0 19 C12 9 12 -9 0 -19 M-19 0 H19 M-16 -10 Q0 -4 16 -10 M-16 10 Q0 4 16 10', MINT, 1.4)
    path('M-19 8 C-31 17 -13 18 4 9 C24 -2 34 -16 16 -12', '#DDFCF5', 1.9)
    circle(18, -1, 3.1, WHITE)
    add('</g>')


def balance(x, y, scale=1):
    """Schematic balance. Neither the pans nor their icons encode an allocation."""
    group('funders-weigh-two-uses', x, y, scale)
    brass, column, pale = 'url(#brass)', 'url(#column)', '#FFF1C4'
    circle(0, 54, 159, 'url(#glow)')
    # Plinth, pillar and moving crossbeam of a mechanical balance.
    path('M-5 0 H5 L7 104 H-7 Z', GOLD, 1.0, column)
    path('M-9 21 H9 V27 H-9 Z M-10 94 H10 V100 H-10 Z', GOLD, 1.1, brass)
    path('M-7 101 Q-9 110 -27 112 H27 Q9 110 7 101 Z', GOLD, 1, column)
    path('M-32 112 H32 L36 119 H-36 Z', GOLD, 1, brass)
    path('M-39 121 H39', '#B7743F', 2)
    path('M0 -11 V-19', GOLD, 4)
    circle(0, -21, 4.8, brass, pale, 1)
    path('M-114 5 Q-101 -3 -83 -2 L-15 -10 Q0 -16 15 -10 L83 -2 Q101 -3 114 5 '
         'L113 10 Q99 5 83 5 L13 1 Q0 3 -13 1 L-83 5 Q-99 5 -113 10 Z', GOLD, 1.1, brass)
    circle(0, -2, 12.5, column, pale, 1.6)
    circle(0, -2, 7, INK, GOLD, 1.4)
    circle(0, -2, 3.4, pale)
    for name, cx in [('research', -114), ('assistance', 114)]:
        group(name, cx, 8)
        circle(0, 0, 4.5, INK, GOLD, 2.8)
        path('M0 5 L-58 81 M0 5 L58 81', GOLD, 2.1)
        path('M-60 81 Q-47 103 0 103 T60 81 Z', GOLD, 1.2, brass)
        path('M-61 81 H61', pale, 3.3)
        path('M-52 86 Q0 93 52 86', '#A46129', 1.4)
        add('</g>')
    # Hiring subsidies and collaborative research share the left pan.
    icon('direct', -130, 69, pale, .88)
    icon('joint', -99, 69, pale, .85)
    # A helping hand steadies displaced workers on the right pan.
    icon('workers', 114, 58, pale, .95, 'workers-on-pan')
    path('M82 74 L94 72 Q98 71 104 74 L118 74 Q124 74 121 78 '
         'L132 74 Q140 69 144 73 L128 82 Q122 86 112 85 L95 81 L88 82 Z', pale, 1.8, '#A46731')
    path('M107 78 H121', pale, 1.5)
    add('</g>')


def icon(kind, x, y, color, scale=1, identifier=None):
    group(identifier or kind, x, y, scale)
    if kind == 'survey':
        path('M-14 -15 H14 V15 H-14 Z M-8 -6 l2 2 4 -5 M3 -6 H9 M-8 5 l2 2 4 -5 M3 5 H9', color, 2.1)
    elif kind == 'estimates':
        path('M-16 -13 H16 V9 H-3 L-12 16 V9 H-16 Z M-8 3 V0 M0 3 V-7 M8 3 V-3', color, 2.1)
    elif kind == 'direct':
        path('M-7 -16 H7 M-4 -16 V-5 L-14 12 Q-15 15 -12 15 H12 Q15 15 14 12 L4 -5 V-16 M-7 2 Q-2 -1 1 2 T8 2', color, 2.1)
        circle(-4, 8, 1.5, color)
        circle(3, 10, 1.6, color)
    elif kind == 'joint':
        path('M-9 6 L-3 -6 M3 -6 L9 6 M-6 11 H6', color, 2.1)
        for x0, y0 in [(0, -11), (-11, 11), (11, 11)]:
            circle(x0, y0, 5.3, 'none', color, 2.1)
        circle(0, 2.5, 2, color)
    elif kind == 'growth':
        path('M-16 14 H-6 V7 H4 V0 H15 V-8 M-14 2 L-5 -7 L1 -5 L13 -16 M5 -16 H13 V-8', color, 2.3)
    elif kind == 'workers':
        circle(-6.5, -7.6, 5.6, 'none', color, 2.1)
        circle(8, -5.8, 4.6, 'none', color, 2.1)
        path('M-17 13 V10 Q-17 2 -6.5 2 Q4 2 4 10 V13 M8 4 Q17 4 17 11 V13', color, 2.1)
    add('</g>')


def arrow(x, y, color, down=False):
    path((f'M{x-4} {y-6} l4 6 4 -6' if down else f'M{x-6} {y-4} l6 4 -6 4'), color, 2.5)


def compare_marks(x, y, total, count, color, gap):
    """One dot per society. Hollow marks are outside the named subset."""
    for i in range(total):
        cx = x + (i+i//8*.52)*gap
        circle(round(cx, 2), y, gap*.304, color if i < count else 'none',
               'none' if i < count else '#8CAABD', 1.05)


def desktop(data):
    total, accurate, both = data
    svg_start(1200, 720, data)
    brand(62, 45, .91)
    text(96, 57, 'EthosGPT', 38, MINT, 700)
    text(1158, 53, 'Open research framework for creative destruction', 23, PALE, 400, 'end', SANS)
    text(40, 124, TITLE, 55, WHITE, 700)
    text(42, 168, 'Public and private funders may ask AI what people value. An update can shift spending even if views stay fixed.',
         23, PALE, 400, 'start', SANS)
    path('M42 196 H1158', RULE, 1.5)

    group('comparison')
    text(42, 239, 'What do people value?', 28, MINT, 700)
    icon('survey', 61, 300, MINT)
    text(94, 302, 'Survey responses', 25, WHITE, 700)
    text(94, 332, 'What people report', 22, PALE)
    icon('estimates', 61, 395, MINT)
    text(94, 397, 'AI estimates', 25, WHITE, 700)
    text(94, 427, 'What a model predicts', 22, PALE)
    path('M303 306 C332 306 328 357 362 357 M303 409 C332 409 328 357 362 357', 'url(#inputs)', 2.8)
    arrow(362, 357, GOLD)
    add('</g>')

    group('allocation')
    center(600, 239, 'Funders weigh efficiency and equity', 28, GOLD, 1)
    balance(600, 293, .98)
    center(484, 445, 'Innovation investment', 23, GOLD, 1)
    center(484, 473, 'Hiring subsidies', 22, WHITE)
    center(484, 498, 'and joint research', 22, WHITE)
    center(716, 445, 'Worker assistance', 23, GOLD, 1)
    center(716, 473, 'Support for', 22, WHITE)
    center(716, 498, 'displaced workers', 22, WHITE)
    add('</g>')

    group('economic-outcomes')
    text(884, 239, 'Simulate outcomes', 28, BLUE, 700)
    path('M830 357 C860 357 856 300 890 300 M830 357 C860 357 856 395 890 395', 'url(#outputs)', 2.8)
    for kind, yy in [('growth', 300), ('workers', 395)]:
        arrow(890, yy, BLUE)
        icon(kind, 920, yy, BLUE)
    text(953, 306, 'Efficiency', 25, WHITE, 700)
    text(953, 336, 'Pace of innovation', 22, PALE)
    text(953, 401, 'Equity', 25, WHITE, 700)
    text(953, 431, 'Share in transition', 22, PALE)
    text(953, 457, 'for high- and', 22, PALE)
    text(953, 483, 'low-risk workers', 22, PALE)
    add('</g>')

    path('M42 517 H1158 M580 535 V649', RULE, 1.5)
    group('paired-evidence')
    text(42, 557, f'{accurate} of {total} societies', 33, MINT, 700)
    text(540, 554, '1 dot per society', 18, MUTED, 400, 'end', SANS)
    compare_marks(45, 578, total, accurate, MINT, 7.35)
    text(42, 613, 'GPT-5.6 Sol predicted survey response', 24, WHITE, 400, 'start', SANS)
    text(42, 642, 'shares more accurately than GPT-5.5.', 24, WHITE, 400, 'start', SANS)
    text(616, 557, f'{both} of the {accurate} simulations', 33, BLUE, 700)
    text(1158, 554, '1 dot per profile', 18, MUTED, 400, 'end', SANS)
    compare_marks(619, 578, accurate, both, BLUE, 7.35)
    text(616, 613, 'Innovation accelerated. Both groups faced', 24, WHITE, 400, 'start', SANS)
    text(616, 642, 'heavier burdens, and the gap widened.', 24, WHITE, 400, 'start', SANS)
    add('</g>')
    center(600, 693, 'Can funders sustain faster innovation without raising either group’s burden?', 27, GOLD, 1)
    return finish('hero')


def mobile(data):
    total, accurate, both = data
    svg_start(380, 958, data)
    brand(34, 34, .66)
    text(59, 43, 'EthosGPT', 28, MINT, 700)
    text(359, 40, 'Creative destruction', 17, PALE, 400, 'end', SANS)
    text(21, 86, 'Whose values guide', 32, WHITE, 700)
    text(21, 122, 'technological change?', 32, WHITE, 700)
    text(22, 154, 'Public and private funders may ask AI', 17, PALE, 400, 'start', SANS)
    text(22, 177, 'what people value. An update can shift', 17, PALE, 400, 'start', SANS)
    text(22, 200, 'spending even if views stay fixed.', 17, PALE, 400, 'start', SANS)
    path('M22 220 H358', RULE, 1.2)
    center(190, 250, 'What do people value?', 22, MINT, 1)
    icon('survey', 93, 282, MINT, .73)
    center(93, 315, 'Survey responses', 19, WHITE, 1)
    center(190, 315, 'or', 17, MUTED)
    icon('estimates', 287, 282, MINT, .73)
    center(287, 315, 'AI estimates', 19, WHITE, 1)
    path('M93 326 Q93 341 116 341 H267 Q287 341 287 326 M190 341 V354', MINT, 1.9)
    arrow(190, 354, MINT, True)

    center(190, 379, 'Funders weigh efficiency and equity', 20, GOLD, 1)
    balance(190, 415, .8)
    center(98, 537, 'Innovation', 20, GOLD, 1)
    center(98, 560, 'Hiring subsidies', 18, WHITE)
    center(98, 581, 'and joint research', 18, WHITE)
    center(282, 537, 'Worker assistance', 19, GOLD, 1)
    center(282, 560, 'Support for', 18, WHITE)
    center(282, 581, 'displaced workers', 18, WHITE)
    path('M98 591 V611 M282 591 V611 M98 599 H282', BLUE, 1.9)
    for xx in [98, 282]:
        arrow(xx, 611, BLUE, True)
    center(98, 638, 'Efficiency', 20, BLUE, 1)
    center(98, 661, 'How fast does', 18, PALE)
    center(98, 682, 'technology', 18, PALE)
    center(98, 703, 'advance?', 18, PALE)
    center(282, 638, 'Equity', 20, BLUE, 1)
    center(282, 661, 'Share in transition', 18, PALE)
    center(282, 682, 'for high- and', 18, PALE)
    center(282, 703, 'low-risk workers', 18, PALE)
    group('paired-evidence', 0, 21)
    path('M22 702 H358', RULE, 1.2)
    text(22, 734, f'{accurate} of {total} societies', 23, MINT, 700)
    text(22, 760, 'GPT-5.6 Sol predicted survey response', 17, WHITE, 400, 'start', SANS)
    text(22, 781, 'shares more accurately than GPT-5.5.', 17, WHITE, 400, 'start', SANS)
    text(22, 816, f'{both} of the {accurate} simulations', 23, BLUE, 700)
    text(22, 842, 'Innovation accelerated. Burdens rose for', 17, WHITE, 400, 'start', SANS)
    text(22, 863, 'both groups, and the gap widened.', 17, WHITE, 400, 'start', SANS)
    add('</g>')
    center(190, 917, 'Can funders sustain faster innovation', 19, GOLD, 1)
    center(190, 939, 'and protect both groups?', 19, GOLD, 1)
    return finish('hero-mobile')


def finish(name):
    dest = ROOT / f'{name}.svg'
    dest.write_text('\n'.join(CANVAS+['</svg>'])+'\n', encoding='utf-8')
    return dest


def render(images):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'))
        page = browser.new_page(viewport={'width': 2300, 'height': 1600})
        for image in images:
            page.goto(image.as_uri())
            page.evaluate('document.fonts.ready')
            page.locator('svg').first.screenshot(path=image.with_suffix('.png'))
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--png', action='store_true')
    options = parser.parse_args()
    data = counts(options.data)
    images = [desktop(data), mobile(data)]
    if options.png:
        render(images)
