"""Functional test of My notes and My notebook (shared/mynotes.js) in headless Chromium.

    python3 functest_mynotes.py

Parts 1-2 carry the feature, Part 3 does not. The checks: a "+ My note" button on every notes section and
worked example of Parts 1-2 (and on the slide bar), none on Part 3; a note written, autosaved and found again
after a reload (also when the page is left before the autosave); the ★ and ? marks; Close and reopen; delete needs
two taps; a note left empty is removed from storage; a note longer than the 20 000-character limit; the slide note
follows the slide in view (and keys typed in it never turn the slide; #slides-N opens it); the notebook dialog from
the header button (course order across Parts 1 and 2, search, filters, delete, "Open there" on the same page, on a
slide and on another part); notebook.html with the same notes and its Print button; the backup file (a real
download, from the page and from the dialog) imported into a fresh browser, the newer edit winning per note; the
course home's progress file restoring the notes; malformed and foreign files refused with nothing changed; two
tabs that save different notes; Malay; storage that throws on every write, and storage refused outright; the course
home (count line, progress import merges the notes, "Erase all progress" keeps them); a 390 px phone.
Section 10 holds one regression check (or more) for each defect the review of the prototype confirmed and fixed: a
focused card in a background tab follows another tab's edit and a delete in notebook.html, and a mark on a stale card
never writes old text back; an armed Delete is dropped when the slide changes; an unsaved slide note keeps its text
and warning after Next; maxLength 20 000 on the box; up to three '-broken' copies of an unreadable store, then no
write at all; future timestamps clamped on import; a non-string "course" refused without a page error; the course
home imports a notebook backup and its progress export counts as a backup; Import is a real button reached by Tab;
Space, arrows, End on note controls never page the slides (Escape still closes the dialog); print shows a closed card
that has a note; the header search ignores the note controls' words; the marks take no border from course.css .q;
accessible names, label in name, focus return, ★ contrast; the Dr RJ panel on Parts 1-2; two header rows at 390 px.
Section 11 covers the second review round (defects the first fixes could have brought): "/" from a note control still
reaches the header search; no title on the note box after a language switch; print shows only the marks that are set;
a resync with no change keeps the focus in the open notebook; an unreadable store has its own message, a copy to
download and a fresh start offered only after it; a slide note held back by full storage goes to its own slide once
saved, and the card then follows the slide in view; an empty "course" refused; a future date kept no later than now.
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
KEY = "seaa4243-mynotes-v1"
STORE = "() => { try { return JSON.parse(localStorage.getItem('%s') || 'null'); } catch (e) { return 'ERR'; } }" % KEY
NOTES = "() => { try { const s = JSON.parse(localStorage.getItem('%s') || 'null'); return s ? s.notes : {}; } catch (e) { return {}; } }" % KEY
PLACES = """() => ({ notes: [...document.querySelectorAll('#v-notes section.nsec')].filter(s => s.id && s.querySelector('h2')).map(s => s.id),
  examples: [...document.querySelectorAll('#v-examples section.xsec')].filter(s => s.id && s.querySelector('h2')).map(s => s.id),
  btns: Object.fromEntries([...document.querySelectorAll('#v-notes section.nsec, #v-examples section.xsec')].map(s => [s.id, s.querySelectorAll('.mn-btn').length])),
  slideBtn: document.querySelectorAll('#v-slides .slidebar .mn-btn').length, header: document.querySelectorAll('#mnbookbtn').length,
  all: document.querySelectorAll('.mn-btn').length, api: !!window.RZNotes })"""
SETTLE = "() => new Promise(done => { let y = scrollY, n = 0; const t = setInterval(() => { if (scrollY === y) { if (++n >= 4) { clearInterval(t); done(scrollY); } } else { y = scrollY; n = 0; } }, 70); })"
CARD = """id => { const c = document.getElementById('mn-' + id.replace(/\\//g, '-')); if (!c) return null;
  const b = document.querySelector('[aria-controls="' + c.id + '"]'), st = c.querySelector('.mn-st'), v = s => s.getAttribute('aria-pressed') === 'true';
  return { shown: !c.hidden && c.getClientRects().length > 0, text: c.querySelector('textarea').value, st: st.innerText.replace(/\\s+/g, ' ').trim(), bad: st.hasAttribute('data-bad'),
    star: v(c.querySelector('[data-tag=star]')), q: v(c.querySelector('[data-tag=q]')), del: c.querySelector('.mn-foot .mn-link:nth-of-type(2)').innerText.trim(),
    btn: b ? b.innerText.replace(/\\s+/g, ' ').trim() : null, has: b ? b.getAttribute('data-has') : null, exp: b ? b.getAttribute('aria-expanded') : null,
    title: b ? b.title : null, focusBtn: document.activeElement === b }; }"""
BOOK = """root => { const r = document.querySelector(root); if (!r) return null; const T = e => e ? e.innerText.replace(/\\s+/g, ' ').trim() : '';
  return { ids: [...r.querySelectorAll('.mn-item')].map(a => a.getAttribute('data-id')), parts: [...r.querySelectorAll('.mn-ph')].map(T),
    sum: T(r.querySelector('.mn-sum')), bk: T(r.querySelector('.mn-bk')), msg: T(r.querySelector('.mn-msg')), empty: T(r.querySelector('.mn-empty')),
    texts: [...r.querySelectorAll('.mn-item .mn-it')].map(e => e.textContent), hrefs: [...r.querySelectorAll('.mn-item .mn-act[href]')].map(a => a.getAttribute('href')),
    print: r.querySelectorAll('.mn-print-btn').length, pageLink: [...r.querySelectorAll('.mn-acts a')].map(a => a.getAttribute('href')),
    ph: (r.querySelector('.mn-q') || {}).placeholder, filt: [...r.querySelectorAll('.mn-filter button')].map(T) }; }"""

def new_page(ctx, path, init=None):
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route(lambda u: not u.startswith(BASE), lambda r: r.fulfill(status=200, content_type="text/css", body="") if "fonts.googleapis" in r.request.url else r.abort())
    if init: pg.add_init_script(init)
    pg.goto(BASE + path); pg.wait_for_timeout(700)
    return pg, errs
def pid(part, view, anchor): return f"p{part}/{view}/{anchor}"
def card_sel(i): return "#mn-" + i.replace("/", "-")
def open_card(pg, i):
    """open the card of place i with its button (the button of a notes section or an example lives in the bar just above the card)"""
    if not pg.evaluate("id => !document.getElementById(id).hidden", card_sel(i)[1:]):
        pg.locator(f'[aria-controls="{card_sel(i)[1:]}"]').click(); pg.wait_for_timeout(120)
def write(pg, i, text, wait=800):
    open_card(pg, i); pg.locator(card_sel(i) + " textarea").fill(text); pg.wait_for_timeout(wait)

with sync_playwright() as p:
    b = p.chromium.launch()

    # ================= 1. where the buttons are =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    places = {}
    for part, path in ((1, P1), (2, P2), (3, P3)):
        pg, errs = new_page(ctx, path + "#notes"); info = pg.evaluate(PLACES); places[part] = info
        if part < 3:
            check(len(info["notes"]) >= 3 and len(info["examples"]) >= 1, f"part {part}: has notes sections and examples ({len(info['notes'])}, {len(info['examples'])})")
            check(all(info["btns"][s] == 1 for s in info["notes"] + info["examples"]), f"part {part}: exactly one note button in every notes section and example {info['btns']}")
            check(info["slideBtn"] == 1 and info["header"] == 1 and info["api"], f"part {part}: a note button on the slide bar and #mnbookbtn in the header")
            check(info["all"] == len(info["notes"]) + len(info["examples"]) + 1, f"part {part}: no stray note buttons ({info['all']})")
        else:
            check(info["all"] == 0 and info["header"] == 0 and not info["api"], f"part 3: no note button, no notebook button, no RZNotes ({info})")
        check(not errs, f"part {part}: no page errors {errs[:2]}")
        pg.close()
    ctx.close()
    N1, X1, N2, X2 = places[1]["notes"], places[1]["examples"], places[2]["notes"], places[2]["examples"]

    # ================= 2. one note on a part page =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#notes"); T = "part 1"
    a = pid(1, "notes", N1[1])
    c0 = pg.evaluate(CARD, a)
    check(c0 and not c0["shown"] and c0["has"] == "0" and c0["btn"] == "+ My note" and c0["exp"] == "false", f"{T}: card closed at load, button '+ My note' ({c0})")
    TXT = "Fourier's law: q = -k dT/dx\nThe minus sign: heat flows from hot to cold <b>not bold</b>"
    open_card(pg, a); c = pg.evaluate(CARD, a)
    check(c["shown"] and c["exp"] == "true" and pg.evaluate("document.activeElement.tagName") == "TEXTAREA", f"{T}: the button opens the card and puts the caret in the text")
    pg.locator(card_sel(a) + " textarea").fill(TXT); pg.wait_for_timeout(100)
    check(pg.evaluate(CARD, a)["st"].startswith("Saving"), f"{T}: 'Saving…' while typing")
    pg.wait_for_timeout(800); c = pg.evaluate(CARD, a); n = pg.evaluate(NOTES).get(a)
    check(c["st"].startswith("Saved in this browser"), f"{T}: autosaved ({c['st']!r})")
    check(n and n["text"] == TXT and n["page"] == "01-heat-transfer-1" and n["t"][0] and n["pt"][0] and n["u"] > 0, f"{T}: stored under {a} with text, page and titles ({n})")
    check(c["has"] == "1" and c["btn"] == "My note" and pg.evaluate("document.querySelector('#mnbookbtn .mn-n').textContent") == "1", f"{T}: button 'My note', header count 1 ({c['btn']!r})")
    pg.reload(); pg.wait_for_timeout(700); c = pg.evaluate(CARD, a)
    check(c["shown"] and c["text"] == TXT, f"{T}: after a reload the note is shown with its text, line breaks kept")
    # marks
    pg.click(card_sel(a) + " [data-tag=star]"); pg.wait_for_timeout(150); c = pg.evaluate(CARD, a); n = pg.evaluate(NOTES)[a]
    check(c["star"] and n["star"] and not n["q"] and "★" in c["btn"], f"{T}: ★ Important set, stored, shown on the button ({c['btn']!r})")
    pg.click(card_sel(a) + " [data-tag=q]"); pg.wait_for_timeout(150); n = pg.evaluate(NOTES)[a]; c = pg.evaluate(CARD, a)
    check(n["star"] and n["q"] and "?" in c["btn"], f"{T}: ? Not clear yet set too")
    pg.click(card_sel(a) + " [data-tag=star]"); pg.wait_for_timeout(150); n = pg.evaluate(NOTES)[a]
    check(not n["star"] and n["q"], f"{T}: ★ pressed again clears it")
    pg.reload(); pg.wait_for_timeout(700); c = pg.evaluate(CARD, a)
    check(not c["star"] and c["q"], f"{T}: the marks come back after a reload")
    # Close and reopen
    pg.click(card_sel(a) + " .mn-foot .mn-link:nth-of-type(1)"); pg.wait_for_timeout(150); c = pg.evaluate(CARD, a)
    check(not c["shown"] and c["exp"] == "false" and c["focusBtn"], f"{T}: Close hides the card, focus back on the button")
    check(pg.evaluate(NOTES).get(a, {}).get("text") == TXT, f"{T}: Close keeps the note")
    pg.locator(f'[aria-controls="{card_sel(a)[1:]}"]').click(); pg.wait_for_timeout(150); c = pg.evaluate(CARD, a)
    check(c["shown"] and c["text"] == TXT and c["exp"] == "true", f"{T}: the button reopens it with the text")
    # delete needs two taps
    DEL = card_sel(a) + " .mn-foot .mn-link:nth-of-type(2)"
    pg.click(DEL); pg.wait_for_timeout(120); c = pg.evaluate(CARD, a)
    check(a in pg.evaluate(NOTES) and c["shown"] and c["del"].startswith("Tap again"), f"{T}: the first tap on Delete only arms it ({c['del']!r})")
    pg.wait_for_timeout(4300); c = pg.evaluate(CARD, a)
    check(c["del"] == "Delete note" and a in pg.evaluate(NOTES), f"{T}: the armed Delete falls back after 4 s")
    pg.click(DEL); pg.wait_for_timeout(100); pg.click(DEL); pg.wait_for_timeout(150); c = pg.evaluate(CARD, a)
    check(a not in pg.evaluate(NOTES) and not c["shown"] and c["btn"] == "+ My note" and c["has"] == "0", f"{T}: two taps delete the note ({c['btn']!r})")
    check(pg.evaluate("document.querySelector('#mnbookbtn .mn-n').textContent") == "", f"{T}: header count gone after the delete")
    # a note left empty is removed; a mark alone keeps it
    e = pid(1, "notes", N1[2])
    write(pg, e, "temporary"); check(e in pg.evaluate(NOTES), f"{T}: temporary note stored")
    pg.locator(card_sel(e) + " textarea").fill(""); pg.wait_for_timeout(800)
    check(e not in pg.evaluate(NOTES), f"{T}: a note emptied by the student is removed from storage")
    check(pg.evaluate(CARD, e)["st"].startswith("Note deleted"), f"{T}: and says so ({pg.evaluate(CARD, e)['st']!r})")
    pg.locator(card_sel(e) + " textarea").fill("   \n  "); pg.wait_for_timeout(800)
    check(e not in pg.evaluate(NOTES), f"{T}: white space alone is not stored")
    pg.click(card_sel(e) + " [data-tag=star]"); pg.wait_for_timeout(150)
    check(pg.evaluate(NOTES).get(e, {}).get("star") is True, f"{T}: a ★ alone, with no text, is kept")
    pg.click(card_sel(e) + " [data-tag=star]"); pg.wait_for_timeout(150)
    check(e not in pg.evaluate(NOTES), f"{T}: clearing the ★ of a note with no text removes it")
    check(pg.evaluate("localStorage.getItem('%s-broken')" % KEY) is None, f"{T}: no '-broken' copy made")
    # typed and left at once (before the half-second autosave): the page saves it on the way out
    open_card(pg, e); pg.locator(card_sel(e) + " textarea").fill("typed just before a reload"); pg.reload(); pg.wait_for_timeout(700)
    check(pg.evaluate(NOTES).get(e, {}).get("text") == "typed just before a reload" and pg.evaluate(CARD, e)["text"] == "typed just before a reload", f"{T}: text typed just before leaving the page is kept")
    # a long note: either all of it is kept, or the box stops the student at the limit (never "Saved" with the end cut off)
    LONG = "0123456789" * 2500
    open_card(pg, e); pg.locator(card_sel(e) + " textarea").fill(LONG); pg.wait_for_timeout(800)
    lim = pg.evaluate("s => document.querySelector(s).maxLength", card_sel(e) + " textarea"); got = len(pg.evaluate(NOTES).get(e, {}).get("text", ""))
    check(got == len(LONG) or 0 < lim <= got, f"{T}: a {len(LONG)}-character note is kept whole or limited by the box (stored {got}, textarea maxlength {lim}, status {pg.evaluate(CARD, e)['st']!r})")
    pg.locator(card_sel(e) + " textarea").fill(""); pg.wait_for_timeout(800)
    check(e not in pg.evaluate(NOTES), f"{T}: long note emptied again")
    # the slide note follows the slide
    pg.evaluate("window.RZ.show('slides')"); pg.wait_for_function("document.querySelectorAll('#svcv .sl').length > 5", timeout=8000); pg.wait_for_timeout(300)
    pg.evaluate("window.RZ.goTo('slides', '1')"); pg.wait_for_timeout(200)
    SC = "#v-slides .mn-card"; SB = "#v-slides .slidebar .mn-btn"
    def slide_state():
        return pg.evaluate("""() => { const c = document.querySelector('#v-slides .mn-card'), b = document.querySelector('#v-slides .slidebar .mn-btn');
          return { n: (document.getElementById('svcount') || {}).textContent, shown: !c.hidden, text: c.querySelector('textarea').value, btn: b.innerText.replace(/\\s+/g, ' ').trim(), has: b.getAttribute('data-has') }; }""")
    pg.click("#svnext"); pg.wait_for_timeout(120); pg.click("#svnext"); pg.wait_for_timeout(200)
    s = slide_state(); check(s["n"].startswith("3 /") and not s["shown"] and s["btn"] == "+ My note", f"{T}: on slide 3, no slide note yet ({s})")
    pg.click(SB); pg.wait_for_timeout(120); pg.locator(SC + " textarea").fill("Slide three: the control volume"); pg.wait_for_timeout(800)
    check(pg.evaluate(NOTES).get(pid(1, "slides", 3), {}).get("text") == "Slide three: the control volume", f"{T}: slide note stored under {pid(1, 'slides', 3)}")
    pg.click("#svnext"); pg.wait_for_timeout(250); s = slide_state()
    check(s["n"].startswith("4 /") and not s["shown"] and s["text"] == "" and s["has"] == "0", f"{T}: slide 4: the slide note is empty and closed ({s})")
    check(pid(1, "slides", 4) not in pg.evaluate(NOTES), f"{T}: moving on stores nothing for slide 4")
    pg.click("#svprev"); pg.wait_for_timeout(250); s = slide_state()
    check(s["n"].startswith("3 /") and s["shown"] and s["text"] == "Slide three: the control volume" and s["has"] == "1", f"{T}: back on slide 3: the note is there ({s})")
    # typed then moved at once (no wait for the autosave): the text goes with slide 3, not to slide 4
    pg.locator(SC + " textarea").fill("Slide three: the control volume, edited"); pg.click("#svnext"); pg.wait_for_timeout(300)
    ns = pg.evaluate(NOTES)
    check(ns.get(pid(1, "slides", 3), {}).get("text") == "Slide three: the control volume, edited" and pid(1, "slides", 4) not in ns, f"{T}: text typed just before turning the page stays with slide 3")
    # keys typed in the slide note (space, arrows, Home, End) edit the text and never turn the slide
    pg.click("#svprev"); pg.wait_for_timeout(250); pg.locator(SC + " textarea").click(); pg.keyboard.press("End")
    pg.keyboard.type(" a b"); pg.keyboard.press("ArrowLeft"); pg.keyboard.press("ArrowRight"); pg.keyboard.press("Home"); pg.keyboard.press("End"); pg.keyboard.press("PageDown"); pg.wait_for_timeout(800)
    s = slide_state()
    check(s["n"].startswith("3 /") and s["text"] == "Slide three: the control volume, edited a b", f"{T}: typing in the slide note does not turn the slide ({s['n']}, {s['text']!r})")
    pg.locator(SC + " textarea").fill("Slide three: the control volume"); pg.wait_for_timeout(800)
    # the route #slides-3 in a new tab opens slide 3 with its note
    pgs, errs_s = new_page(ctx, P1 + "#slides-3"); pgs.wait_for_function("document.querySelectorAll('#svcv .sl').length > 5", timeout=8000); pgs.wait_for_timeout(400)
    s = pgs.evaluate("""() => { const c = document.querySelector('#v-slides .mn-card'); return { n: document.getElementById('svcount').textContent, shown: !c.hidden, text: c.querySelector('textarea').value }; }""")
    check(s["n"].startswith("3 /") and s["shown"] and s["text"] == "Slide three: the control volume", f"{T}: #slides-3 opens slide 3 with its note ({s})")
    check(not errs_s, f"{T} #slides-3: no page errors {errs_s[:2]}")
    pgs.close()
    check(not errs, f"{T}: no page errors {errs[:2]}")

    # ================= 3. notes on both parts, the notebook dialog =================
    pg.evaluate("window.RZ.show('notes')"); pg.wait_for_timeout(200)
    n1a, n1b, x1a = pid(1, "notes", N1[0]), pid(1, "notes", N1[-1]), pid(1, "examples", X1[0])
    write(pg, n1b, "Last section of part one: zebra")          # written first, listed after n1a
    write(pg, n1a, "First section of part one")
    pg.click(card_sel(n1a) + " [data-tag=star]"); pg.wait_for_timeout(150)
    pg.evaluate("window.RZ.show('examples')"); pg.wait_for_timeout(200)
    write(pg, x1a, "Example one: check the units")
    pg.click(card_sel(x1a) + " [data-tag=q]"); pg.wait_for_timeout(150)
    pg2, errs2 = new_page(ctx, P2 + "#notes")
    n2a, x2a = pid(2, "notes", N2[0]), pid(2, "examples", X2[0])
    write(pg2, n2a, "Part two, first section: convection")
    pg2.evaluate("window.RZ.show('examples')"); pg2.wait_for_timeout(200)
    write(pg2, x2a, "Part two example: fin")
    pg2.close()
    pg.wait_for_timeout(300)
    WANT = [n1a, n1b, x1a, pid(1, "slides", 3), n2a, x2a]       # course order: part, then notes, examples, slides, then place order
    check(sorted(pg.evaluate(NOTES)) == sorted(WANT), f"notes stored: {sorted(pg.evaluate(NOTES))}")
    check(pg.evaluate("document.querySelector('#mnbookbtn .mn-n').textContent") == str(len(WANT)), f"part 1: the header count follows the other tab's notes")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    check(pg.evaluate("document.querySelector('dialog.mn-dlg').open"), "dialog: #mnbookbtn opens My notebook")
    bk = pg.evaluate(BOOK, "dialog.mn-dlg")
    check(bk["ids"] == WANT, f"dialog: notes in course order across parts 1 and 2 ({bk['ids']})")
    check(len(bk["parts"]) == 2 and bk["parts"][0] != bk["parts"][1], f"dialog: grouped under two part headings ({bk['parts']})")
    check(bk["sum"].startswith(f"{len(WANT)} notes") and "★ 1 important" in bk["sum"] and "? 1 not clear yet" in bk["sum"], f"dialog: summary line ({bk['sum']!r})")
    check("No backup file yet" in bk["bk"] and bk["print"] == 0 and bk["pageLink"] == ["../notebook.html"], f"dialog: backup reminder, link to the notebook page ({bk['pageLink']})")
    check(bk["hrefs"][-1] == f"../02-heat-transfer-2/index.html#examples-{X2[0]}", f"dialog: link to part 2 ({bk['hrefs'][-1]})")
    pg.locator("dialog.mn-dlg .mn-q").fill("ZEBRA"); pg.wait_for_timeout(150); bk = pg.evaluate(BOOK, "dialog.mn-dlg")
    check(bk["ids"] == [n1b] and pg.evaluate("document.activeElement.classList.contains('mn-q')"), f"dialog: search (case blind) finds one note, the box keeps focus ({bk['ids']})")
    pg.locator("dialog.mn-dlg .mn-q").fill("convection"); pg.wait_for_timeout(150)
    check(pg.evaluate(BOOK, "dialog.mn-dlg")["ids"] == [n2a], "dialog: search in part 2's text")
    pg.locator("dialog.mn-dlg .mn-q").fill("nothing like this"); pg.wait_for_timeout(150); bk = pg.evaluate(BOOK, "dialog.mn-dlg")
    check(bk["ids"] == [] and bk["empty"] == "No note matches.", f"dialog: no match says so ({bk['empty']!r})")
    pg.locator("dialog.mn-dlg .mn-q").fill(""); pg.wait_for_timeout(150)
    pg.click("dialog.mn-dlg .mn-filter button[data-f=star]"); pg.wait_for_timeout(150)
    check(pg.evaluate(BOOK, "dialog.mn-dlg")["ids"] == [n1a], "dialog: ★ filter")
    pg.click("dialog.mn-dlg .mn-filter button[data-f=q]"); pg.wait_for_timeout(150)
    check(pg.evaluate(BOOK, "dialog.mn-dlg")["ids"] == [x1a], "dialog: ? filter")
    pg.click("dialog.mn-dlg .mn-filter button[data-f=all]"); pg.wait_for_timeout(150)
    check(pg.evaluate(BOOK, "dialog.mn-dlg")["ids"] == WANT, "dialog: All shows every note again")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    check(not pg.evaluate("document.querySelector('dialog.mn-dlg').open") and pg.evaluate("document.activeElement.id") == "mnbookbtn", "dialog: Escape closes it, focus back on #mnbookbtn")
    # Open there: same page (a notes section, from the examples view)
    pg.evaluate("window.RZ.show('examples')"); pg.wait_for_timeout(150)
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    pg.click(f'dialog.mn-dlg .mn-item[data-id="{n1b}"] .mn-act[data-mn-go]'); pg.wait_for_timeout(700); pg.evaluate(SETTLE)
    r = pg.evaluate("""id => { const s = document.getElementById(id); return { open: document.querySelector('dialog.mn-dlg').open, view: document.querySelector('.view:not([hidden])').id,
      hash: location.hash, top: s.getBoundingClientRect().top, vh: innerHeight, path: location.pathname }; }""", N1[-1])
    check(not r["open"] and r["view"] == "v-notes" and r["hash"] == "#notes-" + N1[-1] and r["path"].endswith(P1) and -5 <= r["top"] < r["vh"] * 0.6,
          f"dialog: Open there on this page closes the dialog, opens Notes at the section ({r})")
    check(pg.evaluate(CARD, n1b)["shown"], "dialog: Open there shows the note's card")
    # Open there: the slide note on this page
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    pg.click(f'dialog.mn-dlg .mn-item[data-id="{pid(1, "slides", 3)}"] .mn-act[data-mn-go]'); pg.wait_for_timeout(600); s = slide_state()
    check(pg.evaluate("document.querySelector('.view:not([hidden])').id") == "v-slides" and s["n"].startswith("3 /") and s["shown"] and "control volume" in s["text"],
          f"dialog: Open there on a slide note opens slide 3 with its note ({s})")
    # Open there: another part
    pg.evaluate("window.RZ.show('notes')"); pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    pg.click(f'dialog.mn-dlg .mn-item[data-id="{x2a}"] .mn-act[data-mn-go]'); pg.wait_for_load_state("load"); pg.wait_for_timeout(900); pg.evaluate(SETTLE)
    r = pg.evaluate("""id => { const s = document.getElementById(id); return { view: document.querySelector('.view:not([hidden])').id, hash: location.hash, path: location.pathname,
      top: s ? s.getBoundingClientRect().top : null, vh: innerHeight }; }""", X2[0])
    check(r["path"].endswith(P2) and r["view"] == "v-examples" and r["hash"] == "#examples-" + X2[0] and r["top"] is not None and -5 <= r["top"] < r["vh"] * 0.6,
          f"dialog: Open there on a part-2 note opens part 2 at the example ({r})")
    check(pg.evaluate(CARD, x2a)["shown"] and pg.evaluate(CARD, x2a)["text"] == "Part two example: fin", "part 2: the note is shown there")
    check(not errs, f"part pages: no page errors {errs[:2]}")
    check(not errs2, f"part 2 tab: no page errors {errs2[:2]}")

    # ================= 4. notebook.html, the backup file =================
    nb, nerrs = new_page(ctx, "notebook.html"); bk = nb.evaluate(BOOK, "#mnbook")
    check(bk["ids"] == WANT and len(bk["parts"]) == 2, f"notebook.html: the same notes, in the same order ({bk['ids']})")
    check(bk["print"] == 1 and nb.locator(".mn-print-btn").is_visible(), "notebook.html: Print or save as PDF button")
    check(bk["hrefs"][0] == f"01-heat-transfer-1/index.html#notes-{N1[0]}", f"notebook.html: links from the course root ({bk['hrefs'][0]})")
    check(bk["texts"][0] == "First section of part one", "notebook.html: note text shown")
    stored = nb.evaluate(NOTES)
    with nb.expect_download() as dl:
        nb.click("#mnbook .mn-exp")
    d = dl.value; path = d.path(); nb.wait_for_timeout(400)
    check(d.suggested_filename.startswith("seaa4243-my-notes-") and d.suggested_filename.endswith(".json"), f"backup: file name {d.suggested_filename}")
    raw = pathlib.Path(path).read_bytes()                       # the download goes with its browser context: keep the bytes
    BACKUP = [{"name": d.suggested_filename, "mimeType": "application/json", "buffer": raw}]
    try: j = json.loads(raw)
    except Exception as ex: j = {"error": str(ex)}
    check(j.get("format") == "rz-mynotes" and j.get("course") == "seaa4243" and j.get("data", {}).get("notes") == stored, "backup: the file holds every note as stored")
    bk = nb.evaluate(BOOK, "#mnbook")
    check("Last backup file:" in bk["bk"] and nb.evaluate(STORE)["backup"] > 0, f"backup: the date of the last backup is kept and shown ({bk['bk'][:40]!r})")
    check(bk["msg"].startswith("Download started") or bk["msg"].startswith("Saved"), f"backup: message ({bk['msg']!r})")
    # Open there from the notebook page
    nb.click(f'#mnbook .mn-item[data-id="{n2a}"] .mn-act'); nb.wait_for_load_state("load"); nb.wait_for_timeout(800)
    check(nb.url.endswith(P2 + "#notes-" + N2[0]) and nb.evaluate(CARD, n2a)["shown"], f"notebook.html: Open there opens the part ({nb.url})")
    # Open there on a slide note, from the notebook page
    nb.goto(BASE + "notebook.html"); nb.wait_for_timeout(600)
    nb.click(f'#mnbook .mn-item[data-id="{pid(1, "slides", 3)}"] .mn-act'); nb.wait_for_load_state("load")
    nb.wait_for_function("document.querySelectorAll('#svcv .sl').length > 5", timeout=8000); nb.wait_for_timeout(500)
    s = nb.evaluate("""() => { const c = document.querySelector('#v-slides .mn-card'); return { view: document.querySelector('.view:not([hidden])').id, n: document.getElementById('svcount').textContent, shown: !c.hidden, text: c.querySelector('textarea').value }; }""")
    check(nb.url.endswith(P1 + "#slides-3") and s["view"] == "v-slides" and s["n"].startswith("3 /") and s["shown"] and "control volume" in s["text"], f"notebook.html: Open there on a slide note opens slide 3 with its note ({s})")
    check(not nerrs, f"notebook.html: no page errors {nerrs[:2]}")
    # the backup file from the dialog on a part page
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    with pg.expect_download() as dl:
        pg.click("dialog.mn-dlg .mn-exp")
    pg.wait_for_timeout(400)
    try: j2 = json.loads(pathlib.Path(dl.value.path()).read_bytes())
    except Exception as ex: j2 = {"error": str(ex)}
    check(j2.get("format") == "rz-mynotes" and j2.get("data", {}).get("notes") == stored and pg.evaluate(BOOK, "dialog.mn-dlg")["msg"].startswith("Download started"), "dialog: Save a backup file downloads the same notes")
    pg.keyboard.press("Escape")
    # the course home's progress export carries the notes too
    hp, herrs = new_page(ctx, "index.html")
    with hp.expect_download() as dl:
        hp.click("#expbtn")
    hp.wait_for_timeout(300); HOMEFILE = [{"name": "progress.json", "mimeType": "application/json", "buffer": pathlib.Path(dl.value.path()).read_bytes()}]
    check(json.loads(HOMEFILE[0]["buffer"]).get("data", {}).get(KEY, {}).get("notes") == stored, "home: the progress export holds the notes")
    check(not herrs, f"home export: no page errors {herrs[:2]}")
    hp.close(); nb.close(); pg.close(); ctx.close()

    # import into a fresh browser
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    nb, nerrs = new_page(ctx, "notebook.html"); bk = nb.evaluate(BOOK, "#mnbook")
    check(bk["ids"] == [] and bk["empty"].startswith("No notes yet"), "fresh browser: notebook empty")
    nb.set_input_files("#mnbook .mn-imp", files=BACKUP); nb.wait_for_timeout(400); bk = nb.evaluate(BOOK, "#mnbook")
    check(nb.evaluate(NOTES) == stored, "import: the notes round-trip through the backup file unchanged")
    check(bk["ids"] == WANT and bk["msg"] == f"Imported: {len(WANT)} new, 0 updated, 0 already up to date.", f"import: listed, message ({bk['msg']!r})")
    nb.set_input_files("#mnbook .mn-imp", files=BACKUP); nb.wait_for_timeout(400)
    check(nb.evaluate(BOOK, "#mnbook")["msg"] == f"Imported: 0 new, 0 updated, {len(WANT)} already up to date.", "import again: nothing changes")
    # per note the newer edit wins: a note edited here after the backup stays; a note older here than in the file is updated
    nb.evaluate("""([k, a, b]) => { const s = JSON.parse(localStorage.getItem(k)); s.notes[a].text = 'edited after the backup'; s.notes[a].u = Date.now() + 1000;
      s.notes[b].text = 'stale copy'; s.notes[b].u = 1; localStorage.setItem(k, JSON.stringify(s)); }""", [KEY, n1a, x1a])
    nb.set_input_files("#mnbook .mn-imp", files=BACKUP); nb.wait_for_timeout(400); ns = nb.evaluate(NOTES)
    check(nb.evaluate(BOOK, "#mnbook")["msg"] == f"Imported: 0 new, 1 updated, {len(WANT) - 1} already up to date." and ns[n1a]["text"] == "edited after the backup" and ns[x1a]["text"] == stored[x1a]["text"],
          f"import: newer edit wins in both directions ({nb.evaluate(BOOK, '#mnbook')['msg']!r})")
    nb.evaluate(f"localStorage.removeItem('{KEY}')"); nb.reload(); nb.wait_for_timeout(500)
    nb.set_input_files("#mnbook .mn-imp", files=HOMEFILE); nb.wait_for_timeout(400)
    check(nb.evaluate(NOTES) == stored, f"import: the course home's progress file also restores the notes ({nb.evaluate(BOOK, '#mnbook')['msg']!r})")
    # malformed and foreign files change nothing
    before = nb.evaluate(f"localStorage.getItem('{KEY}')")
    for name, body in (("broken.json", b"{ this is not json"), ("other.json", json.dumps({"format": "rz-mynotes", "course": "seaa4333", "data": {"notes": {"p1/notes/n1": {"page": "x", "text": "intruder"}}}}).encode()),
                       ("array.json", b"[1, 2, 3]"), ("bad-ids.json", json.dumps({"format": "rz-mynotes", "course": "seaa4243", "data": {"notes": {"../../evil": {"page": "x", "text": "y", "u": 9e15}}}}).encode())):
        nb.set_input_files("#mnbook .mn-imp", files=[{"name": name, "mimeType": "application/json", "buffer": body}]); nb.wait_for_timeout(350)
        msg = nb.evaluate(BOOK, "#mnbook")["msg"]
        if name != "bad-ids.json":
            check(msg == "This is not a notes backup of this course.", f"import {name}: refused with a message ({msg!r})")
        else:
            check(msg.startswith("Imported: 0 new, 0 updated"), f"import {name}: notes with bad ids are dropped ({msg!r})")
        check(nb.evaluate(f"localStorage.getItem('{KEY}')") == before, f"import {name}: storage unchanged")
    # a script-like text is shown as text
    nb.evaluate("""k => { const s = JSON.parse(localStorage.getItem(k)); s.notes['p1/notes/n1'].text = '<img src=x onerror="window.__x=1">'; s.notes['p1/notes/n1'].u = Date.now(); localStorage.setItem(k, JSON.stringify(s)); }""", KEY)
    nb.reload(); nb.wait_for_timeout(500)
    check(nb.evaluate("!window.__x && !document.querySelector('#mnbook img')") and '<img src=x' in nb.evaluate(BOOK, "#mnbook")["texts"][0], "notebook: note text is shown as text, never as HTML")
    check(not nerrs, f"fresh browser: no page errors {nerrs[:2]}")
    nb.close(); ctx.close()

    # ================= 5. two tabs =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    ta, ea = new_page(ctx, P1 + "#notes"); tb, eb = new_page(ctx, P1 + "#notes")
    A, B_ = pid(1, "notes", N1[0]), pid(1, "notes", N1[1])
    write(tb, B_, "", wait=50)                                              # tab B opens its card before tab A writes
    write(ta, A, "written in tab A")
    write(tb, B_, "written in tab B")
    ns = ta.evaluate(NOTES)
    check(ns.get(A, {}).get("text") == "written in tab A" and ns.get(B_, {}).get("text") == "written in tab B", f"two tabs: both notes kept ({ {k: v['text'] for k, v in ns.items()} })")
    tb.wait_for_timeout(200)
    check(tb.evaluate(CARD, A)["text"] == "written in tab A" and tb.evaluate("document.querySelector('#mnbookbtn .mn-n').textContent") == "2", "two tabs: tab B shows tab A's note and the count 2")
    check(ta.evaluate(CARD, B_)["text"] == "written in tab B", "two tabs: tab A shows tab B's note")
    write(ta, A, "written in tab A, again")
    ns = tb.evaluate(NOTES)
    check(ns.get(A, {}).get("text") == "written in tab A, again" and ns.get(B_, {}).get("text") == "written in tab B", "two tabs: a second save in tab A keeps tab B's note")
    tb.reload(); tb.wait_for_timeout(600)
    check(tb.evaluate(CARD, A)["text"] == "written in tab A, again" and tb.evaluate(CARD, B_)["text"] == "written in tab B", "two tabs: both notes after a reload")
    # delete from the notebook dialog: two taps, and the other tab follows
    ta.click("#mnbookbtn"); ta.wait_for_timeout(250); DB = f'dialog.mn-dlg .mn-item[data-id="{B_}"] .mn-bdel'
    ta.click(DB); ta.wait_for_timeout(120)
    check(B_ in ta.evaluate(NOTES) and ta.locator(DB).inner_text().startswith("Tap again"), "dialog delete: the first tap only arms it")
    ta.click(DB); ta.wait_for_timeout(250)
    check(B_ not in ta.evaluate(NOTES) and ta.evaluate(BOOK, "dialog.mn-dlg")["ids"] == [A] and ta.evaluate("document.querySelector('#mnbookbtn .mn-n').textContent") == "1", "dialog delete: the second tap deletes it, list and count follow")
    tb.wait_for_timeout(200); cb = tb.evaluate(CARD, B_)
    check(cb["text"] == "" and cb["has"] == "0" and cb["btn"] == "+ My note", f"dialog delete: the other tab drops the note ({cb})")
    ta.keyboard.press("Escape"); write(tb, B_, "written in tab B")
    check(not ea and not eb, f"two tabs: no page errors {(ea + eb)[:2]}")

    # ================= 6. Malay =================
    pg = tb; pg.evaluate("window.RZ.show('notes')"); pg.click("#btn-lang"); pg.wait_for_timeout(200)
    e3 = pid(1, "notes", N1[2]); c = pg.evaluate(CARD, e3); cA = pg.evaluate(CARD, A)
    check(pg.evaluate("document.documentElement.getAttribute('data-lang')") == "ms", "Malay: html[data-lang=ms]")
    check(c["btn"] == "+ Nota saya" and c["title"] == "Tulis nota saya sendiri untuk seksyen ini", f"Malay: empty note button and its tip ({c['btn']!r}, {c['title']!r})")
    check(cA["btn"] == "Nota saya" and cA["title"].startswith("Papar atau sembunyi nota saya"), f"Malay: button of a written note ({cA['btn']!r}, {cA['title']!r})")
    check(pg.evaluate("document.querySelector('#mnbookbtn .mn-l').innerText.trim()") == "Buku Nota Saya" and pg.evaluate("document.getElementById('mnbookbtn').title").startswith("Buku Nota Saya:"), "Malay: header button relabelled")
    card_txt = pg.evaluate("s => document.querySelector(s).innerText", card_sel(A))
    check("Nota saya" in card_txt and "★ Penting" in card_txt and "? Belum faham" in card_txt and "Tutup" in card_txt and "Padam nota" in card_txt and "My note" not in card_txt and "Delete" not in card_txt,
          f"Malay: card in Malay ({card_txt[:120]!r})")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250); bk = pg.evaluate(BOOK, "dialog.mn-dlg")
    dl_txt = pg.evaluate("document.querySelector('dialog.mn-dlg').innerText")
    check(bk["ph"] == "Cari dalam nota saya" and bk["filt"] == ["Semua", "★ Penting", "? Belum faham"] and "Buku Nota Saya" in dl_txt and "Buka di sana →" in dl_txt and "Open there" not in dl_txt,
          f"Malay: dialog in Malay ({bk['ph']!r}, {bk['filt']})")
    check(pg.evaluate("document.querySelector('dialog.mn-dlg .iconbtn').title") == "Tutup", "Malay: dialog close button tip")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(100); pg.click("#btn-lang"); pg.wait_for_timeout(200)
    check(pg.evaluate(CARD, e3)["btn"] == "+ My note" and pg.evaluate(CARD, e3)["title"] == "Add my note for this section", "English again: relabelled back")
    check(not eb, f"Malay: no page errors {eb[:2]}")
    ta.close(); tb.close(); ctx.close()

    # ================= 7. storage that throws =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    BLOCK = "Storage.prototype.setItem = function () { throw new DOMException('blocked', 'QuotaExceededError'); };"
    pg, errs = new_page(ctx, P1 + "#notes", init=BLOCK); x = pid(1, "notes", N1[0])
    write(pg, x, "this cannot be saved"); c = pg.evaluate(CARD, x)
    check(c["bad"] and c["st"].startswith("Not saved: this browser's storage is full or blocked."), f"blocked storage: 'Not saved' message ({c['st']!r})")
    check(c["text"] == "this cannot be saved" and c["shown"], "blocked storage: the typed text stays on the card")
    pg.click(card_sel(x) + " [data-tag=star]"); pg.wait_for_timeout(150)
    check(pg.evaluate(CARD, x)["bad"], "blocked storage: a mark also reports 'Not saved'")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    check(pg.evaluate("document.querySelector('dialog.mn-dlg').open"), "blocked storage: the notebook still opens")
    pg.keyboard.press("Escape"); pg.click("#btn-lang"); pg.wait_for_timeout(200)
    check("Tidak disimpan" in pg.evaluate(CARD, x)["st"], "blocked storage: message in Malay")
    check(not errs, f"blocked storage: no page errors {errs[:2]}")
    pg.close()
    pg, errs = new_page(ctx, "notebook.html", init=BLOCK)
    check(pg.evaluate(BOOK, "#mnbook")["empty"].startswith("No notes yet") and not errs, f"blocked storage: notebook.html renders, no page errors {errs[:2]}")
    pg.close()
    # storage refused outright (reading window.localStorage throws, as with site data blocked)
    DENY = "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('denied', 'SecurityError'); } });"
    for path in (P1 + "#notes", "notebook.html", "index.html"):
        pg, errs = new_page(ctx, path, init=DENY)
        if path.startswith(P1):
            write(pg, x, "no storage at all"); c = pg.evaluate(CARD, x)
            check(c["bad"] and c["text"] == "no storage at all", f"storage denied: 'Not saved' on the card ({c['st']!r})")
            pg.click("#mnbookbtn"); pg.wait_for_timeout(200)
            check(pg.evaluate("document.querySelector('dialog.mn-dlg').open"), "storage denied: the notebook still opens")
        elif path == "index.html":
            check(pg.evaluate("document.getElementById('mnhome').innerText.trim()") == "No notes yet.", "storage denied: home count line")
        else:
            check(pg.evaluate(BOOK, "#mnbook")["sum"].startswith("0 notes"), "storage denied: notebook.html renders")
        check(not errs, f"storage denied {path}: no page errors {errs[:2]}")
        pg.close()
    ctx.close()

    # ================= 8. course home =================
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, "index.html")
    check(pg.evaluate("document.getElementById('mnhome').innerText.trim()") == "No notes yet.", "home: 'No notes yet.' with no notes")
    t0 = 1_700_000_000_000
    seed = {"v": 1, "notes": {
        "p1/notes/n1": {"page": "01-heat-transfer-1", "ord": 0, "t": ["A", "A"], "pt": ["Part 1", "Bahagian 1"], "text": "kept local, newer", "star": True, "q": False, "c": t0, "u": t0 + 5000},
        "p1/notes/n2": {"page": "01-heat-transfer-1", "ord": 1, "t": ["B", "B"], "pt": ["Part 1", "Bahagian 1"], "text": "local only", "star": False, "q": True, "c": t0, "u": t0}}}
    pg.evaluate("([k, v]) => { localStorage.setItem(k, JSON.stringify(v)); localStorage.setItem('seaa4243-p1-v1', JSON.stringify({ pct: 40, last: Date.now() })); }", [KEY, seed])
    pg.reload(); pg.wait_for_timeout(600)
    check(pg.evaluate("document.getElementById('mnhome').innerText.trim()") == "You have 2 notes (★ 1, ? 1).", f"home: count line ({pg.evaluate('document.getElementById(\"mnhome\").innerText')!r})")
    check(pg.locator('#mynotes a[href="notebook.html"]').count() == 1, "home: link to notebook.html")
    prog = {"exported": "2026-11-30T00:00:00Z", "course": "SEAA4243", "data": {
        "seaa4243-p2-v1": {"pct": 25, "last": t0},
        KEY: {"v": 1, "notes": {
            "p1/notes/n1": {"page": "01-heat-transfer-1", "ord": 0, "t": ["A", "A"], "pt": ["Part 1", "Bahagian 1"], "text": "older copy from the file", "star": False, "q": False, "c": t0, "u": t0 + 1000},
            "p2/notes/n1": {"page": "02-heat-transfer-2", "ord": 0, "t": ["C", "C"], "pt": ["Part 2", "Bahagian 2"], "text": "from the other device", "star": False, "q": False, "c": t0, "u": t0}}}}}
    pg.set_input_files("#impfile", files=[{"name": "progress.json", "mimeType": "application/json", "buffer": json.dumps(prog).encode()}]); pg.wait_for_timeout(500)
    ns = pg.evaluate(NOTES)
    check(sorted(ns) == ["p1/notes/n1", "p1/notes/n2", "p2/notes/n1"], f"home import: notes merged, none lost ({sorted(ns)})")
    check(ns.get("p1/notes/n1", {}).get("text") == "kept local, newer", "home import: the newer local edit wins over the file's older copy")
    check(pg.evaluate("localStorage.getItem('seaa4243-p2-v1')") is not None, "home import: progress records imported too")
    check(pg.evaluate("document.getElementById('mnhome').innerText.trim()") == "You have 3 notes (★ 1, ? 1).", "home import: count line updated")
    pg.evaluate("localStorage.setItem('seaa4243-prefs', JSON.stringify({ lang: 'en' }))")
    pg.click("#resetall"); pg.wait_for_timeout(100)
    check(pg.evaluate("localStorage.getItem('seaa4243-p1-v1')") is not None, "home erase: the first tap only arms it")
    pg.click("#resetall"); pg.wait_for_timeout(200)
    check(pg.evaluate("localStorage.getItem('seaa4243-p1-v1') === null && localStorage.getItem('seaa4243-p2-v1') === null"), "home erase: progress erased")
    check(sorted(pg.evaluate(NOTES)) == ["p1/notes/n1", "p1/notes/n2", "p2/notes/n1"] and pg.evaluate("localStorage.getItem('seaa4243-prefs')") is not None, "home erase: notes and settings kept")
    pg.click("#btn-lang"); pg.wait_for_timeout(200)
    check(pg.evaluate("document.getElementById('mnhome').innerText.trim()") == "Anda ada 3 nota (★ 1, ? 1).", "home: count line in Malay")
    check(not errs, f"home: no page errors {errs[:2]}")
    pg.close(); ctx.close()

    # ================= 9. phone, 390 px =================
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    for path in (P1, P2, "notebook.html"):
        pg, errs = new_page(ctx, path + ("#notes" if path != "notebook.html" else ""))
        r = pg.evaluate("""() => { const h = document.querySelector('header.top'), b = document.getElementById('mnbookbtn'), rc = b ? b.getBoundingClientRect() : null;
          return { hs: h.scrollWidth - h.clientWidth, ds: document.documentElement.scrollWidth - innerWidth, btn: !!b,
            lab: b ? getComputedStyle(b.querySelector('.mn-l')).display : null, icon: b ? b.querySelector('svg').getBoundingClientRect().width : 0, r: rc ? rc.right : 0, l: rc ? rc.left : 0, w: innerWidth }; }""")
        tag = f"phone {path}"
        check(r["hs"] <= 0 and r["ds"] <= 0, f"{tag}: header and page without sideways overflow ({r['hs']}, {r['ds']})")
        if path != "notebook.html":
            check(r["btn"] and r["lab"] == "none" and r["icon"] > 10 and 0 <= r["l"] and r["r"] <= r["w"], f"{tag}: notebook button shows the icon only, on screen ({r})")
            x = pid(1 if path == P1 else 2, "notes", (N1 if path == P1 else N2)[0])
            write(pg, x, "phone note")
            check(pg.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, f"{tag}: an open note card adds no sideways scroll")
            pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
            dr = pg.evaluate("() => { const d = document.querySelector('dialog.mn-dlg').getBoundingClientRect(); return { l: d.left, r: d.right, w: innerWidth }; }")
            check(dr["l"] >= 0 and dr["r"] <= dr["w"], f"{tag}: the dialog fits the screen ({dr})")
        check(not errs, f"{tag}: no page errors {errs[:2]}")
        pg.close()
    ctx.close()

    # ================= 10. regressions from the review: each check fails if a fixed defect comes back =================
    R = "review"
    FOCUSED = "s => document.activeElement === document.querySelector(s)"
    def nfile(notes, **top):
        return [{"name": "f.json", "mimeType": "application/json", "buffer": json.dumps(dict({"format": "rz-mynotes", "v": 1, "course": "seaa4243", "data": {"v": 1, "notes": notes}}, **top)).encode()}]
    def opens_chooser(pg, key="Enter"):
        try:
            with pg.expect_file_chooser(timeout=5000):
                pg.keyboard.press(key)
            return True
        except Exception: return False
    def note(page, ord_, text, **k): return dict({"page": page, "ord": ord_, "t": ["T", "T"], "pt": ["Part", "Bahagian"], "text": text, "star": False, "q": False, "c": 1_700_000_000_000, "u": 1_700_000_000_000}, **k)
    # --- a card that keeps the focus in a background tab follows another tab's edit and a delete made in notebook.html
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    ta, ea = new_page(ctx, P1 + "#notes"); A = pid(1, "notes", N1[0]); ATA = card_sel(A) + " textarea"
    write(ta, A, "AAA from tab A", wait=900)
    check(ta.evaluate(FOCUSED, ATA), f"{R}: tab A's card keeps the focus after its save")
    tb, eb = new_page(ctx, P1 + "#notes")
    tb.locator(ATA).fill("BBB rewritten in tab B"); tb.wait_for_timeout(900); ta.wait_for_timeout(300)
    check(ta.locator(ATA).input_value() == "BBB rewritten in tab B" and ta.evaluate(FOCUSED, ATA), f"{R}: the focused card in tab A shows tab B's edit ({ta.locator(ATA).input_value()!r})")
    ta.bring_to_front(); ta.keyboard.press("End"); ta.keyboard.type(" +1"); ta.wait_for_timeout(900)
    check(ta.evaluate(NOTES).get(A, {}).get("text") == "BBB rewritten in tab B +1", f"{R}: typing on in tab A keeps tab B's edit ({ta.evaluate(NOTES).get(A, {}).get('text')!r})")
    nbk, enb = new_page(ctx, "notebook.html"); DBN = f'#mnbook .mn-item[data-id="{A}"] .mn-bdel'
    nbk.click(DBN); nbk.wait_for_timeout(100); nbk.click(DBN); nbk.wait_for_timeout(300)
    check(A not in nbk.evaluate(NOTES), f"{R}: the note deleted in notebook.html")
    ta.wait_for_timeout(300); c = ta.evaluate(CARD, A)
    check(c["text"] == "" and c["has"] == "0" and c["btn"] == "+ My note", f"{R}: tab A's focused card is emptied by the delete ({c})")
    ta.bring_to_front(); ta.click(card_sel(A) + " [data-tag=star]"); ta.wait_for_timeout(300); n = ta.evaluate(NOTES).get(A)
    check(n is not None and n["text"] == "" and n["star"], f"{R}: a ★ set in tab A after the delete does not bring the deleted text back ({n})")
    ta.click(card_sel(A) + " [data-tag=star]"); ta.wait_for_timeout(300)
    check(A not in ta.evaluate(NOTES), f"{R}: and clearing it leaves no note")
    # a mark on a card that missed the storage event (written in this very tab, behind its back) refreshes the card first
    ta.locator(ATA).fill("tab A again"); ta.wait_for_timeout(900)
    ta.evaluate("""([k, a]) => { const s = JSON.parse(localStorage.getItem(k)); s.notes[a].text = 'newer, unseen by this card'; s.notes[a].u = Date.now() + 5; localStorage.setItem(k, JSON.stringify(s)); }""", [KEY, A])
    ta.click(card_sel(A) + " [data-tag=q]"); ta.wait_for_timeout(300); n = ta.evaluate(NOTES).get(A, {})
    check(n.get("text") == "newer, unseen by this card" and n.get("q") and ta.locator(ATA).input_value() == "newer, unseen by this card", f"{R}: a mark on a stale card never writes the older text over a newer note ({n.get('text')!r})")
    check(not ea and not eb and not enb, f"{R} two tabs: no page errors {(ea + eb + enb)[:2]}")
    tb.close(); nbk.close()
    # --- the card's own "My notebook" link: Escape gives the focus back to that link
    BK = card_sel(A) + " .mn-foot .mn-link:nth-of-type(3)"
    ta.focus(BK); ta.keyboard.press("Enter"); ta.wait_for_timeout(250)
    check(ta.evaluate("document.querySelector('dialog.mn-dlg').open"), f"{R}: the card's My notebook link opens the dialog")
    ta.keyboard.press("Escape"); ta.wait_for_timeout(150)
    check(ta.evaluate(FOCUSED, BK), f"{R}: Escape puts the focus back on the card's link ({ta.evaluate('document.activeElement.className')!r})")
    # --- names: the text box and the card are named; each note button's name holds its visible words (label in name)
    a11y = ta.evaluate("""s => { const c = document.querySelector(s), t = c.querySelector('textarea'), h = document.getElementById(c.getAttribute('aria-labelledby') || '-');
      const bt = [...document.querySelectorAll('.mn-btn')].map(b => { const k = b.cloneNode(true); k.querySelectorAll('.ms, svg, .mn-mk').forEach(z => z.remove());
        return [k.textContent.replace(/[+]/g, ' ').replace(/\\s+/g, ' ').trim().toLowerCase(), (b.getAttribute('aria-label') || '').toLowerCase()]; });
      return { ta: t.getAttribute('aria-label'), head: h ? h.innerText.trim() : null, bad: bt.filter(x => !x[1].includes(x[0])) }; }""", card_sel(A))
    check((a11y["ta"] or "").startswith("My note for ") and a11y["head"] == "My note" and not a11y["bad"], f"{R}: text box and card named, every note button's name holds its visible text ({a11y['ta']!r}, {a11y['head']!r}, {a11y['bad'][:2]})")
    # --- ★ contrast on the note button (light theme)
    def lum(rgb):
        v = [int(x) / 255 for x in rgb.replace("rgba(", "").replace("rgb(", "").replace(")", "").split(",")[:3]]
        v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]; return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    ta.click(card_sel(A) + " [data-tag=star]"); ta.wait_for_timeout(200)
    cols = ta.evaluate("""a => { const b = document.querySelector('[aria-controls="' + a + '"]'), m = [...b.querySelectorAll('.mn-mk')].find(x => x.textContent === '★');
      return m ? [getComputedStyle(m).color, getComputedStyle(b).backgroundColor] : ['rgb(255, 255, 255)', 'rgb(255, 255, 255)']; }""", card_sel(A)[1:])
    l1, l2 = lum(cols[0]), lum(cols[1]); cr = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
    check(cr >= 4.5, f"{R}: the ★ mark has contrast {cr:.2f}:1 on the note background ({cols})")
    ta.close(); ctx.close()

    # --- slides: an armed Delete belongs to its slide; keys on note controls never page the slides
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    SC, SB = "#v-slides .mn-card", "#v-slides .slidebar .mn-btn"; SDEL = SC + " .mn-foot .mn-link:nth-of-type(2)"
    SSTATE = """() => { const c = document.querySelector('#v-slides .mn-card'), st = c.querySelector('.mn-st');
      return { n: document.getElementById('svcount').textContent, shown: !c.hidden, text: c.querySelector('textarea').value, del: c.querySelector('.mn-foot .mn-link:nth-of-type(2)').innerText.trim(),
        st: st.innerText.replace(/\\s+/g, ' ').trim(), bad: st.hasAttribute('data-bad'), star: c.querySelector('[data-tag=star]').getAttribute('aria-pressed'), act: document.activeElement.className }; }"""
    def slides(pg):
        pg.wait_for_function("document.querySelectorAll('#svcv .sl').length > 5", timeout=8000); pg.wait_for_timeout(300)
        pg.evaluate("window.RZ.goTo('slides', '1')"); pg.wait_for_timeout(250)
    pg, errs = new_page(ctx, P1 + "#slides"); slides(pg)
    for k in (1, 2):
        if k == 2: pg.click("#svnext"); pg.wait_for_timeout(250)
        if pg.evaluate("s => document.querySelector(s).hidden", SC): pg.click(SB); pg.wait_for_timeout(120)
        pg.locator(SC + " textarea").fill(f"note on slide {k}"); pg.wait_for_timeout(800)
    pg.click("#svprev"); pg.wait_for_timeout(250); pg.click(SDEL); pg.wait_for_timeout(120); s = pg.evaluate(SSTATE)
    check(s["n"].startswith("1 /") and s["del"].startswith("Tap again"), f"{R}: Delete armed on slide 1 ({s['n']}, {s['del']!r})")
    pg.click("#svnext"); pg.wait_for_timeout(250); s = pg.evaluate(SSTATE)
    check(s["n"].startswith("2 /") and s["text"] == "note on slide 2" and s["del"] == "Delete note", f"{R}: on slide 2 the Delete is no longer armed ({s['n']}, {s['del']!r})")
    pg.click(SDEL); pg.wait_for_timeout(150); ns = pg.evaluate(NOTES)
    check(pid(1, "slides", 1) in ns and pid(1, "slides", 2) in ns, f"{R}: one tap on slide 2 deletes no note ({sorted(ns)})")
    # Space and arrows on the slide bar's "+ My note", on a mark and in the dialog act on the control, not on the deck
    pg.evaluate("window.RZ.goTo('slides', '5')"); pg.wait_for_timeout(300)
    pg.focus(SB); pg.keyboard.press("Space"); pg.wait_for_timeout(200); s = pg.evaluate(SSTATE)
    check(s["n"].startswith("5 /") and s["shown"], f"{R}: Space on the slide bar's '+ My note' opens the card and stays on slide 5 ({s['n']}, shown {s['shown']})")
    pg.focus(SC + " [data-tag=star]"); pg.keyboard.press("Space"); pg.wait_for_timeout(250); s = pg.evaluate(SSTATE)
    check(s["n"].startswith("5 /") and s["star"] == "true" and "mn-tag" in s["act"], f"{R}: Space on ★ sets it and stays on slide 5, focus kept ({s['n']}, {s['star']}, {s['act']!r})")
    for key in ("ArrowRight", "End", "PageDown"):
        pg.keyboard.press(key); pg.wait_for_timeout(120)
    check(pg.evaluate(SSTATE)["n"].startswith("5 /"), f"{R}: arrows, End and PageDown on a mark do not page the slides ({pg.evaluate(SSTATE)['n']})")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250); pg.focus("dialog.mn-dlg .mn-filter button[data-f=q]"); pg.keyboard.press("Space"); pg.wait_for_timeout(250)
    q_on = pg.evaluate("document.querySelector('dialog.mn-dlg .mn-filter button[data-f=q]').getAttribute('aria-pressed')")
    pg.keyboard.press("End"); pg.wait_for_timeout(150); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(150)
    check(pg.evaluate(SSTATE)["n"].startswith("5 /") and q_on == "true" and pg.evaluate("document.querySelector('dialog.mn-dlg').open"), f"{R}: Space, End and arrows in the dialog act there, slide 5 kept ({pg.evaluate(SSTATE)['n']}, {q_on})")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    check(not pg.evaluate("document.querySelector('dialog.mn-dlg').open"), f"{R}: Escape still closes the dialog")
    check(not errs, f"{R} slides: no page errors {errs[:2]}")
    pg.close(); ctx.close()
    # a slide note that cannot be saved keeps its text and its warning when the slide changes
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#slides", init=BLOCK); slides(pg)
    pg.click(SB); pg.wait_for_timeout(120); pg.locator(SC + " textarea").fill("unsaved slide text"); pg.wait_for_timeout(800); s = pg.evaluate(SSTATE)
    check(s["bad"] and s["st"].startswith("Not saved"), f"{R}: blocked storage, slide note says 'Not saved' ({s['st']!r})")
    pg.click("#svnext"); pg.wait_for_timeout(300); s = pg.evaluate(SSTATE)
    check(s["shown"] and s["text"] == "unsaved slide text" and s["bad"] and s["st"].startswith("Not saved"), f"{R}: after Next the unsaved text and its warning stay ({s})")
    check(not errs, f"{R} slides, blocked storage: no page errors {errs[:2]}")
    pg.close(); ctx.close()

    # --- the 20 000-character limit is set on every note box; a full note says so
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#notes"); x = pid(1, "notes", N1[0]); XTA = card_sel(x) + " textarea"
    lims = pg.evaluate("[...new Set([...document.querySelectorAll('textarea.mn-text')].map(t => t.maxLength))]")
    check(lims == [20000], f"{R}: every note box has maxLength 20000 ({lims})")
    open_card(pg, x); pg.locator(XTA).fill("y" * 25000); pg.wait_for_timeout(800); c = pg.evaluate(CARD, x)
    check(len(c["text"]) == 20000 and len(pg.evaluate(NOTES).get(x, {}).get("text", "")) == 20000 and c["bad"] and c["st"].startswith("Saved, and full"), f"{R}: a pasted 25 000 characters stop at 20 000, shown as stored, 'full' said ({len(c['text'])}, {c['st']!r})")
    pg.locator(XTA).fill(""); pg.wait_for_timeout(800)
    # --- an unreadable store: a '-broken' copy before any write; three different copies kept already -> nothing written
    def raw(k): return pg.evaluate("k => localStorage.getItem(k)", k)
    pg.evaluate("k => localStorage.setItem(k, '{corrupt one')", KEY); pg.reload(); pg.wait_for_timeout(700)
    write(pg, x, "after the first corruption")
    check(raw(KEY + "-broken") == "{corrupt one" and pg.evaluate(NOTES).get(x, {}).get("text") == "after the first corruption", f"{R}: corrupt store copied to '-broken', then the note saved ({raw(KEY + '-broken')!r})")
    pg.evaluate("k => localStorage.setItem(k, '{corrupt two')", KEY); pg.locator(XTA).fill("after the second corruption"); pg.wait_for_timeout(800)
    check(raw(KEY + "-broken") == "{corrupt one" and raw(KEY + "-broken-2") == "{corrupt two" and pg.evaluate(NOTES).get(x, {}).get("text") == "after the second corruption",
          f"{R}: a second, different corruption gets its own copy, the first copy kept ({raw(KEY + '-broken-2')!r})")
    pg.evaluate("k => { localStorage.setItem(k + '-broken-3', '{corrupt three'); localStorage.setItem(k, '{corrupt four'); }", KEY)
    pg.locator(XTA).fill("this must not overwrite the store"); pg.wait_for_timeout(800); c = pg.evaluate(CARD, x)
    check(c["bad"] and c["st"].startswith("Not saved") and c["text"] == "this must not overwrite the store", f"{R}: with three copies kept the card says 'Not saved' and keeps the text ({c['st']!r})")
    check(raw(KEY) == "{corrupt four" and [raw(KEY + s) for s in ("-broken", "-broken-2", "-broken-3", "-broken-4")] == ["{corrupt one", "{corrupt two", "{corrupt three", None],
          f"{R}: the unreadable store and the three copies are left as they were ({raw(KEY)!r})")
    check(not errs, f"{R} limit and corrupt store: no page errors {errs[:2]}")
    pg.close(); ctx.close()

    # --- imports: future dates clamped, an object 'course' refused; the course home takes a notebook backup
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    nb, nerrs = new_page(ctx, "notebook.html"); fa, fb = pid(1, "notes", N1[0]), pid(1, "notes", N1[1])
    nb.on("filechooser", lambda f: None)          # file-chooser interception set up well before a key opens one (expect_file_chooser alone can race)
    nb.set_input_files("#mnbook .mn-imp", files=nfile({fa: note("01-heat-transfer-1", 0, "from the future", star=True, c=8.64e15, u=8.64e15),
                                                      fb: note("01-heat-transfer-1", 1, "from far beyond", q=True, c=1e300, u=1e300)}))
    nb.wait_for_timeout(400); st = nb.evaluate("k => [JSON.parse(localStorage.getItem(k)), Date.now()]", KEY); ns, tnow = st[0]["notes"], st[1]
    check(nb.evaluate(BOOK, "#mnbook")["msg"].startswith("Imported: 2 new") and all(ns[i]["u"] <= tnow + 864e5 and ns[i]["c"] <= tnow + 864e5 for i in (fa, fb)),
          f"{R}: timestamps from the future are clamped on import ({[(ns[i]['c'], ns[i]['u']) for i in ns]}, now {tnow})")
    txt = nb.inner_text("#mnbook")
    check("275760" not in txt and "Invalid Date" not in txt, f"{R}: the notebook shows no impossible date")
    before = nb.evaluate(f"localStorage.getItem('{KEY}')")
    for crs in ({"toString": 1}, [], 42):
        nb.evaluate("document.querySelector('#mnbook .mn-msg').textContent = 'old message'")
        nb.set_input_files("#mnbook .mn-imp", files=nfile({fa: note("01-heat-transfer-1", 0, "intruder", u=9e12)}, course=crs)); nb.wait_for_timeout(350)
        msg = nb.evaluate(BOOK, "#mnbook")["msg"]
        check(msg == "This is not a notes backup of this course." and nb.evaluate(f"localStorage.getItem('{KEY}')") == before, f"{R}: a file whose 'course' is {json.dumps(crs)} is refused with a message ({msg!r})")
    check(not nerrs, f"{R} imports: no page errors {nerrs[:2]}")
    # the course home's Import takes a My notebook backup file and says how many notes it merged
    hp, herrs = new_page(ctx, "index.html"); hb = pid(2, "notes", N2[0]); hp.on("filechooser", lambda f: None)
    check(hp.evaluate("(document.getElementById('impbtn') || {}).tagName") == "BUTTON", f"{R}: home: Import progress is a real button")
    hp.focus("#expbtn"); hp.keyboard.press("Tab")
    check(hp.evaluate("document.activeElement.id") == "impbtn", f"{R}: home: Tab from Export reaches Import ({hp.evaluate('document.activeElement.id')!r})")
    check(opens_chooser(hp), f"{R}: home: Enter on Import opens the file chooser")
    hp.set_input_files("#impfile", files=nfile({hb: note("02-heat-transfer-2", 0, "from a notebook backup", u=1_700_000_100_000)})); hp.wait_for_timeout(500)
    msg = hp.evaluate("document.getElementById('impmsg').innerText.trim()")
    check(msg == "Notes imported: 1 new, 0 updated, 0 already up to date." and hp.evaluate(NOTES).get(hb, {}).get("text") == "from a notebook backup", f"{R}: home Import merges a notebook backup and says so ({msg!r})")
    check(hp.evaluate("document.getElementById('mnhome').innerText.trim()") == "You have 3 notes (★ 1, ? 1).", f"{R}: home count line follows ({hp.evaluate('document.getElementById(\"mnhome\").innerText')!r})")
    # the course home's progress export holds the notes, so My notebook counts it as a backup
    check(hp.evaluate(STORE).get("backup", 0) == 0, f"{R}: no backup recorded yet")
    with hp.expect_download() as dl:
        hp.click("#expbtn")
    hp.wait_for_timeout(500); dl.value.path()
    check(hp.evaluate(STORE).get("backup", 0) > 0, f"{R}: the home progress export records a backup ({hp.evaluate('document.getElementById(\"impmsg\").innerText')!r})")
    nb.bring_to_front(); nb.reload(); nb.wait_for_timeout(500); bk = nb.evaluate(BOOK, "#mnbook")
    check("No backup file yet" not in bk["bk"] and bk["bk"].startswith("Last backup file:"), f"{R}: notebook.html no longer says 'No backup file yet' ({bk['bk'][:40]!r})")
    check(not herrs, f"{R} home: no page errors {herrs[:2]}")
    hp.close()
    # the notebook's Import is a real button, reached by Tab, opened by Enter (notebook.html and the dialog)
    imp = nb.evaluate("() => { const b = document.querySelector('#mnbook .mn-implab'); return b ? [b.tagName, b.tabIndex] : null; }")
    nb.focus("#mnbook .mn-exp"); nb.keyboard.press("Tab")
    check(imp == ["BUTTON", 0] and nb.evaluate("document.activeElement.classList.contains('mn-implab')"), f"{R}: notebook.html: Import is a button reached by Tab from Save ({imp})")
    check(opens_chooser(nb), f"{R}: notebook.html: Enter on Import opens the file chooser")
    # .mn-mk takes no border or padding from course.css (.q)
    mk = nb.evaluate("[...document.querySelectorAll('#mnbook .mn-mk')].map(m => [m.className, getComputedStyle(m).borderTopWidth, getComputedStyle(m).paddingTop])")
    check(len(mk) >= 2 and all(m[1] == "0px" and m[2] == "0px" for m in mk), f"{R}: notebook marks have border-top-width 0 and no padding ({mk})")
    nb.close()
    # on a part page: the marks on the buttons, the dialog's Import, print, the header search
    pg, errs = new_page(ctx, P1 + "#notes"); pg.on("filechooser", lambda f: None)
    mk = pg.evaluate("[...document.querySelectorAll('.mn-btn .mn-mk')].map(m => [m.className, getComputedStyle(m).borderTopWidth, getComputedStyle(m).paddingTop])")
    check(len(mk) >= 2 and all(m[1] == "0px" and m[2] == "0px" for m in mk), f"{R}: button marks have border-top-width 0 and no padding ({mk})")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250); pg.focus("dialog.mn-dlg .mn-exp"); pg.keyboard.press("Tab")
    check(pg.evaluate("document.activeElement.tagName === 'BUTTON' && document.activeElement.classList.contains('mn-implab')"), f"{R}: dialog: Tab from Save reaches Import ({pg.evaluate('document.activeElement.className')!r})")
    check(opens_chooser(pg), f"{R}: dialog: Enter on Import opens the file chooser")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    if not pg.url.split("#")[0].endswith(P1): pg.goto(BASE + P1 + "#notes"); pg.wait_for_timeout(700)    # Enter landed on a link: back to the part
    # print: a card closed by the student still prints its note; a place with no note prints nothing
    pg.click(card_sel(fb) + " .mn-foot .mn-link:nth-of-type(1)"); pg.wait_for_timeout(150)
    pg.emulate_media(media="print")
    pr = pg.evaluate("""([a, e]) => { const c = document.getElementById(a), z = document.getElementById(e), p = c.querySelector('.mn-print');
      return { hidden: c.hidden, disp: getComputedStyle(c).display, pdisp: getComputedStyle(p).display, ptext: p.textContent, ta: getComputedStyle(c.querySelector('textarea')).display, empty: getComputedStyle(z).display }; }""",
      [card_sel(fb)[1:], card_sel(pid(1, "notes", N1[2]))[1:]])
    pg.emulate_media(media="screen")
    check(pr["hidden"] and pr["disp"] != "none" and pr["pdisp"] == "block" and pr["ptext"] == "from far beyond" and pr["ta"] == "none" and pr["empty"] == "none", f"{R}: print shows a closed card that has a note ({pr})")
    # the header search finds no section through the note controls' words
    def hits(q):
        pg.fill("#hq", ""); pg.fill("#hq", q); pg.wait_for_timeout(300); return pg.locator("#hres [role=option]").count()
    hs = {q: hits(q) for q in ("Fourier", "important", "notebook", "not clear yet", "delete note")}
    check(hs["Fourier"] > 0 and all(v == 0 for k, v in hs.items() if k != "Fourier"), f"{R}: header search: the course text is found, the note controls' words are not ({hs})")
    pg.fill("#hq", ""); pg.keyboard.press("Escape"); pg.click("#btn-lang"); pg.wait_for_timeout(200)
    hs = {q: hits(q) for q in ("belum faham", "buku nota")}
    check(all(v == 0 for v in hs.values()), f"{R}: header search in Malay ignores the note controls too ({hs})")
    pg.fill("#hq", ""); pg.click("#btn-lang"); pg.wait_for_timeout(200)
    check(not errs, f"{R} part page: no page errors {errs[:2]}")
    pg.close(); ctx.close()

    # --- built pages: the Dr RJ panel is on Parts 1-2; at 390 px the header keeps two rows
    ctx = b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    HDR = "() => ({ rj: !!document.getElementById('rzguide') && !!document.querySelector('meta[name=rz-tutor]'), h: document.querySelector('header.top .tools').getBoundingClientRect().height })"
    pg, errs = new_page(ctx, P3); h3 = pg.evaluate(HDR)["h"]; pg.close()      # the same header without the notebook button
    for path in (P1, P2):
        pg, errs = new_page(ctx, path)
        r = pg.evaluate(HDR)
        check(r["rj"], f"{R} {path}: the Dr RJ panel is on the page")
        check(r["h"] <= h3 + 1, f"{R} {path} at 390 px: the notebook button adds no header row (height {r['h']}, Part 3 {h3})")
        check(not errs, f"{R} {path} 390 px: no page errors {errs[:2]}")
        pg.close()
    ctx.close()

    # ================= 11. second review round: defects the first fixes could have brought =================
    R2 = "review 2"
    # storage that can be blocked and unblocked while the page runs (only the notes keys)
    TOGGLE = """(() => { window.__mnBlock = false; const o = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) { if (window.__mnBlock && String(k).indexOf('mynotes') >= 0) throw new DOMException('full', 'QuotaExceededError'); return o.call(this, k, v); }; })();"""
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#notes", init=TOGGLE); x = pid(1, "notes", N1[0])
    # "/" from a note control still reaches the header search
    open_card(pg, x); pg.focus(card_sel(x) + " [data-tag=star]"); pg.keyboard.press("/"); pg.wait_for_timeout(150)
    check(pg.evaluate("document.activeElement.id") == "hq", f"{R2}: '/' on a note control moves to the header search ({pg.evaluate('document.activeElement.id')!r})")
    pg.keyboard.press("Escape")
    # the language switch leaves the note box without a title (its name is the aria-label only)
    pg.click("#btn-lang"); pg.wait_for_timeout(200)
    t = pg.evaluate("s => { const a = document.querySelector(s); return [a.getAttribute('title'), a.getAttribute('aria-label')]; }", card_sel(x) + " textarea")
    check(t[0] is None and (t[1] or "").startswith("Nota saya untuk"), f"{R2}: after BM the note box has no title and a Malay name ({t})")
    pg.click("#btn-lang"); pg.wait_for_timeout(200)
    # print: only the marks that are set are printed
    write(pg, x, "printed with its mark"); pg.click(card_sel(x) + " [data-tag=q]"); pg.wait_for_timeout(200)
    pg.emulate_media(media="print")
    tg = pg.evaluate("s => [...document.querySelectorAll(s + ' .mn-tag')].map(t => [t.getAttribute('data-tag'), getComputedStyle(t).display])", card_sel(x))
    pg.emulate_media(media="screen")
    check(dict(tg) == {"star": "none", "q": dict(tg)["q"]} and dict(tg)["q"] != "none", f"{R2}: print shows the ? mark that is set and hides the ★ that is not ({tg})")
    # the open notebook is not rebuilt when nothing changed: focus and an armed Delete survive a resync
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250); pg.focus("dialog.mn-dlg .mn-exp")
    pg.evaluate("k => window.dispatchEvent(new StorageEvent('storage', { key: k }))", KEY); pg.wait_for_timeout(150)
    check(pg.evaluate("document.activeElement.classList.contains('mn-exp')"), f"{R2}: a resync with no change keeps the focus in the notebook ({pg.evaluate('document.activeElement.className')!r})")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    # an unreadable store with its three copies kept: a clear message, then a copy to download and a fresh start
    pg.locator(card_sel(x) + " textarea").fill(""); pg.click(card_sel(x) + " [data-tag=q]"); pg.wait_for_timeout(300)
    pg.evaluate("k => { localStorage.setItem(k + '-broken', '{one'); localStorage.setItem(k + '-broken-2', '{two'); localStorage.setItem(k + '-broken-3', '{three'); localStorage.setItem(k, '{four'); }", KEY)
    write(pg, x, "kept on screen"); c = pg.evaluate(CARD, x)
    check(c["bad"] and c["st"].startswith("Not saved: the notes already stored in this browser could not be read"), f"{R2}: a broken store has its own message ({c['st'][:70]!r})")
    pg.click("#mnbookbtn"); pg.wait_for_timeout(250)
    rs = pg.evaluate("() => { const r = document.querySelector('dialog.mn-dlg .mn-rescue'); return r ? [!!r.querySelector('.mn-rdl'), r.querySelector('.mn-rnew') ? r.querySelector('.mn-rnew').disabled : null] : null; }")
    check(rs == [True, True], f"{R2}: the notebook offers the copy, and 'Start again' only after it ({rs})")
    with pg.expect_download() as dl:
        pg.click("dialog.mn-dlg .mn-rdl")
    body = pathlib.Path(dl.value.path()).read_text()
    check(all(s in body for s in ("{one", "{two", "{three", "{four")), f"{R2}: the downloaded copy holds the three copies and the unreadable store ({len(body)} characters)")
    check(not pg.evaluate("document.querySelector('dialog.mn-dlg .mn-rnew').disabled"), f"{R2}: after the download 'Start again' is enabled")
    pg.click("dialog.mn-dlg .mn-rnew"); pg.wait_for_timeout(100)
    check(pg.evaluate("k => localStorage.getItem(k)", KEY) == "{four", f"{R2}: the first tap on 'Start again' only arms it")
    pg.click("dialog.mn-dlg .mn-rnew"); pg.wait_for_timeout(200)
    check(pg.evaluate(STORE) not in (None, "ERR") and pg.evaluate("document.querySelector('dialog.mn-dlg .mn-rescue .mn-rnew')") is None, f"{R2}: the second tap starts an empty, readable notebook")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    write(pg, x, "saved after starting again")
    check(pg.evaluate(NOTES).get(x, {}).get("text") == "saved after starting again", f"{R2}: notes save again after the fresh start")
    check(not errs, f"{R2} part page: no page errors {errs[:2]}")
    pg.close(); ctx.close()
    # a slide note held back by full storage catches up with the slide in view once it is saved
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    pg, errs = new_page(ctx, P1 + "#slides", init=TOGGLE); slides(pg)
    pg.evaluate("window.__mnBlock = true"); pg.click(SB); pg.wait_for_timeout(120)
    pg.locator(SC + " textarea").fill("slide one, written while full"); pg.wait_for_timeout(800)
    pg.click("#svnext"); pg.wait_for_timeout(300); s = pg.evaluate(SSTATE)
    check(s["n"].startswith("2 /") and s["text"] == "slide one, written while full", f"{R2}: while storage is full the card keeps slide 1's text on slide 2 ({s['n']})")
    pg.evaluate("window.__mnBlock = false"); pg.locator(SC + " textarea").press("End"); pg.keyboard.type("."); pg.wait_for_timeout(900)
    s = pg.evaluate(SSTATE); ns = pg.evaluate(NOTES)
    lab = pg.evaluate("document.querySelector('#v-slides .mn-card textarea').getAttribute('aria-label')")
    check(ns.get(pid(1, "slides", 1), {}).get("text") == "slide one, written while full." and pid(1, "slides", 2) not in ns, f"{R2}: once saved, the text went to slide 1 and nothing to slide 2 ({sorted(ns)})")
    check(s["text"] == "" and lab.startswith("My note for Slide 2"), f"{R2}: the card then follows slide 2 ({s['text']!r}, {lab!r})")
    check(not errs, f"{R2} slides: no page errors {errs[:2]}")
    pg.close(); ctx.close()
    # an empty 'course' in a file is refused; a date from the future is kept no later than now
    ctx = b.new_context(viewport={"width": 1400, "height": 900})
    nb, nerrs = new_page(ctx, "notebook.html"); fa = pid(1, "notes", N1[0])
    nb.set_input_files("#mnbook .mn-imp", files=nfile({fa: note("01-heat-transfer-1", 0, "no course")}, course="")); nb.wait_for_timeout(350)
    check(nb.evaluate(BOOK, "#mnbook")["msg"] == "This is not a notes backup of this course." and not nb.evaluate(NOTES), f"{R2}: a file with an empty 'course' is refused")
    nb.set_input_files("#mnbook .mn-imp", files=nfile({fa: note("01-heat-transfer-1", 0, "future", u=8.64e15, c=8.64e15)})); nb.wait_for_timeout(350)
    st = nb.evaluate("k => [JSON.parse(localStorage.getItem(k)).notes, Date.now()]", KEY)
    check(st[0][fa]["u"] <= st[1], f"{R2}: a future date is kept no later than now ({st[0][fa]['u']} <= {st[1]})")
    check(not nerrs, f"{R2} notebook: no page errors {nerrs[:2]}")
    nb.close(); ctx.close()
    b.close()
print(f"\n{npass} checks passed, {len(fails)} failed"); sys.exit(1 if fails else 0)
