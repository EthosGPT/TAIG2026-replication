"""Check the published static app in Chromium without Hub login or time mocks."""
import hashlib
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from check_engine import verify_results
from mechanism import delta, ell, eq, k

LIVE = "https://zlysunshine-ethosgpt.static.hf.space/index.html"
HARBOR = {
    "old": ["0.5989%", "9.91%", "3.89%"],
    "new": ["0.6054%", "10.70%", "4.14%"],
    "fit": ["0.6054%", "9.87%", "3.89%"],
    "gain": ["0.6092%", "9.41%", "3.75%"],
}


def numerical_check(p, resources):
    # The browser must have used the exact deployed scripts, not a local copy.
    for name in ("engine.js", "scene.js", "app.js", "style.css"):
        assert name in resources, f"Missing page asset: {name}"
        r = resources[name]
        assert r.ok and r.body() == (ROOT / "space" / name).read_bytes(), f"Wrong version: {name}"
    print("PASS. Browser-loaded engine, UI, renderer and CSS match the checkout.", flush=True)
    result = p.evaluate("""() => {
        const {analyze, path, frontier, communities, items} = globalThis.Ethos;
        const cases = [], curves = [], seen = new Set();
        function sample(plan) {
            if (!plan || seen.has(plan.shares.join(','))) return;
            seen.add(plan.shares.join(','));
            const data = path(plan).map(u => [u.t, u.output, u.hi, u.lo, u.growth]);
            curves.push([plan.shares, data]);
        }
        for (const index of [0,1,2]) {
            for (const weight of [0,0.5,1]) {
                const a = analyze(index, weight, [0.36,0.18,0.46]);
                cases.push(a);
                if (weight === 0.5)
                    for (const k of ['old','new','survey','fit','gain','custom','pair'])
                        sample(a[k]);
            }
        }
        for (const budget of [[0,0,1],[0,1,0],[1,0,0],[0.01,0.01,0.98]])
            sample(analyze(0, 0.5, budget).custom);
        const frontierPoints = frontier.map(a => [...a.shares, ...a.y, a.gap]);
        return {communities, items, cases, curves, frontierPoints};
    }""")
    assert len(result["communities"]) == 3 and len(result["cases"]) == 9
    assert len(result["frontierPoints"]) == 201 and len(result["curves"]) == 19
    assert all(len(points) == 101 for _, points in result["curves"])
    verify_results(result)
    return {(a["index"], a["weight"]): a for a in result["cases"]}


def check_communities(p, reference):
    def inspect_case(i, weight):
        expected = reference[(i, weight)]["new"]["y"]
        labels = [f"{v:.{2 if j else 4}f}%" for j, v in enumerate(expected)]
        assert p.locator("#outcomes strong").all_text_contents() == labels
        p.click("#compareCases")
        p.wait_for_selector("#cases[open]")
        assert p.locator("#caseBrief").text_content().strip()
        live = p.locator("#caseLive").text_content().strip()
        assert live
        p.keyboard.press("Escape")
        p.wait_for_selector("#cases", state="hidden")
        return live

    assert p.locator("#site option").count() == 3
    cards = p.locator("[data-community]")
    assert cards.count() == 3
    for i in (1, 2, 0):
        card = cards.nth(i)
        assert card.is_visible() and card.locator("span span").inner_text().strip()
        card.click()
        assert p.input_value("#site") == str(i)
        assert card.get_attribute("aria-pressed") == "true"
        assert card.locator("b").inner_text() in p.inner_text("#startTour")
        assert p.locator("tr.active").get_attribute("data-row") == "new"
    for i in (1, 2, 0):
        p.select_option("#site", str(i))
        assert p.input_value("#weight") == "50"
        default = inspect_case(i, .5)
        p.locator("#weight").press("Home")
        assert p.input_value("#weight") == "0"
        changed = inspect_case(i, 0)
        assert changed != default, "Community interpretation did not change with the weight"
    p.click("#reset")
    assert p.input_value("#site") == "0" and p.input_value("#weight") == "50"
    print("PASS. Three community summaries, comparison dialog, 50% to 0% weight and reset:",
          p.locator("html").get_attribute("lang"), flush=True)


