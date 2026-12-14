#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
"""Build index.html, the Unit 7 page, from web/src and the course's shared engine.

What: joins web/src/p*.html (the page body, in file-name order); renders every display equation
(div.eqwrap[data-tex]) to SVG with web/tex2svg.js and keeps its LaTeX in data-tex; gives every image in
img/ its width and height; builds window.COURSE (the manifest the engine counts, routes and searches
with) from the page itself and slides/deck.html; and writes one self-contained index.html in this topic
folder: the preferences script that runs before first paint, the fonts, ../shared/course.css,
the body, window.COURSE, ../shared/course.js and web/src/exercises.js, all inline.
The worked examples of the Examples view are calc sheets (Ref | Calculations | Output): their steps are
written in web/src/examples_calc.py, worked out and set out by ../shared/calcsheet.py, and put where the
body has <div class="cs-slot" data-cs="x1">; ../shared/calcsheet.css follows course.css.
The Notes and the Examples show one section at a time (sub-tabs): the body has an empty
<nav class="subnav" data-sub="nsec"> in each of the two views, ../shared/subtabs.css follows the other
styles and ../shared/subtabs.js runs as its own script after the engine (see its header).

The Calculator tab (14 Dec 2026) is not in this Unit's sources: it is the same in every Unit that has it.
../shared/calc_tab.py puts its tab button and its view where the sources have <!-- calc-tab --> and
<!-- calc-view -->, and gives its styles and scripts (see that file).
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup
from PIL import Image

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent            # web/
topic = here.parent                               # 07-columns-1/
course = topic.parent                             # SEAA4333-RCD2/

TITLE = "SEAA 4333 · Unit 7 · Columns I"
DESCRIPTION = ("SEAA 4333 Reinforced Concrete Design II, Unit 7: braced or unbraced, effective length from the "
               "beams, slenderness ratio and the EC2 limit, short or slender about each axis. Notes, slides, model "
               "answers, exercises and the Column Lab.")
PREFS_KEY = "seaa4333-prefs"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400'
         '&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500;600'
         '&family=Archivo:wght@700;800&family=Atkinson+Hyperlegible:wght@400;700&display=swap">')
# Preferences (language, theme, text size, folded description) applied before first paint: rz-settings-buttons.
PREFS = ('<script>(function(){try{var r=document.documentElement,p=JSON.parse(localStorage.getItem("' + PREFS_KEY + '")||"null")||{};'
         'if(p.lang==="ms"){r.setAttribute("data-lang","ms");r.lang="ms"}'
         'if(p.theme==="light"||p.theme==="dark")r.setAttribute("data-theme",p.theme);'
         'var f=+p.font||1;r.style.setProperty("--font-scale",String(f));r.style.setProperty("--ts",String(f));'
         'if(p.fold||(p.fold==null&&window.matchMedia&&matchMedia("(max-width:600px)").matches))r.classList.add("subfold")}catch(e){}})();</script>')
EX_PX = 9.0          # px per ex for the equation SVGs (about 20 px per em: a little larger than the reading text)

# Screen guide (ⓘ): [selector, title EN, title MS, what it does EN, MS], in tour order.
REGIONS = [
    [".crumbs", "Where you are", "Di mana anda berada", "The way back: For My Students, My Lectures, the SEAA 4333 course home, this Unit.", "Jalan kembali: For My Students, My Lectures, laman kursus SEAA 4333, Unit ini."],
    ["#hcontact", "Your lecturer", "Pensyarah anda", "Questions about the course go to this email.", "Soalan tentang kursus dihantar ke e-mel ini."],
    [".htitle", "This Unit", "Unit ini", "The title and what the Unit covers. The arrow folds the description away.", "Tajuk dan apa yang Unit ini liputi. Anak panah melipat penerangan."],
    ["#hsearch", "Search", "Carian", "Finds sections, slides, examples, exercises, Explorer tasks and glossary terms on this page. Press / to jump here.", "Mencari seksyen, slide, contoh, latihan, tugasan Explorer dan istilah glosari dalam halaman ini. Tekan / untuk terus ke sini."],
    ["#snbtn", "Short notes", "Nota ringkas", "The formulas and rules of the Unit on one sheet, for revision.", "Formula dan peraturan Unit pada satu helaian, untuk ulang kaji."],
    [".prefs", "Settings", "Tetapan", "Language (BM/EN), light or dark theme, text size (AA), a QR code that opens this page on a phone, and this guide. The choice is kept for every Unit of the course.", "Bahasa (BM/EN), tema cerah atau gelap, saiz teks (AA), kod QR untuk membuka halaman ini di telefon, dan panduan ini. Pilihan disimpan untuk setiap Unit kursus."],
    [".navrow", "Tabs", "Tab", "Start, Notes, Slides, Examples, Exercises, Explorer, Calculator and Glossary. A badge shows done out of total.", "Mula, Nota, Slides, Contoh, Latihan, Explorer, Kalkulator dan Glosari. Lencana menunjukkan selesai daripada jumlah."],
    [".view:not([hidden]) > .subnav", "Sections of this tab", "Seksyen tab ini", "One section of the notes, one example or one calculator at a time: tap a button to change, or Previous and Next under the section. An example opens with its steps hidden. All, in the Notes and the Examples, shows the whole tab, one section under the other. The same five calculators, with the values you typed, are in the Calculator tab of Units 7, 8 and 9.", "Satu seksyen nota, satu contoh atau satu kalkulator pada satu masa: tekan butang untuk bertukar, atau Sebelumnya dan Seterusnya di bawah seksyen. Setiap contoh dibuka dengan langkahnya tersembunyi. Semua, dalam Nota dan Contoh, memaparkan seluruh tab, satu seksyen di bawah yang lain. Lima kalkulator yang sama, dengan nilai yang anda taip, ada dalam tab Kalkulator Unit 7, 8 dan 9."],
    [".prog", "Progress", "Kemajuan", "The mean over the tabs that count. It is your own record, kept in this browser, not a gradebook.", "Purata tab yang dikira. Ia rekod anda sendiri, disimpan dalam pelayar ini, bukan buku gred."],
    ["main", "Contents", "Kandungan", "The tab you chose. On Start, the plan shows what to do before, in and after class.", "Tab yang anda pilih. Di Mula, pelan menunjukkan apa perlu dibuat sebelum, semasa dan selepas kelas."],
    ["#rzguide", "Dr RJ, your guide", "Dr RJ, panduan anda", "Ask a question in your own words; Dr RJ points to the matching sections of this page. When the AI tutor is on, a notice in his panel says what is sent.", "Tanya soalan dengan perkataan anda sendiri; Dr RJ menunjukkan bahagian yang berkaitan dalam halaman ini. Apabila tutor AI dihidupkan, notis dalam panelnya menyatakan apa yang dihantar."],
    ["footer.foot", "Credits and licence", "Kredit dan lesen", "Who made the page, what you may reuse, and what stays in your browser.", "Siapa yang menghasilkan halaman ini, apa yang boleh digunakan semula, dan apa yang kekal dalam pelayar anda."],
]


def render_equations(soup: BeautifulSoup) -> dict:
    """Render every div.eqwrap[data-tex] with MathJax; the wrapper gets a placeholder that main() swaps for
    the SVG after the page is serialised (so the SVG never passes through an HTML parser that lowercases
    viewBox). Returns {placeholder: svg}."""
    wraps = soup.select("div.eqwrap[data-tex]")
    jobs, seen = [], {}
    for w in wraps:
        key = w.get("data-eq") or "eq"
        seen[key] = seen.get(key, 0) + 1
        uid = key if seen[key] == 1 else f"{key}{seen[key]}"
        w["data-eq"] = uid
        jobs.append({"id": uid, "tex": w["data-tex"]})
    if not jobs:
        return {}
    res = subprocess.run(["node", str(here / "tex2svg.js")], input=json.dumps(jobs), capture_output=True, text=True, cwd=here)
    if res.returncode:
        sys.exit("tex2svg.js failed:\n" + res.stderr)
    svgs, out = json.loads(res.stdout), {}
    for w in wraps:
        svg = svgs[w["data-eq"]]
        m_w, m_h = re.search(r'width="([\d.]+)ex"', svg), re.search(r'height="([\d.]+)ex"', svg)
        wpx, hpx = round(float(m_w.group(1)) * EX_PX), round(float(m_h.group(1)) * EX_PX)
        label = html.escape(w["data-tex"], quote=True)
        svg = re.sub(r'^<svg style="[^"]*"', f'<svg style="min-width:{round(wpx * 0.62)}px"', svg)
        svg = svg.replace(f'width="{m_w.group(1)}ex"', f'width="{wpx}"', 1).replace(f'height="{m_h.group(1)}ex"', f'height="{hpx}"', 1)
        svg = svg.replace('role="img"', f'role="img" aria-label="{label}"', 1)
        w["style"] = f"width:{wpx}px"
        token = f"@@EQ:{w['data-eq']}@@"
        w.clear()
        w.string = token
        out[token] = svg
    return out


def size_images(soup: BeautifulSoup) -> int:
    """Width and height on every figure (no layout shift), and a link to the full-size image: on a phone a
    1400 px figure is drawn 350 px wide, so a tap opens it in its own tab to zoom."""
    n = 0
    for img in soup.find_all("img"):
        src = img.get("src", "")
        if src.startswith("img/") and not img.get("width"):
            w, h = Image.open(topic / src).size
            img["width"], img["height"] = str(w), str(h)
            n += 1
        if src.startswith("img/") and img.parent.name == "div" and "paper" in img.parent.get("class", []):
            a = soup.new_tag("a", href=src, target="_blank", rel="noopener")
            img.wrap(a)
    return n


def calc_sheets() -> tuple[dict, str, int]:
    """The calc sheets of the Examples view: ({example id: html}, the hidden SVG that holds the glyphs of
    their equations, the number of steps). The build stops if a line of a sheet does not give its result
    as printed (see ../shared/calcsheet.py)."""
    sys.path[:0] = [str(course / "shared"), str(here / "src")]
    import calcsheet                      # noqa: E402  (../shared/calcsheet.py)
    import examples_calc                  # noqa: E402  (web/src/examples_calc.py)
    sheets = examples_calc.sheets()
    pages, defs = calcsheet.render(sheets, here / "node_modules")
    return pages, defs, sum(s.nsteps for s in sheets)


def manifest(soup: BeautifulSoup) -> dict:
    deck = BeautifulSoup((topic / "slides" / "deck.html").read_text(encoding="utf-8"), "html.parser")
    titles = [d.get("data-title", "") for d in deck.select("div.sl")]
    return {
        "part": 7, "prefix": "seaa4333", "key": "seaa4333-u7-v1", "prefs": PREFS_KEY, "lang": "en",
        "notes": [s["id"] for s in soup.select("#v-notes section.nsec")],
        "slides": len(titles), "slideTitles": titles,
        "examples": [s["id"] for s in soup.select("#v-examples section.xsec")],
        "lab": {"id": "column", "milestones": [{"id": t["data-ms"]} for t in soup.select("#v-lab .tk[data-ms]")]},
        "cando": len(soup.select(".cando .row")), "targetMin": 45,
        "avatarBase": "../shared/avatar/",
        "regions": REGIONS,
    }


def main() -> int:
    body_src = "".join(p.read_text(encoding="utf-8") for p in sorted((here / "src").glob("p*.html")))
    sys.dont_write_bytecode = True         # no __pycache__ beside the shared modules
    sys.path.insert(0, str(course / "shared"))
    import calc_tab                        # noqa: E402  (../shared/calc_tab.py: the Calculator tab, the same in every Unit)
    body_src = calc_tab.place(body_src, course / "shared", start="cal1")
    soup = BeautifulSoup(body_src, "html.parser")
    eqs = render_equations(soup)
    n_img = size_images(soup)
    meta = manifest(soup)
    deck_n = meta["slides"]
    for node in soup.select("#svscrub"):            # the slide slider and counter start at the right length
        node["max"] = str(deck_n)
    body = str(soup)
    for token, svg in eqs.items():
        assert body.count(token) == 1, token
        body = body.replace(token, svg)
    sheets, glyphs, n_steps = calc_sheets()
    for k, (xid, sheet) in enumerate(sheets.items()):     # the glyphs go in once, before the first sheet
        slot = f'<div class="cs-slot" data-cs="{xid}"></div>'
        assert body.count(slot) == 1, slot
        body = body.replace(slot, (glyphs if k == 0 else "") + sheet)
    css = (course / "shared" / "course.css").read_text(encoding="utf-8") + calc_tab.css(course / "shared")   # calcsheet.css and subtabs.css serve the Examples and Notes too
    # subtabs.js (one section of a tab at a time; the Notes and Examples use it too), then the Calculator: the frame and
    # the calculators, each its own script (KaTeX is fetched by the page, not inlined)
    calc = calc_tab.scripts(course / "shared")
    js = (course / "shared" / "course.js").read_text(encoding="utf-8")
    annot = (course / "shared" / "annotate.js").read_text(encoding="utf-8")   # the annotation toolbar, its own script
    share = (course / "shared" / "rz-share.js").read_text(encoding="utf-8")   # the QR button (open this page on a phone), its own script
    ex = (here / "src" / "exercises.js").read_text(encoding="utf-8")
    # mini-Explorers inside the notes: the shared framework, then this Unit's figures (only when the Unit has any)
    mini_src = here / "src" / "mini.js"
    mini = ("<script>\n" + (course / "shared" / "mini.js").read_text(encoding="utf-8") + "</script>\n<script>\n"
            + mini_src.read_text(encoding="utf-8") + "</script>\n") if mini_src.exists() else ""
    conf = json.dumps(meta, ensure_ascii=False).replace("</", "<\\/")
    doc = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
           '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
           f"<title>{TITLE}</title>\n"
           '<meta name="claude:viewport-fit-sides" content="cover">\n'
           f'<meta name="description" content="{html.escape(DESCRIPTION, quote=True)}">\n'
           + PREFS + "\n" + FONTS + "\n<style>\n" + css + "</style>\n</head>\n<body>\n"
           + body + f"\n<script>window.COURSE = {conf};</script>\n<script>\n{js}</script>\n<script>\n{ex}</script>\n{mini}{calc}<script>\n{annot}</script>\n<script>\n{share}</script>\n</body>\n</html>\n")
    (topic / "index.html").write_text(doc, encoding="utf-8")
    print(f"index.html: {len(doc):,} bytes; {len(eqs)} equations as SVG, {n_img} images sized, "
          f"{len(meta['notes'])} notes sections, {deck_n} slides, {len(meta['examples'])} examples "
          f"({len(sheets)} calc sheets, {n_steps} steps), "
          f"{len(meta['lab']['milestones'])} Explorer tasks, {meta['cando']} can-do rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
