"""Functional test of My slide ink and My notebook (shared/slideink.js) in headless Chromium.

    python3 functest_slideink.py

Parts 1-2 carry the feature, Part 3 does not. The checks: the row under the slide bar ("✎ My ink", "My notebook")
on Parts 1-2 and none on Part 3; writing turns on and off (button, Done, Esc, leaving the Slides tab); strokes
drawn with the mouse are kept in slide units, per slide, and found again after a reload; a click on the slide does
not turn it while writing and does when not; the arrows still turn the slide while writing, also after a tool
button was pressed, and Space on a tool presses it; the highlighter, the eraser (a whole stroke), Undo (a stroke,
an erasure, a Clear), "Clear this slide" needing two taps; the ink in the same place at another screen width;
full screen (the row goes onto the slide); My notebook (count, one card per slide written on, a card goes to its
slide, the other part listed, the print containers for "the slides I wrote on" and "all slides"); the backup file
(a real download) imported into a fresh browser, and a malformed or foreign file refused with nothing changed; two
tabs writing on different slides; storage that throws ("Not saved"); Malay labels; the course home (one line per
part, its progress import merges an ink backup, "Erase all progress" keeps the ink); no page errors; a 390 px
phone without sideways overflow.
Nothing leaves the machine: the font sheet is served empty, every other outside request is refused.
"""
import http.server, json, pathlib, socketserver, sys, threading
from playwright.sync_api import sync_playwright

SITE = pathlib.Path(__file__).resolve().parent.parent.parent
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(SITE), **k)
    def log_message(self, *a): pass