def check_decisions(p, harbor):
    """Follow the selected budget from fictional scores to both groups in Fig. 1."""
    blocks = p.locator("#modelMap .mm-block")
    assert blocks.locator("h3 small").all_text_contents() == list("ABCDEF")
    culture, fund, research, workers, efficiency, equity = [blocks.nth(i) for i in range(6)]

    def check_map(key, budget):
        assert p.locator("tr.active").get_attribute("data-row") == key
        # Manual spending overrides the shares but retains the updated scores for comparison.
        source = harbor["new" if key == "custom" else key]
        assert culture.locator(".mm-sub b").all_text_contents() == [f"{x:.2f}" for x in source["scores"]]
        assert culture.locator(".mm-number b").all_text_contents() == [
            f"{symbol} = {x:.3f}" for symbol, x in zip("OJT", source["priorities"])]
        r, j, a = budget
        assert fund.locator(".mm-choices b").all_text_contents() == [
            f"I = {(r+j)*100:.2f}%", f"p = {r/(r+j)*100:.2f}%"]
        shares = [f"{100*x:.2f}%" for x in budget]
        assert p.locator("#shareRows strong").all_text_contents() == shares
        assert fund.locator(".mm-node .mm-number b").all_text_contents() == [
            f"s{symbol} = {x}" for symbol, x in zip("RJA", shares)]
        m = eq(j, a, full=True)
        channels = fund.locator(".mm-node p b").all_text_contents()
        assert [x.split(" = ")[-1] for x in channels] == [
            f"{100*m['sigma']:.2f}%", f"{m['c']:.4f}", f"{m['a']:.4f}"]
        assert research.locator(".mm-number b").all_text_contents() == [
            f"n = {100*m['n']:.2f}%", f"χ(c) = {m['chi']:.4f}", f"λ = χ(c)n = {m['lam']:.4f}"]
        rates = [delta*m["lam"]*(1-m["a"]), ell+k*m["a"]]
        assert workers.locator(".mm-rates b").all_text_contents()[1:] == [
            " / ".join(f"{x:.4f}" for x in row) for row in rates]
        growth, high, low = eq(j, a)
        results = [f"{growth:.4f}%", f"{high:.2f}%", f"{low:.2f}%"]
        assert p.locator("#outcomes strong").all_text_contents() == results
        assert efficiency.locator(".mm-number b").text_content() == "g = " + results[0]
        assert equity.locator(".mm-number b").all_text_contents() == [
            " / ".join(results[1:]), f"{high-low:.3f} pp"]
        assert p.locator(".mm-math").is_visible()
        equations = p.locator(".mm-math").text_content()
        assert all(x in equations for x in ("σ = b", "c = b", "a = b", f"m = {m['m']:.4f}", f"V = {m['V']:.4f}"))

    p.click(".mm-details summary")
    for key in ("survey", "old", "new"):
        button = p.locator(f'[data-mm="{key}"]')
        button.click()
        assert button.get_attribute("aria-pressed") == "true"
        check_map(key, harbor[key]["shares"])

    p.click("#freeMode")
    assert p.locator("#innov").evaluate("el => document.activeElement === el")
    p.locator("#innov").press("Home")
    assert p.locator("#split").is_disabled()
    assert p.locator("#shareRows strong").all_text_contents() == ["0.00%", "0.00%", "100.00%"]
    for slider, value in (("innov", 80), ("split", 75)):
        p.locator("#" + slider).evaluate(
            "(el, v) => {el.value=v; el.dispatchEvent(new Event('input'))}", value)
        assert p.input_value("#" + slider) == str(value)
    check_map("custom", [.60, .20, .20])
    p.click(".mm-details summary")
    assert p.locator(".mm-math").is_hidden()
    p.click("#reset")
    assert p.locator("tr.active").get_attribute("data-row") == "new"
    print("PASS. Cards, decisions, Figure 1 A–F, equations, 100% aid and the 60/20/20 plan.", flush=True)


