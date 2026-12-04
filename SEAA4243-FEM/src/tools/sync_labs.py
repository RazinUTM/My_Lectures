"""Copy the built labs (Explorers) into the site as full HTML documents (GitHub Pages serves them raw).

The site copies get a thin bar with a way back to the course home and to the Python code. It shows
only when the Explorer is opened on its own: inside a part page's iframe (same origin, so
window.frameElement is set) the part page already has these links."""
import pathlib
SITE = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = pathlib.Path(__file__).resolve().parent.parent / "mj" / "labs" / "out"
SK = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
      '<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>\n</head>\n<body>\n')
CODE = {"shape": "../01-heat-transfer-1/index.html#lab-code", "heat": "../02-heat-transfer-2/index.html#lab-code",
        "cant": "../index.html", "stress": "../index.html", "bar": "../1d-01-bar-1/index.html#lab-code",
        "beam": "../1d-03-beam/index.html#lab-code", "truss": "../1d-04-truss/index.html#lab-code", "frame": "../1d-05-frame/index.html#lab-code",
        "buckling": "../1d-06-buckling/index.html#lab-code", "vibration": "../1d-07-vibration/index.html#lab-code",
        # the layered Explorers of the Bar weeks (optional; src/EXPLORER_PLAN.md)
        "bar-slice": "../1d-01-bar-1/index.html#lab-code", "bar-knob": "../1d-01-bar-1/index.html#lab-code", "bar-weights": "../1d-01-bar-1/index.html#lab-code",
        "bar-nodes": "../1d-02-bar-2/index.html#lab-code", "bar-weak": "../1d-02-bar-2/index.html#lab-code", "bar-exact": "../1d-02-bar-2/index.html#lab-code",
        # the layered Explorers of Weeks 3–7
        "beam-bend": "../1d-03-beam/index.html#lab-code", "beam-hermite": "../1d-03-beam/index.html#lab-code", "beam-deep": "../1d-03-beam/index.html#lab-code",
        "truss-turn": "../1d-04-truss/index.html#lab-code", "truss-tkt": "../1d-04-truss/index.html#lab-code", "truss-stable": "../1d-04-truss/index.html#lab-code",
        "frame-joint": "../1d-05-frame/index.html#lab-code", "frame-tkt": "../1d-05-frame/index.html#lab-code", "frame-hinge": "../1d-05-frame/index.html#lab-code",
        "buck-pdelta": "../1d-06-buckling/index.html#lab-code", "buck-kg": "../1d-06-buckling/index.html#lab-code", "buck-imperf": "../1d-06-buckling/index.html#lab-code",
        "vib-sdof": "../1d-07-vibration/index.html#lab-code", "vib-mass": "../1d-07-vibration/index.html#lab-code", "vib-lumped": "../1d-07-vibration/index.html#lab-code"}
LICENCE = "https://github.com/RazinUTM/My_Lectures/blob/main/SEAA4243-FEM/LICENSE.md"
A = "color:#830f3e;text-decoration:none;font-weight:600"
import sys
# python3 sync_labs.py [name ...]: sync the named Explorers only (default: every one that is built)
for name in (sys.argv[1:] or [n for n in CODE if (OUT / f"{n}.html").exists()]):
    src = (OUT / f"{name}.html").read_text()
    # dark theme for the strip and the footer (their colours are inline, so the overrides need !important)
    dark = ('#sitebar{background:#2b2326!important;border-color:#40353a!important}#sitebar a{color:#f0a6c2!important}'
            '#sitefoot{color:#95a0b2!important;border-color:#40353a!important}#sitefoot a{color:#f0a6c2!important}')
    style = (f'<style>@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]) {dark.replace("}#", "}:root:not([data-theme=light]) #")}}}'
             f':root[data-theme="dark"] {dark.replace("}#", "}:root[data-theme=dark] #")}</style>\n')
    bar = style + (f'<nav id="sitebar" hidden aria-label="Course" style="display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;'
           f'padding:8px max(16px,env(safe-area-inset-left,0px));border-bottom:1px solid #d6d8d0;background:#f5f4ef;font:600 13.5px system-ui,-apple-system,sans-serif">'
           f'<a href="../index.html" style="{A}" data-bm="⌂ SEAA 4243 · Laman kursus">⌂ SEAA 4243 · Course home</a>'
           f'<a href="{CODE[name]}" style="{A}" data-bm="⤓ Kod Python">⤓ Python code</a></nav>'
           '<script>try{if(!window.frameElement)document.getElementById("sitebar").hidden=false;}catch(e){}</script>\n')
    foot = ('<footer id="sitefoot" hidden style="padding:14px max(16px,env(safe-area-inset-left,0px)) 22px;border-top:1px solid #ded5d0;'
            'color:#6b5f63;font:12.5px/1.5 system-ui,-apple-system,sans-serif;max-width:900px">'
            # in Malay where the Explorer is bilingual (lab_ui.js swaps data-bm); the wording is that of the pages' footer (sitelib.py)
            '<span data-bm="© 2026 Ahmad Razin Zainal Abidin, pengarang bersama dan Universiti Teknologi Malaysia (Fakulti Kejuruteraan Awam). '
            'Bebas dikongsi dan diubah suai untuk pengajaran dan pembelajaran bukan komersial, dengan kredit (CC BY-NC-SA 4.0); kod di bawah lesen MIT. '
            f"Avatar pensyarah dan beberapa item lain dikecualikan: lihat <a href='{LICENCE}' target='_blank' rel='noopener' style='color:#830f3e'>lesen</a>.\">"
            '© 2026 Ahmad Razin Zainal Abidin, co-authors and Universiti Teknologi Malaysia (Faculty of Civil Engineering). '
            'Free to share and adapt for non-commercial teaching and learning, with credit (CC BY-NC-SA 4.0); the code is MIT-licensed. '
            f'The lecturer\'s avatar and some other items are excepted: see the <a href="{LICENCE}" target="_blank" rel="noopener" style="color:#830f3e">licence</a>.</span></footer>'
            '<script>try{if(!window.frameElement)document.getElementById("sitefoot").hidden=false;}catch(e){}</script>\n')
    share = '<script src="../shared/rz-share.js"></script>\n'   # the QR button, only when the Explorer is opened on its own
    (SITE / "labs" / f"{name}.html").write_text(SK + bar + src + foot + share + "\n</body>\n</html>\n")
    print(name, "synced", len(src) // 1024, "KB")
