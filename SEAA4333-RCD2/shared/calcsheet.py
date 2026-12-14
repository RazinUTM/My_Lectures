#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
"""Calc sheets for the Examples view: a worked example set out as Ref | Calculations | Output.

What: a worked example is written as a list of steps (a Unit's web/src/examples_calc.py). This module works
out the numbers, writes every line of working as LaTeX, and returns the HTML of the sheet:
  0  Given data            symbol, description, value, source
  n  a numbered part       (one "step" of the page's Show-step button; class xstep, so the engine in
                            shared/course.js reveals the parts one at a time, as before)
  n.m  one calculation     Ref | the formula in symbols, then with the numbers, then the boxed result,
                            "where" (each number with the place it comes from) and "why" | Output
with limits ("not less than 0.1"), comparisons that end in a verdict, text steps and a closing summary.
The equations are drawn as SVG at build time by shared/calcsheet_tex.js; their LaTeX stays in data-tex.

How to use it, from a Unit's build:
    S = Sheet("x1")
    S.given("b", r"b", 250, "mm", en="Section width", ms="Lebar section")
    S.part(en="Section", ms="Section")
    S.calc("Ac", r"A_c", "b*h", Fix(0), "mm2", ref="Statics", en="Area", ms="Luas",
           lines=[r"b\\,h", r"@b@ \\times @h@"])
    html_by_id, defs = render([S], node_modules)      # the SVG renderer runs once for all sheets
In a line, @name@ prints the value of a variable as the sheet shows it, and @=expression|f3@ prints a number
worked out on the spot (f3: three decimals; e9.4: a mantissa of four decimals times ten to the ninth).

Why it is like this:
- The numbers are worked out here, at full precision, from the given data; nothing is typed twice.
- A reader with a calculator must get what the sheet prints. audit() therefore reads every numeric line as it
  is printed, works it out, and stops the build unless it rounds to the boxed result. Where the rounded
  operands of a line give another last digit, show one more digit of the operand (show={"name": Fix(4)}).
- The layout is a design-office calc sheet (the form of the course's own design sheets and textbook). The
  code is written for this repository; none comes from the RC Design Worked Solutions app.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PX_PER_EX = 8.0          # working lines: about 17.5 px per em, beside 14.5 px text
PX_PER_EX_OUT = 7.4      # the Output column
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")

UNITS = {                # key: (LaTeX, HTML)
    "": ("", ""),
    "mm": (r"\text{mm}", "mm"), "mm2": (r"\text{mm}^2", "mm²"), "mm3": (r"\text{mm}^3", "mm³"),
    "mm4": (r"\text{mm}^4", "mm⁴"), "m": (r"\text{m}", "m"), "kN": (r"\text{kN}", "kN"),
    "kNm": (r"\text{kN m}", "kN m"), "N/mm2": (r"\text{N/mm}^2", "N/mm²"),
}
GREEK = {r"\lambda": "λ", r"\varphi": "φ", r"\phi": "φ", r"\omega": "ω", r"\sum": "Σ", r"\textstyle": "",
         r"\beta": "β", r"\alpha": "α", r"\gamma": "γ", r"\theta": "θ", r"\Delta": "Δ"}


# ------------------------------------------------------------------------------------------- number formats
class Fix:
    """A number with a fixed count of decimals; 10 000 and above are grouped in threes (75 000)."""

    def __init__(self, dec: int = 0):
        self.dec = dec

    def _s(self, v: float) -> tuple[str, str, str]:
        s = f"{round(v, self.dec) + 0.0:.{self.dec}f}"
        if s.startswith("-") and float(s) == 0:
            s = s[1:]
        sign, s = ("-", s[1:]) if s.startswith("-") else ("", s)
        whole, _, frac = s.partition(".")
        return sign, whole, frac

    def tex(self, v: float) -> str:
        sign, whole, frac = self._s(v)
        if len(whole) > 4:
            whole = re.sub(r"(?<=\d)(?=(\d{3})+$)", r"\\,", whole)
        return sign + whole + ("." + frac if frac else "")

    def html(self, v: float) -> str:
        return self.tex(v).replace(r"\,", " ").replace("-", "−")

    def shown(self, v: float) -> float:
        return round(v, self.dec)


class Eng:
    """A mantissa times a fixed power of ten (0.5625 × 10⁹), so that like quantities can be compared at a glance."""

    def __init__(self, exp: int, dec: int):
        self.exp, self.dec = exp, dec

    def tex(self, v: float) -> str:
        return f"{v / 10 ** self.exp:.{self.dec}f} \\times 10^{{{self.exp}}}"

    def html(self, v: float) -> str:
        return f"{v / 10 ** self.exp:.{self.dec}f} × 10{str(self.exp).translate(SUP)}".replace("-", "−")

    def shown(self, v: float) -> float:
        return round(v / 10 ** self.exp, self.dec) * 10 ** self.exp


def fmt_of(spec: str):
    """'f3' -> Fix(3); 'e9.4' -> Eng(9, 4)."""
    if spec.startswith("f"):
        return Fix(int(spec[1:] or 0))
    if spec.startswith("e"):
        e, _, d = spec[1:].partition(".")
        return Eng(int(e), int(d or 0))
    raise ValueError(f"calcsheet: unknown number format {spec!r}")


def sym_html(tex: str) -> str:
    """A symbol written in LaTeX as the page writes symbols in running text: l_{0,z} -> l<sub>0,z</sub>."""
    s = tex
    for k, v in GREEK.items():
        s = s.replace(k, v)
    s = re.sub(r"\\(?:text|mathrm)\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[,;:! ]", " ", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"_(\w)", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\^(\w)", r"<sup>\1</sup>", s)
    if "\\" in s or "{" in s:
        raise ValueError(f"calcsheet: give html= for the symbol {tex!r}")
    return re.sub(r"\s+", " ", s).strip()


def bi(en: str, ms: str | None = None) -> str:
    """Both languages as the page's paired spans; one string when they do not differ."""
    if ms is None or ms == en:
        return en
    return f'<span class="en">{en}</span><span class="ms">{ms}</span>'