def check(p, url):
    errors, resources = [], {}

    def capture(r):
        if urlsplit(r.url).netloc == urlsplit(url).netloc:
            resources[urlsplit(r.url).path.rsplit("/", 1)[-1]] = r

    p.on("response", capture)
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.set_default_timeout(45000)
    response = p.goto(url, wait_until="domcontentloaded", timeout=60000)
    assert response.ok and urlsplit(p.url).hostname == urlsplit(url).hostname
    p.wait_for_selector("#outcomes strong")
    reference = numerical_check(p, resources)

    def check_plan(key):
        assert p.locator("tr.active").get_attribute("data-row") == key
        numbers = p.locator("#outcomes strong").all_text_contents()
        assert numbers == HARBOR[key], (key, numbers)
        print("Harbor:", key, *numbers, flush=True)

    def frame():
        # Read only the app canvas so UI changes cannot fake a motion result.
        png = p.eval_on_selector("#city", "el => el.toDataURL()")
        assert len(png) > 30000
        return hashlib.sha256(png.encode()).hexdigest()

    def settle():
        p.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))")

    check_plan("new")
    p.click("#motion")
    p.click("#home")
    settle()
    start = frame()
    p.wait_for_timeout(350)
    assert start == frame(), "Lights did not stop"
    box = p.locator("#city").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    p.mouse.move(x, y)
    p.mouse.down()
    p.mouse.move(x + 102, y + 36, steps=8)
    p.mouse.up()
    settle()
    assert frame() != start, "Drag did not change the projection"
    p.click("#home")
    settle()
    assert frame() == start, "Home did not restore the paused view"
    # Click the dome in the default camera view, then inspect all three labels.
    box = p.locator("#city").bounding_box()
    scale = min(box["width"]/802, box["height"]/435)
    p.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]/2-85*scale)
    settle()
    assert p.locator("#label1").get_attribute("aria-pressed") == "true"
    assert "research productivity" in p.inner_text("#caseLive")
    assert frame() != start
    for i, word in ((0, "subsidy"), (1, "research productivity"), (2, "Retraining")):
        p.click(f"#label{i}")
        assert word in p.inner_text("#caseLive")
        assert p.locator(f"#label{i}").get_attribute("aria-pressed") == "true"
        check_plan("new")
    p.click("#home")
    settle()
    assert frame() == start
    assert not p.locator(".flag[aria-pressed=true]").count()
    print("PASS. Campus hit testing, three district close-ups and budget invariance.")
    p.click("#motion")
    p.wait_for_timeout(450)
    assert frame() != start, "Lights failed to restart"
    print("PASS. Canvas paused, rotated by pointer, restored and animated again.", flush=True)

    check_communities(p, reference)
    check_decisions(p, reference[(0, .5)])
    p.click("#startTour")
    assert p.locator("#story").is_visible()
    p.select_option("#pace", "2")
    for i, plan in enumerate(("old", "new", "new", "fit"), 1):
        p.wait_for_function("n => document.querySelector('#sceneTitle').textContent.startsWith(n+' / 4')", arg=i)
        check_plan(plan)
        if i == 1:
            p.click("#follow")
            pos = p.input_value("#scrub")
            p.wait_for_timeout(350)
            assert p.input_value("#scrub") == pos and p.inner_text("#follow") == "Play"
            p.click("#follow")
        if i == 3:
            p.eval_on_selector("#scrub", "el=>{el.value=50;el.dispatchEvent(new Event('input'))}")
            assert p.inner_text("#when") == "Model time 5"
            assert p.inner_text("#highAt").endswith("10.39%")
            assert p.inner_text("#lowAt").endswith("4.37%")
            assert p.inner_text("#follow") == "Play"
            assert all(abs(float(p.get_attribute("#mark-"+k, "cx")) - 23.6) < .001 for k in ("hi", "lo"))
            cursor = p.get_attribute("#cursor", "transform")
            p.click("#follow")
            p.wait_for_function("() => ['hi','lo'].every(k=>+document.getElementById('mark-'+k).getAttribute('cx')>60)")
            assert p.get_attribute("#cursor", "transform") != cursor
    p.wait_for_function("() => document.querySelector('#follow').textContent === 'Replay'")
    assert p.inner_text("#when") == "Model time 100"
    assert p.inner_text("#highAt").endswith("9.87%") and p.inner_text("#lowAt").endswith("3.89%")
    p.click("#follow")
    check_plan("old")
    p.click("#dismiss")
    print("PASS. Automatic four-chapter playback at 2x, pause, scrub, moving markers and chart cursor, end and replay.", flush=True)

    p.set_viewport_size({"width": 390, "height": 844})
    p.click("#lang")
    check_communities(p, reference)
    p.emulate_media(reduced_motion="reduce")
    p.click("#playStory")
    assert p.locator("html").get_attribute("lang") == "zh-CN"
    assert p.input_value("#scrub") == "0"
    assert p.inner_text("#follow") == "\u64ad\u653e"
    for _ in range(3):
        p.click("#next")
    check_plan("fit")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.click("#next")
    assert p.locator("#story").is_hidden()
    p.click("[data-plan=gain]")
    check_plan("gain")
    assert not errors, errors
    print("PASS. Chinese mobile viewport, reduced motion, Fit and Gain. No page exceptions.")


if __name__ == "__main__":
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise RuntimeError("Enable Python assertions for this test.")
    url = sys.argv[1] if len(sys.argv) > 1 else LIVE
    assert url == LIVE or urlsplit(url).hostname in ("localhost", "127.0.0.1")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_BIN"), args=["--disable-gpu"])
        page = browser.new_page(viewport={"width": 1280, "height": 960}, reduced_motion="no-preference")
        check(page, url)
        browser.close()