class Q(socketserver.ThreadingTCPServer): allow_reuse_address = True; daemon_threads = True
srv = Q(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{port}/"
fails, npass = [], 0
def check(cond, msg):
    global npass
    if cond: npass += 1
    else: fails.append(msg); print("FAIL " + msg)

P1, P2, P3 = "01-heat-transfer-1/index.html", "02-heat-transfer-2/index.html", "03-plane-stress-1/index.html"
KEY = "seaa4243-slideink-v1"
STORE = "() => { try { return JSON.parse(localStorage.getItem('%s') || 'null'); } catch (e) { return 'ERR'; } }" % KEY
BLOCK = "Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); };"

def new_page(ctx, path, init=None):
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route(lambda u: not u.startswith(BASE), lambda r: r.fulfill(status=200, content_type="text/css", body="") if "fonts.googleapis" in r.request.url else r.abort())
    if init: pg.add_init_script(init)
    pg.goto(BASE + path); pg.wait_for_timeout(500)
    return pg, errs
def slides_ready(pg):
    pg.wait_for_function("document.querySelectorAll('#svcv .sl').length > 5", timeout=10000); pg.wait_for_timeout(250)
def count(pg): return pg.inner_text("#svcount").split("/")[0].strip()
def paths(pg): return pg.evaluate("document.querySelectorAll('#svframe .ik-layer path').length")
def stored(pg, sid):
    s = pg.evaluate(STORE); return (s or {}).get("s", {}).get(sid, {}).get("k", []) if s not in (None, "ERR") else []
def stroke(pg, pts, steps=5):
    """draw with the mouse through points given as fractions of the slide frame"""
    r = pg.evaluate("() => { const b = document.querySelector('#svframe').getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }")
    X = lambda x, y: (r[0] + x * r[2], r[1] + y * r[3])
    pg.mouse.move(*X(*pts[0])); pg.mouse.down()
    for q in pts[1:]: pg.mouse.move(*X(*q), steps=steps)
    pg.mouse.up(); pg.wait_for_timeout(80)
LINE_A = [(0.10, 0.50), (0.20, 0.55), (0.35, 0.50), (0.50, 0.58)]
LINE_B = [(0.55, 0.30), (0.62, 0.35), (0.70, 0.32)]

with sync_playwright() as p:
    b = p.chromium.launch()

    # ================= 1. where the row is =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    for path, want in ((P1, 1), (P2, 1), (P3, 0)):
        pg, errs = new_page(ctx, path + "#slides")
        n = pg.evaluate("[document.querySelectorAll('.ik-ctl').length, document.querySelectorAll('#svframe .ik-layer').length, !!window.RZInk]")
        check(n == [want, want, bool(want)], f"{path}: the ink row and layer {'present' if want else 'absent'} ({n})")
        if want:
            check(pg.evaluate("document.querySelector('.ik-ctl').previousElementSibling.classList.contains('slidebar')"), f"{path}: the row sits right under the slide bar")
            check(pg.evaluate("document.querySelector('.ik-tools').hidden") and pg.get_attribute("#ikbtn", "aria-pressed") == "false", f"{path}: the tools are hidden until writing is turned on")
        check(not errs, f"{path}: no page errors {errs[:2]}")
        pg.close()

    # ================= 2. writing, per slide, after a reload =================
    pg, errs = new_page(ctx, P1 + "#slides-5"); slides_ready(pg)
    box = pg.locator("#svframe").bounding_box(); pg.mouse.click(box["x"] + 0.8 * box["width"], box["y"] + 0.5 * box["height"]); pg.wait_for_timeout(150)
    check(count(pg) == "6", f"not writing: a click on the right half of the slide turns it ({count(pg)})")
    pg.click("#svprev"); pg.wait_for_timeout(150); pg.click("#ikbtn")
    check(pg.get_attribute("#ikbtn", "aria-pressed") == "true" and not pg.evaluate("document.querySelector('.ik-tools').hidden") and pg.evaluate("document.getElementById('svframe').classList.contains('ik-on')"), "writing on: button pressed, tools shown, frame marked")
    check(pg.get_attribute('.ik-sw[data-pen="r"]', "aria-pressed") == "true", "the red pen is the first tool")
    stroke(pg, LINE_A)
    check(count(pg) == "5", f"writing: drawing (a click on the slide) does not turn it ({count(pg)})")
    k = stored(pg, "p1/5")
    check(len(k) == 1 and k[0]["c"] == "r" and len(k[0]["p"]) >= 4 and all(isinstance(v, int) for v in k[0]["p"]), f"a stroke stored for p1/5 in whole slide units ({k[:1]})")
    xs, ys = k[0]["p"][0::2], k[0]["p"][1::2]
    check(abs(xs[0] - 192) <= 6 and abs(ys[0] - 540) <= 6 and abs(xs[-1] - 960) <= 6 and abs(ys[-1] - 626) <= 6, f"the stroke's ends in slide units (1920 x 1080): {xs[0]},{ys[0]} to {xs[-1]},{ys[-1]}")
    check(pg.inner_text(".ik-st").startswith("Saved in this browser"), f"the status says Saved ({pg.inner_text('.ik-st')!r})")
    pg.click('.ik-sw[data-pen="y"]'); stroke(pg, [(0.1, 0.3), (0.45, 0.3)])
    pg.click('.ik-sw[data-pen="b"]'); stroke(pg, LINE_B)
    k = stored(pg, "p1/5")
    check([s["c"] for s in k] == ["r", "y", "b"] and paths(pg) == 3, f"three strokes: red, highlighter, blue ({[s['c'] for s in k]}, {paths(pg)} paths)")
    check(pg.evaluate("document.querySelector('#svframe .ik-layer path').getAttribute('stroke-opacity')") == "0.4", "the highlighter is drawn first (under the pens) and see-through")
    # the arrows still turn the slide while writing, also with the focus on a tool; Space presses a tool
    pg.focus('.ik-sw[data-pen="g"]'); pg.keyboard.press("Space"); pg.wait_for_timeout(100)
    check(pg.get_attribute('.ik-sw[data-pen="g"]', "aria-pressed") == "true" and count(pg) == "5", f"Space on the green pen chooses it and does not turn the slide ({count(pg)})")
    pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(200)
    check(count(pg) == "6" and paths(pg) == 0 and pg.get_attribute("#ikbtn", "aria-pressed") == "true", f"ArrowRight on a tool turns to slide 6, which has no ink, still writing ({count(pg)}, {paths(pg)})")
    stroke(pg, LINE_A)
    check(len(stored(pg, "p1/6")) == 1 and len(stored(pg, "p1/5")) == 3, "slide 6 keeps its own stroke, slide 5 its three")
    pg.keyboard.press("ArrowLeft"); pg.wait_for_timeout(200)
    check(count(pg) == "5" and paths(pg) == 3, f"back on slide 5 its three strokes are drawn ({paths(pg)})")
    # eraser, undo, clear
    pg.click(".ik-er"); stroke(pg, [(0.60, 0.29), (0.63, 0.37)])
    check([s["c"] for s in stored(pg, "p1/5")] == ["r", "y"], f"the eraser removes the whole blue stroke it touched ({[s['c'] for s in stored(pg, 'p1/5')]})")
    pg.click(".ik-undo"); pg.wait_for_timeout(80)
    check([s["c"] for s in stored(pg, "p1/5")] == ["r", "y", "b"], "Undo brings the erased stroke back, in its place")
    pg.click('.ik-sw[data-pen="k"]'); stroke(pg, LINE_B); pg.keyboard.press("Control+z"); pg.wait_for_timeout(80)
    check(len(stored(pg, "p1/5")) == 3, "Ctrl+Z takes back the last stroke")
    pg.click(".ik-clr"); pg.wait_for_timeout(80)
    check(len(stored(pg, "p1/5")) == 3 and pg.inner_text(".ik-clr").startswith("Tap again"), "Clear this slide: the first tap only arms it")
    pg.click(".ik-clr"); pg.wait_for_timeout(80)
    check(stored(pg, "p1/5") == [] and paths(pg) == 0 and "p1/5" not in pg.evaluate(STORE)["s"], "the second tap clears the slide and removes it from storage")
    pg.click(".ik-undo"); pg.wait_for_timeout(80)
    check(len(stored(pg, "p1/5")) == 3 and paths(pg) == 3, "Undo brings a cleared slide back")
    check(pg.evaluate("document.querySelector('.ik-undo').disabled") is False and pg.evaluate("document.querySelector('.ik-clr').disabled") is False, "Undo and Clear are enabled with ink on the slide")
    # Esc ends writing; a click turns the slide again
    pg.keyboard.press("Escape"); pg.wait_for_timeout(80)
    check(pg.get_attribute("#ikbtn", "aria-pressed") == "false" and pg.evaluate("document.querySelector('.ik-tools').hidden"), "Esc ends writing")
    check(paths(pg) == 3, "the ink stays visible when not writing")
    pg.reload(); slides_ready(pg)
    check(count(pg) == "5" and paths(pg) == 3, f"after a reload slide 5 shows its three strokes ({count(pg)}, {paths(pg)})")
    # Done, and leaving the Slides tab, end writing
    pg.click("#ikbtn"); pg.click(".ik-done"); pg.wait_for_timeout(60)
    check(pg.get_attribute("#ikbtn", "aria-pressed") == "false" and pg.evaluate("document.activeElement.id") == "ikbtn", "Done ends writing and gives the focus back to the button")
    pg.click("#ikbtn"); pg.click("#t-notes"); pg.wait_for_timeout(100); pg.click("#t-slides"); pg.wait_for_timeout(200)
    check(pg.get_attribute("#ikbtn", "aria-pressed") == "false", "leaving the Slides tab ends writing")
    # the same ink at another width: the path's numbers are in slide units, the frame scales them
    d1 = pg.evaluate("document.querySelector('#svframe .ik-layer path').getAttribute('d')")
    pg.set_viewport_size({"width": 900, "height": 900}); pg.wait_for_timeout(300)
    d2 = pg.evaluate("document.querySelector('#svframe .ik-layer path').getAttribute('d')")
    vb = pg.evaluate("document.querySelector('#svframe .ik-layer').getAttribute('viewBox')")
    check(d1 == d2 and vb == "0 0 1920 1080", "at another width the ink is the same path in slide units (viewBox 0 0 1920 1080)")
    pg.set_viewport_size({"width": 1400, "height": 900}); pg.wait_for_timeout(200)
    # full screen: the row goes onto the slide and comes back
    pg.click("#svfull"); pg.wait_for_timeout(400)
    fs = pg.evaluate("[!!document.fullscreenElement, document.querySelector('.ik-ctl').parentNode.id, document.querySelector('.ik-ctl').classList.contains('ik-float')]")
    check(fs == [True, "svstage", True], f"full screen: the ink row floats on the slide ({fs})")
    pg.evaluate("document.exitFullscreen()"); pg.wait_for_timeout(400)
    back = pg.evaluate("[document.querySelector('.ik-ctl').previousElementSibling.classList.contains('slidebar'), document.querySelector('.ik-ctl').classList.contains('ik-float')]")
    check(back == [True, False], f"after full screen the row is back under the slide bar ({back})")
    check(not errs, f"part 1 writing: no page errors {errs[:2]}")

    # ================= 3. My notebook =================
    check(pg.inner_text("#ikbook .ik-n") == "2", f"My notebook shows 2 slides written on ({pg.inner_text('#ikbook .ik-n')!r})")
    pg.click("#ikbook"); pg.wait_for_timeout(300)
    cards = pg.evaluate("[...document.querySelectorAll('dialog.ik-dlg .ik-card')].map(c => [c.getAttribute('data-slide'), c.querySelectorAll('.ik-ink path').length, c.querySelectorAll('.cv .sl').length])")
    check(cards == [["5", 3, 1], ["6", 1, 1]], f"one card per slide written on, with the slide and its ink ({cards})")
    check(pg.evaluate("document.querySelector('dialog.ik-dlg').open") and pg.inner_text("dialog.ik-dlg .ik-bk").startswith("No backup file yet"), "the dialog opens and asks for a backup file")
    pg.click('dialog.ik-dlg .ik-card[data-slide="6"]'); pg.wait_for_timeout(250)
    check(not pg.evaluate("document.querySelector('dialog.ik-dlg').open") and count(pg) == "6" and paths(pg) == 1, f"a card closes the dialog and goes to its slide ({count(pg)})")
    pg.evaluate("window.print = () => { window.__pp = [...document.querySelectorAll('.ik-print .ik-pp')].map(p => p.querySelectorAll('.ik-ink path').length); window.__cls = document.documentElement.classList.contains('ik-printing'); }")
    pg.click("#ikbook"); pg.wait_for_timeout(200); pg.click("dialog.ik-dlg .ik-pr1"); pg.wait_for_timeout(500)
    check(pg.evaluate("window.__pp") == [3, 1] and pg.evaluate("window.__cls"), f"print 'the slides I wrote on': two pages with their ink ({pg.evaluate('window.__pp')})")
    pg.click("#ikbook"); pg.wait_for_timeout(200); pg.click("dialog.ik-dlg .ik-pra"); pg.wait_for_timeout(600)
    pp = pg.evaluate("window.__pp")
    check(len(pp) == 49 and pp[4] == 3 and pp[5] == 1 and sum(pp) == 4 and pg.locator(".ik-print").count() == 1, f"print 'all slides': 49 pages, ink on 5 and 6, the earlier print removed ({len(pp)}, {sum(pp)})")
    pg.evaluate("window.dispatchEvent(new Event('afterprint'))"); pg.wait_for_timeout(100)
    check(pg.locator(".ik-print").count() == 0 and not pg.evaluate("document.documentElement.classList.contains('ik-printing')"), "after printing the print pages are removed")
    # the backup file: a real download, imported into a fresh browser
    pg.click("#ikbook"); pg.wait_for_timeout(200)
    with pg.expect_download() as dl:
        pg.click("dialog.ik-dlg .ik-exp")
    pg.wait_for_timeout(300); BF = pathlib.Path(dl.value.path()).read_bytes(); j = json.loads(BF)   # kept in memory: the download goes with its browser
    check(j.get("format") == "rz-slideink" and j.get("course") == "seaa4243" and set(j["data"]["s"]) == {"p1/5", "p1/6"}, f"the backup file holds the two slides ({sorted(j.get('data', {}).get('s', {}))})")
    check(pg.evaluate(STORE)["backup"] > 0 and pg.inner_text("dialog.ik-dlg .ik-bk").startswith("Last backup file"), "the backup date is recorded and shown")
    pg.keyboard.press("Escape"); pg.close(); ctx.close()

    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#slides-5"); slides_ready(pg)
    check(paths(pg) == 0, "a fresh browser has no ink")
    pg.click("#ikbook"); pg.wait_for_timeout(200)
    pg.set_input_files("dialog.ik-dlg .ik-imp", files=[{"name": "bad.json", "mimeType": "application/json", "buffer": b"{ not json"}]); pg.wait_for_timeout(300)
    check(pg.inner_text("dialog.ik-dlg .ik-msg") == "This is not an ink backup of this course." and pg.evaluate(STORE) is None, "a malformed file is refused, nothing written")
    other = json.dumps(dict(j, course="seaa4333")).encode()
    pg.set_input_files("dialog.ik-dlg .ik-imp", files=[{"name": "o.json", "mimeType": "application/json", "buffer": other}]); pg.wait_for_timeout(300)
    check(pg.inner_text("dialog.ik-dlg .ik-msg") == "This is not an ink backup of this course." and pg.evaluate(STORE) is None, "another course's file is refused")
    evil = json.dumps({"format": "rz-slideink", "course": "seaa4243", "data": {"s": {"p1/7": {"k": [{"c": "<svg onload=alert(1)>", "p": [1, 2, 3, 4]}, {"c": "r", "p": ["x", 2]}], "u": 1}, "__proto__": {"k": []}, "p1/../x": {"k": [{"c": "r", "p": [1, 2]}]}}}}).encode()
    pg.set_input_files("dialog.ik-dlg .ik-imp", files=[{"name": "e.json", "mimeType": "application/json", "buffer": evil}]); pg.wait_for_timeout(300)
    check(pg.evaluate(STORE) in (None,) or pg.evaluate(STORE)["s"] == {}, f"bad pens, bad points and bad ids are dropped ({pg.evaluate(STORE)})")
    pg.set_input_files("dialog.ik-dlg .ik-imp", files=[{"name": "f.json", "mimeType": "application/json", "buffer": BF}]); pg.wait_for_timeout(300)
    check(pg.inner_text("dialog.ik-dlg .ik-msg").startswith("Imported: 2 new"), f"the backup file is imported ({pg.inner_text('dialog.ik-dlg .ik-msg')!r})")
    check(paths(pg) == 3 and len(pg.evaluate("document.querySelectorAll('dialog.ik-dlg .ik-card')")) == 2, "the slide in view and the notebook show the imported ink at once")
    pg.set_input_files("dialog.ik-dlg .ik-imp", files=[{"name": "f.json", "mimeType": "application/json", "buffer": BF}]); pg.wait_for_timeout(300)
    check(pg.inner_text("dialog.ik-dlg .ik-msg").startswith("Imported: 0 new, 0 updated, 2 already up to date"), "importing the same file again changes nothing")
    pg.keyboard.press("Escape")
    # two tabs writing on different slides keep each other's ink
    tb, errs_b = new_page(ctx, P1 + "#slides-8"); slides_ready(tb)
    tb.click("#ikbtn"); stroke(tb, LINE_A)
    pg.click("#ikbtn"); stroke(pg, LINE_B); pg.wait_for_timeout(150)
    s = pg.evaluate(STORE)["s"]
    check(set(s) == {"p1/5", "p1/6", "p1/8"} and len(s["p1/5"]["k"]) == 4, f"two tabs: tab B's slide 8 and tab A's new stroke on 5 are both kept ({sorted(s)})")
    check(tb.inner_text("#ikbook .ik-n") == "3", "the other tab's count follows")
    check(not errs and not errs_b, f"import and two tabs: no page errors {(errs + errs_b)[:2]}")
    tb.close()
    # Malay labels
    pg.click("#btn-lang"); pg.wait_for_timeout(200)
    check(pg.inner_text("#ikbtn").strip() == "✎ Conteng saya" and pg.get_attribute('.ik-sw[data-pen="w"]', "aria-label") == "Pen putih (untuk slide gelap)", f"Malay: the labels follow ({pg.inner_text('#ikbtn')!r})")
    pg.click("#btn-lang"); pg.close(); ctx.close()

    # ================= 4. storage that throws =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#slides-3", init=BLOCK); slides_ready(pg)
    pg.click("#ikbtn"); stroke(pg, LINE_A)
    check(pg.inner_text(".ik-st").startswith("Not saved") and pg.evaluate("document.querySelector('.ik-st').hasAttribute('data-bad')") and paths(pg) == 1, f"storage full: 'Not saved', the stroke still on screen ({pg.inner_text('.ik-st')!r})")
    check(not errs, f"storage full: no page errors {errs[:2]}")
    pg.close(); ctx.close()

    # ================= 5. the course home =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    hp, herrs = new_page(ctx, "index.html")
    check(hp.inner_text("#ikhome") == "No slide written on yet.", f"home: nothing written yet ({hp.inner_text('#ikhome')!r})")
    hp.on("filechooser", lambda f: None)
    hp.set_input_files("#impfile", files=[{"name": "f.json", "mimeType": "application/json", "buffer": BF}]); hp.wait_for_timeout(400)
    check(hp.inner_text("#impmsg").startswith("Slide ink imported: 2 new"), f"home Import merges an ink backup and says so ({hp.inner_text('#impmsg')!r})")
    check(hp.inner_text("#ikhome") == "2D Heat Transfer · Part 1: 2 slides" and hp.get_attribute("#ikhome a", "href") == "01-heat-transfer-1/index.html#slides-5", f"home: one line per part, linked to the first slide ({hp.inner_text('#ikhome')!r})")
    hp.evaluate("localStorage.setItem('seaa4243-p1-v1', JSON.stringify({pct: 10}))")
    hp.click("#resetall"); hp.click("#resetall"); hp.wait_for_timeout(200)
    check(hp.evaluate("localStorage.getItem('seaa4243-p1-v1')") is None and len(hp.evaluate(STORE)["s"]) == 2, "home: Erase all progress erases progress and keeps the ink")
    with hp.expect_download() as dl:
        hp.click("#expbtn")
    hp.wait_for_timeout(400); pj = json.loads(pathlib.Path(dl.value.path()).read_text())
    check(KEY in pj.get("data", {}) and hp.evaluate(STORE)["backup"] > 0, "home: the progress export carries the ink and counts as a backup")
    check(not herrs, f"home: no page errors {herrs[:2]}")
    hp.close(); ctx.close()

    # ================= 6. a phone =================
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    for path in (P1, P2):
        pg, errs = new_page(ctx, path + "#slides-2"); slides_ready(pg); pg.click("#ikbtn"); pg.wait_for_timeout(150)
        ov = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        ok = pg.evaluate("[...document.querySelectorAll('.ik-ctl button')].filter(x => x.offsetParent).every(x => x.getBoundingClientRect().height >= 30)")
        check(ov <= 0 and ok, f"{path} at 390 px: no sideways overflow, the tool buttons at least 30 px tall ({ov})")
        pg.tap("#svframe", position={"x": 60, "y": 60}); pg.wait_for_timeout(150)
        check(count(pg) == "2", f"{path} at 390 px: a tap on the slide while writing does not turn it ({count(pg)})")
        check(not errs, f"{path} 390 px: no page errors {errs[:2]}")
        pg.close()
    ctx.close()
    b.close()
print(f"\n{npass} checks passed, {len(fails)} failed"); sys.exit(1 if fails else 0)
