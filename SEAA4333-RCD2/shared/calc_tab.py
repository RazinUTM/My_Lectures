# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
"""The Calculator tab of the SEAA 4333 Unit pages: one calculator, the same from every Unit that has the tab.

The lecturer, 14 Dec 2026: every Unit comes to the same calculator. So the tab is not part of any Unit's
sources. Its view is calc_view.html, its styles and scripts are the files named below, all in this folder,
and a Unit's web/build_page.py asks this module for them:

    sys.path.insert(0, str(course / "shared")); import calc_tab
    body_src = calc_tab.place(body_src, course / "shared", start="cal3")   # before the sources are parsed
    css = course.css + calc_tab.css(course / "shared")
    ... {mini} + calc_tab.scripts(course / "shared") + <script>annotate.js ...

and the Unit's sources hold two markers: <!-- calc-tab --> in the tab bar of p0_head.html, after the Explorer,
and <!-- calc-view --> in p5, before the Glossary. `start` is the calculator a reader of that Unit meets first
(cal1 Slenderness for Unit 7, cal3 Short column design for Unit 8, cal4 Slender column design for Unit 9);
the address (#calc-cal5) or the reader's own last choice in that Unit comes before it.

What makes it the same calculator and not three copies:
  - one source: a change here reaches every Unit at its next build (./build.sh in each Unit folder);
  - one set of typed values: the view names a key of the browser's storage for the course (data-calc-store),
    so the numbers typed in the page of Unit 7 are there in the pages of Units 8 and 9;
  - one copy of KaTeX, in vendor/, fetched by whichever page opens the tab first and then cached.

A Unit that already includes calcsheet.css and subtabs.css/js for its own Examples and Notes (Unit 7) passes
them in `have`, so that nothing is inlined twice.
"""
from __future__ import annotations

from pathlib import Path

TAB = ('<button class="tab" role="tab" data-view="calc" id="t-calc"><span class="en">Calculator</span>'
       '<span class="ms">Kalkulator</span></button>')
CSS = ("calcsheet.css", "subtabs.css", "calc.css")
JS = ("subtabs.js", "calc.js", "calc_column.js", "calc_loads.js", "calc_design.js", "calc_biaxial.js")
CALCULATORS = ("cal1", "cal2", "cal3", "cal4", "cal5")
# the screen guide (the ⓘ button): the tab bar with the Calculator in it, and the row of calculators
TABS = ["Start, Notes, Slides, Examples, Exercises, Explorer, Calculator and Glossary. A badge shows done out of total.",
        "Mula, Nota, Slides, Contoh, Latihan, Explorer, Kalkulator dan Glosari. Lencana menunjukkan selesai daripada jumlah."]
REGION = [".view:not([hidden]) > .subnav", "Calculators", "Kalkulator",
          "One calculator at a time: tap a button to change, or Previous and Next under the calculator. "
          "The same five calculators, with the values you typed, are in the Calculator tab of Units 7, 8 and 9.",
          "Satu kalkulator pada satu masa: tekan butang untuk bertukar, atau Sebelumnya dan Seterusnya di bawah kalkulator. "
          "Lima kalkulator yang sama, dengan nilai yang anda taip, ada dalam tab Kalkulator Unit 7, 8 dan 9."]


def place(body_src: str, shared: Path, start: str = "cal1") -> str:
    """The sources of a page with the tab button and the view in place of their two markers."""
    assert start in CALCULATORS, start
    view = (shared / "calc_view.html").read_text(encoding="utf-8")
    assert view.count("@start@") == 1
    for marker, text in (("<!-- calc-tab -->", TAB), ("<!-- calc-view -->", view.replace("@start@", start).rstrip("\n"))):
        assert body_src.count(marker) == 1, f"the page sources need {marker} exactly once"
        body_src = body_src.replace(marker, text)
    return body_src


def css(shared: Path, have: tuple = ()) -> str:
    """The styles of the tab, less the files the Unit includes already."""
    return "".join((shared / f).read_text(encoding="utf-8") for f in CSS if f not in have)


def scripts(shared: Path, have: tuple = ()) -> str:
    """The scripts of the tab, each its own <script>, less the files the Unit includes already."""
    return "".join("<script>\n" + (shared / f).read_text(encoding="utf-8") + "</script>\n" for f in JS if f not in have)