# ------------------------------------------------------------------------- reading a printed line as numbers
def _group(s: str, i: int) -> tuple[str, int]:
    """The brace group that starts at s[i] == '{': (its content, the index after its closing brace)."""
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError("calcsheet: unbalanced braces in " + s)


def _conv(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        if s.startswith(r"\frac", i):
            a, j = _group(s, s.index("{", i))
            b, j = _group(s, s.index("{", j))
            out.append(f"(({_conv(a)})/({_conv(b)}))")
            i = j
        elif s.startswith(r"\sqrt", i):
            a, j = _group(s, s.index("{", i))
            out.append(f"sqrt({_conv(a)})")
            i = j
        elif s.startswith(r"\max", i) or s.startswith(r"\min", i):
            out.append(s[i + 1:i + 4])
            i += 4
        elif s[i] == "^":
            if s[i + 1] == "{":
                a, j = _group(s, i + 1)
            else:
                a, j = s[i + 1], i + 2
            out.append(f"**({_conv(a)})")
            i = j
        elif s[i] == "{":
            a, j = _group(s, i)
            out.append(f"({_conv(a)})")
            i = j
        elif s[i] in "[]":
            out.append("(" if s[i] == "[" else ")")
            i += 1
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def line_value(tex: str) -> float:
    """Work out a numeric line exactly as it is printed (the reader's calculator)."""
    s = re.sub(r"(?<=\d)\\,(?=\d{3})", "", tex)                       # 75\,000
    s = re.sub(r"\\text\{[^{}]*\}(\^\d)?", "", s)                     # units
    s = s.replace(r"\left", "").replace(r"\right", "").replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = re.sub(r"\\begin\{array\}\{[lcr]+\}(.*?)\\end\{array\}",
               lambda m: ",".join(re.split(r"\\\\(?:\[[^\]]*\])?", m.group(1))), s, flags=re.S)
    s = s.replace(r"\times", "*").replace(r"\cdot", "*").replace(r"\{", "(").replace(r"\}", ")")
    s = re.sub(r"\\[,;:! ]", " ", s).replace(";", ",")
    py = re.sub(r"\)\s*\(", ")*(", _conv(s))
    if "\\" in py:
        raise ValueError(f"calcsheet: cannot read the line {tex!r} as numbers (got {py!r})")
    return float(eval(py, {"__builtins__": {}}, {"sqrt": math.sqrt, "max": max, "min": min}))   # noqa: S307 (our own lines)


# ----------------------------------------------------------------------------------------------- the sheet
class Var:
    def __init__(self, name, tex, val, fmt, unit, src, html_sym=None, desc=("", "")):
        self.name, self.tex, self.val, self.fmt, self.unit, self.src = name, tex, val, fmt, unit, src
        self.html = html_sym or sym_html(tex)
        self.desc = desc                     # (en, ms): what the quantity is, for the summary

    def disp_tex(self, fmt=None) -> str:
        return (fmt or self.fmt).tex(self.val)

    def eq_tex(self, fmt=None) -> str:
        u = UNITS[self.unit][0]
        return f"{self.tex} = {self.disp_tex(fmt)}" + (rf"\ {u}" if u else "")

    def eq_html(self, fmt=None) -> str:
        u = UNITS[self.unit][1]
        return f"{self.html} = {(fmt or self.fmt).html(self.val)}" + (f" {u}" if u else "")


class Sheet:
    """One worked example. Build it step by step, then render([sheet, …]) gives its HTML."""

    GIVEN = ("given", "diberi")

    def __init__(self, xid: str):
        self.xid = xid
        self.v: dict[str, Var] = {}
        self.given_rows: list[str] = []
        self.parts: list[dict] = []          # {n, en, ms, rows: [html with @@SVG:id@@ tokens]}
        self.jobs: list[dict] = []           # {id, tex, px} for calcsheet_tex.js
        self.flags: dict[str, bool] = {}
        self.problems: list[str] = []
        self.nsteps = 0
        self.last_no = ""                    # the number of the step written last ("8.2")

    # ---- values
    def val(self, name: str) -> float:
        return self.v[name].val

    def _ns(self) -> dict:
        ns = {k: x.val for k, x in self.v.items()}
        ns.update(sqrt=math.sqrt, max=max, min=min, abs=abs)
        return ns

    def _eval(self, expr: str) -> float:
        return float(eval(expr, {"__builtins__": {}}, self._ns()))      # noqa: S307 (our own expressions)

    def v_shown(self, expr: str) -> float:
        """The expression worked out with every variable as the sheet prints it."""
        ns = {k: x.fmt.shown(x.val) for k, x in self.v.items()}
        ns.update(sqrt=math.sqrt, max=max, min=min, abs=abs)
        return float(eval(expr, {"__builtins__": {}}, ns))              # noqa: S307

    def _fill(self, line: str, show: dict | None, used: list[str] | None = None) -> str:
        """@name@ -> the value as shown; @=expr|f3@ -> a number worked out here."""
        def rep(m):
            body = m.group(1)
            if body.startswith("="):
                expr, _, spec = body[1:].partition("|")
                return fmt_of(spec or "f3").tex(self._eval(expr))
            if body not in self.v:
                raise KeyError(f"calcsheet {self.xid}: @{body}@ is not defined yet")
            if used is not None and body not in used:
                used.append(body)
            return self.v[body].disp_tex((show or {}).get(body))
        return re.sub(r"@([^@]+)@", rep, line)

    # ---- pieces of markup
    def _svg(self, tex: str, px: float, cls: str = "", label: bool = True) -> str:
        """A token for one equation; render() swaps it for the wrapper and its SVG."""
        eid = f"{self.xid}_{len(self.jobs) + 1}"
        self.jobs.append({"id": eid, "tex": tex, "px": px, "label": label, "cls": cls})
        return f"@@EQ:{eid}@@"

    def _src(self, var: Var) -> str:
        kind, a = var.src
        if kind == "given":
            return bi(*self.GIVEN)
        if kind == "step":
            return bi(f"step {a}", f"langkah {a}")
        return a

    def _where(self, used: list[str], show: dict | None) -> str:
        if not used:
            return ""
        chips = "".join(f'<span class="cs-chip"><span>{self.v[n].eq_html((show or {}).get(n))}</span><small>{self._src(self.v[n])}</small></span>' for n in used)
        return f'<p class="cs-where"><span class="cs-wl">{bi("where", "dengan")}</span>{chips}</p>'

    @staticmethod
    def _why(why) -> str:
        return f'<p class="cs-why"><span class="cs-wy">{bi("Why", "Mengapa")}</span>{bi(*why)}</p>' if why else ""

    def _row(self, ref: str, title: tuple, body: str, out: str) -> str:
        part = self.parts[-1]
        part["k"] += 1
        no = f'{part["n"]}.{part["k"]}'
        self.nsteps += 1
        row = (f'<div class="cs-row" id="{self.xid}-{part["n"]}-{part["k"]}"><p class="cs-ref">{ref}</p>'
               f'<div class="cs-calc"><h5 class="cs-t"><span class="cs-no">{no}</span><span>{bi(*title)}</span></h5>{body}</div>'
               f'<div class="cs-out">{out}</div></div>')
        part["rows"].append(row.replace("@@NO@@", no))
        self.last_no = no
        return no

    # ---- the steps
    def given(self, name, tex, val, unit="", fmt=None, *, en, ms, src=None, html_sym=None):
        """A given value: a row of part 0 and a variable for the steps. src: text for the last column."""
        fmt = fmt or Fix(0)
        var = Var(name, tex, float(val), fmt, unit, ("given", ""), html_sym, (en, ms))
        self.v[name] = var
        u = UNITS[unit][1]
        self.given_rows.append(
            f'<p class="cs-g"><span class="cs-gs">{var.html}</span><span class="cs-gd">{bi(en, ms)}</span>'
            f'<span class="cs-gv">{fmt.html(var.val)}{(" <small>" + u + "</small>") if u else ""}</span>'
            f'<span class="cs-gr{"" if src else " g"}">{src or bi("Given", "Diberi")}</span></p>')

    def info(self, en, ms, val_en, val_ms=None):
        """A given fact in words (braced or unbraced, how the beams frame in)."""
        self.given_rows.append(f'<p class="cs-g cs-gt"><span class="cs-gs"></span><span class="cs-gd">{bi(en, ms)}</span>'
                               f'<span class="cs-gw">{bi(val_en, val_ms)}</span></p>')

    def part(self, en, ms):
        self.parts.append({"n": len(self.parts) + 1, "k": 0, "en": en, "ms": ms, "rows": []})

    def calc(self, name, tex, expr, fmt, unit="", *, ref, en, ms, lines, why=None, show=None, html_sym=None, nsym=1):
        """value = expr, at full precision. lines: the working after 'symbol =', the first nsym in symbols and
        the rest with numbers (each of those must round to the result as printed)."""
        val = self._eval(expr)
        used: list[str] = []
        body_lines = [self._fill(x, show, used) for x in lines]
        var = Var(name, tex, val, fmt, unit, ("step", "?"), html_sym, (en, ms))
        for k, line in enumerate(body_lines[nsym:], start=nsym):
            try:
                got = line_value(line)
            except Exception as e:                                           # noqa: BLE001
                self.problems.append(f"{self.xid} {name}: line {k + 1} cannot be read ({e})")
                continue
            if fmt.tex(got) != fmt.tex(val):
                self.problems.append(f"{self.xid} {name}: line {k + 1} '{line}' gives {fmt.tex(got)} as printed, "
                                     f"the result is {fmt.tex(val)} ({val!r})")
        u = UNITS[unit][0]
        result = rf"\boxed{{{fmt.tex(val)}}}" + (rf"\ {u}" if u else "")
        rows = [f"{tex} &= {body_lines[0]}"] + [f"&= {x}" for x in body_lines[1:]] + [f"&= {result}"]
        eq = r"\begin{aligned}" + r"\\[3pt] ".join(rows) + r"\end{aligned}"
        body = (f'<div class="eqrow cs-eq"><span class="lbl" hidden>@@NO@@</span>{self._svg(eq, PX_PER_EX)}</div>'
                + self._where(used, show) + self._why(why))
        self.v[name] = var
        no = self._row(ref, (en, ms), body, self._svg(var.eq_tex(), PX_PER_EX_OUT, "cs-o", label=False))
        var.src = ("step", no)
        return val

    def limit(self, name, tex, of, bound, kind="min", *, ref, en, ms, why=None, html_sym=None, bound_fmt=None):
        """A lower (kind='min') or upper ('max') limit on the variable `of`; defines `name`."""
        x = self.v[of]
        hit = x.val < bound if kind == "min" else x.val > bound
        bfmt = bound_fmt or Fix(1)
        rel = ("<" if hit else r"\ge") if kind == "min" else (">" if hit else r"\le")
        shown_hit = x.fmt.shown(x.val) < bound if kind == "min" else x.fmt.shown(x.val) > bound
        if shown_hit != hit:
            self.problems.append(f"{self.xid} {name}: {x.fmt.tex(x.val)} against {bound} reads the other way when rounded")
        var = Var(name, tex, bound if hit else x.val, bfmt if hit else x.fmt, x.unit, ("step", "?"), html_sym, x.desc)
        line = self._svg(rf"{x.eq_tex()} \;{rel}\; {bfmt.tex(bound)}", PX_PER_EX)
        if hit:
            box = (f'<p class="cs-box warn"><b>{bi("Limit reached.", "Had dicapai.")}</b> '
                   f'{bi("Use", "Guna")} {var.eq_html()}.</p>')
            tag = f'<span class="cs-tag warn">{bi("limit reached", "had dicapai")}</span>'
        else:
            box = (f'<p class="cs-box ok"><b>{bi("Limit not reached.", "Had tidak dicapai.")}</b> '
                   f'{bi("Keep", "Kekalkan")} {var.eq_html()}.</p>')
            tag = f'<span class="cs-tag">{bi("limit not reached", "had tidak dicapai")}</span>'
        body = (f'<div class="eqrow cs-eq"><span class="lbl" hidden>@@NO@@</span>{line}</div>'
                f'<p class="cs-where"><span class="cs-wl">{bi("where", "dengan")}</span><span class="cs-chip"><span>{x.eq_html()}</span><small>{self._src(x)}</small></span></p>'
                + box + self._why(why))
        self.v[name] = var
        self.flags[name] = hit
        no = self._row(ref, (en, ms), body, self._svg(var.eq_tex(), PX_PER_EX_OUT, "cs-o", label=False) + tag)
        var.src = ("step", no)
        return hit

    def compare(self, flag, lhs, rhs, *, ref, en, ms, above, below, why=None, strict=True, show=None):
        """lhs against rhs, each (LaTeX with @name@, expression). above/below: what follows when lhs is larger
        (strict: >, else ≥) or not: dict(box=(en, ms), out=(en, ms), kind='info'|'ok'|'warn').
        Sets self.flags[flag] = lhs is larger."""
        used: list[str] = []
        lt, rt = self._fill(lhs[0], show, used), self._fill(rhs[0], show, used)
        lv, rv = self._eval(lhs[1]), self._eval(rhs[1])
        big = lv > rv if strict else lv >= rv
        rel = (">" if big else r"\le") if strict else (r"\ge" if big else "<")
        case = above if big else below
        body = (f'<div class="eqrow cs-eq"><span class="lbl" hidden>@@NO@@</span>{self._svg(rf"{lt} \;{rel}\; {rt}", PX_PER_EX)}</div>'
                + self._where(used, show)
                + f'<p class="cs-box {case.get("kind", "info")}">{bi(*case["box"])}</p>' + self._why(why))
        if (self.v_shown(lhs[1]) > self.v_shown(rhs[1]) if strict else self.v_shown(lhs[1]) >= self.v_shown(rhs[1])) != big:
            self.problems.append(f"{self.xid} {flag}: the comparison reads the other way with the values as printed")
        cls = {"ok": " ok", "warn": " warn"}.get(case.get("kind", "info"), "")
        new = [Var(n, t, float(val), f, u, ("step", "?"), None, (en, ms)) for (n, t, val, f, u) in case.get("sets", [])]
        for x in new:
            self.v[x.name] = x
        self.flags[flag] = big
        if case.get("out_var"):
            o = self._svg(self.v[case["out_var"]].eq_tex(), PX_PER_EX_OUT, "cs-o", label=False)
        else:
            o = f'<p class="cs-verdict{cls}">{bi(*case["out"])}</p>'
        no = self._row(ref, (en, ms), body, o)
        for x in new:
            x.src = ("step", no)
        return big

    def text(self, *, ref, en, ms, body, out=None, sets=None, why=None, out_var=None):
        """A step in words. sets: [(name, tex, value, fmt, unit)] defined by this step; out_var: the one shown
        in the Output column (else out=(en, ms) as a verdict)."""
        new = [Var(n, t, float(val), f, u, ("step", "?"), None, (en, ms)) for (n, t, val, f, u) in (sets or [])]
        for x in new:
            self.v[x.name] = x
        if out_var:
            o = self._svg(self.v[out_var].eq_tex(), PX_PER_EX_OUT, "cs-o", label=False)
        else:
            o = f'<p class="cs-verdict">{bi(*out)}</p>' if out else ""
        no = self._row(ref, (en, ms), f'<p class="cs-p">{bi(*body)}</p>' + self._why(why), o)
        for x in new:
            x.src = ("step", no)

    def summary(self, rows, *, en="Summary", ms="Ringkasan"):
        """The closing table. rows: variable names, or ((en, ms) what, (en, ms) verdict, step number)."""
        trs = []
        for r in rows:
            if isinstance(r, str):
                x = self.v[r]
                u = UNITS[x.unit][1]
                trs.append(f'<tr><td class="s">{x.html}</td><td class="d">{bi(*x.desc)}</td>'
                           f'<td class="v">{x.fmt.html(x.val)}{(" " + u) if u else ""}</td><td class="w">{self._src(x)}</td></tr>')
            else:
                what, value, step = r
                trs.append(f'<tr class="vd"><td class="s"></td><td class="d">{bi(*what)}</td><td class="v t">{bi(*value)}</td>'
                           f'<td class="w">{bi("step " + step, "langkah " + step)}</td></tr>')
        table = '<div class="tbl"><table class="cs-sum"><tbody>' + "".join(trs) + "</tbody></table></div>"
        self._row("", (en, ms), table, "")

    # ---- the whole sheet
    def html(self) -> str:
        head = ('<div class="cs-head" aria-hidden="true"><span>Ref.</span>'
                f'<span>{bi("Calculations", "Pengiraan")}</span><span>Output</span></div>')
        given = (f'<div class="cs-given"><h4><span class="xn">0</span> {bi("Given data", "Data yang diberi")}</h4>'
                 f'<div class="cs-gl">{"".join(self.given_rows)}</div></div>')
        parts = "".join(
            f'<div class="xstep cs-sec" id="{self.xid}-s{p["n"]}"><h4><span class="xn">{p["n"]}</span> {bi(p["en"], p["ms"])}</h4>'
            f'<div class="bd">{"".join(p["rows"])}</div></div>' for p in self.parts)
        return f'<div class="cs" id="{self.xid}-cs">{head}{given}{parts}</div>'


# ------------------------------------------------------------------------------------------------- render
def render(sheets: list[Sheet], node_modules: Path) -> tuple[dict[str, str], str]:
    """({xid: html of the sheet}, the hidden <svg> with the glyphs, to be put in the page once).
    Stops when a sheet does not add up as printed."""
    problems = [p for s in sheets for p in s.problems]
    if problems:
        raise SystemExit("calcsheet: the sheet does not add up as printed:\n  " + "\n  ".join(problems))
    jobs = [{"id": j["id"], "tex": j["tex"]} for s in sheets for j in s.jobs]
    res = subprocess.run(["node", str(HERE / "calcsheet_tex.js")], input=json.dumps(jobs), capture_output=True, text=True,
                         env={**os.environ, "NODE_PATH": str(node_modules)})
    if res.returncode:
        raise SystemExit("calcsheet_tex.js failed:\n" + res.stderr)
    data = json.loads(res.stdout)
    out = {}
    for s in sheets:
        page = s.html()
        for j in s.jobs:
            svg = data["svg"][j["id"]]
            w, h = re.search(r'width="([\d.]+)ex"', svg), re.search(r'height="([\d.]+)ex"', svg)
            wpx, hpx = round(float(w.group(1)) * j["px"]), round(float(h.group(1)) * j["px"])
            svg = re.sub(r'^<svg style="[^"]*"', f'<svg style="min-width:{round(wpx * 0.62)}px"', svg)
            svg = svg.replace(w.group(0), f'width="{wpx}"', 1).replace(h.group(0), f'height="{hpx}"', 1)
            tex = html.escape(j["tex"], quote=True)
            if j["label"]:                      # the working: its LaTeX stays in the page (screen readers, Dr RJ)
                svg = svg.replace('role="img"', f'role="img" aria-label="{tex}"', 1)
                attr = f' data-tex="{tex}"'
            else:                               # the Output column repeats the boxed result
                svg = svg.replace(' role="img"', "", 1)
                attr = ' aria-hidden="true"'
            cls = "eqwrap" + (" " + j["cls"] if j["cls"] else "")
            token = f"@@EQ:{j['id']}@@"
            assert page.count(token) == 1, token
            page = page.replace(token, f'<div class="{cls}" data-eq="{j["id"]}"{attr} style="width:{wpx}px">{svg}</div>')
        out[s.xid] = page
    return out, data["defs"]


if __name__ == "__main__":
    # python3 shared/calcsheet.py: the number formats and the reader's calculator, on lines whose value is known
    assert Fix(0).tex(75000) == r"75\,000" and Fix(0).tex(5400) == "5400" and Fix(3).html(-0.58333) == "−0.583"
    assert Eng(9, 4).tex(562.5e6) == r"0.5625 \times 10^{9}" and Eng(5, 3).html(104166.7) == "1.042 × 10⁵"
    assert sym_html(r"\lambda_{lim,z}") == "λ<sub>lim,z</sub>" and sym_html("k_{1,z} = k_{2,z}") == "k<sub>1,z</sub> = k<sub>2,z</sub>"
    r2 = math.sqrt
    for line, want in [(r"\frac{250 \times 300^3}{12}", 250 * 300 ** 3 / 12), (r"\frac{1200 \times 10^{3}}{75\,000 \times 17.0}", 1200e3 / (75000 * 17)),
                       (r"1.7 - (-0.583)", 2.283), (r"\frac{20 \times 0.7 \times 1.1 \times 2.283}{\sqrt{0.941}}", 20 * 0.7 * 1.1 * 2.283 / r2(0.941)),
                       (r"0.5 \times 5400 \times \sqrt{\left(1+\frac{0.1}{0.45+0.1}\right)\left(1+\frac{0.1}{0.45+0.1}\right)}", 2700 * (1 + 0.1 / 0.55)),
                       (r"3000 \times \max\left\{\begin{array}{l}\sqrt{1.7544}\\[3pt] 1.0909 \times 1.2350\end{array}\right\}", 3000 * max(r2(1.7544), 1.0909 * 1.2350))]:
        got = line_value(line)
        assert abs(got - want) <= 1e-9 * abs(want), (line, got, want)
    print("calcsheet: formats and printed lines read as expected")

