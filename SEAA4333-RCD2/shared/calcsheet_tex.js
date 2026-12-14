// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
// Equations of a calc sheet (shared/calcsheet.py) to SVG at build time, so the page needs no maths library.
//
// What: reads a JSON array [{id, tex}] on stdin and writes {"svg": {id: "<svg …>"}, "defs": "<svg …>"} on
// stdout. A calc sheet carries a few hundred small equations, so the glyph outlines are not repeated in every
// SVG (as web/tex2svg.js does for the notes): each glyph is drawn once in "defs", one hidden <svg> that the
// page holds once, and the equations point to it with <use href="#csgN">. The MathJax bookkeeping attributes
// and the groups that carry nothing are removed. Together this makes an equation about a third of its size.
//
// How to call it (a Unit's web/build_page.py does): the Unit's own MathJax is used, so pass its folder:
//   NODE_PATH=<Unit>/web/node_modules node shared/calcsheet_tex.js < jobs.json > out.json
// Needs mathjax-full 3.2.2 (the version every Unit's web/package.json pins).
//
// The same input always gives the same output (glyph ids are numbered in order of first use).
const { mathjax } = require("mathjax-full/js/mathjax.js");
const { TeX } = require("mathjax-full/js/input/tex.js");
const { SVG } = require("mathjax-full/js/output/svg.js");
const { liteAdaptor } = require("mathjax-full/js/adaptors/liteAdaptor.js");
const { RegisterHTMLHandler } = require("mathjax-full/js/handlers/html.js");
const { AllPackages } = require("mathjax-full/js/input/tex/AllPackages.js");

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const svgJax = new SVG({ fontCache: "global" });
const doc = mathjax.document("", { InputJax: new TeX({ packages: AllPackages }), OutputJax: svgJax });

const DROP = /^data-(mml-node|c|mjx-texclass|latex|semantic.*)$/;

// Remove MathJax's bookkeeping attributes; lift the children of a <g> that has no attribute left; drop a
// <g> that holds nothing (the spaces of the equation: the next group carries its own position).
function tidy(node) {
  for (const child of [...adaptor.childNodes(node)]) {
    if (adaptor.kind(child) === "#text" || adaptor.kind(child) === "#comment") continue;
    for (const a of adaptor.allAttributes(child)) if (DROP.test(a.name)) adaptor.removeAttribute(child, a.name);
    tidy(child);
    if (adaptor.kind(child) !== "g") continue;
    if (adaptor.childNodes(child).length === 0) adaptor.remove(child);
    else if (adaptor.allAttributes(child).length === 0) {
      for (const g of [...adaptor.childNodes(child)]) adaptor.insert(g, child);
      adaptor.remove(child);
    }
  }
}

let input = "";
process.stdin.on("data", (c) => (input += c));
process.stdin.on("end", () => {
  const svg = {};
  for (const { id, tex } of JSON.parse(input)) {
    const node = doc.convert(tex, { display: true, em: 16, ex: 8, containerWidth: 1280 });
    const root = adaptor.firstChild(node);                    // the <svg> inside <mjx-container>
    if (adaptor.kind(root) !== "svg") throw new Error("calcsheet_tex: no SVG for " + id + ": " + tex);
    if (adaptor.innerHTML(node).includes("merror")) throw new Error("calcsheet_tex: TeX error in " + id + ": " + tex);
    tidy(root);
    svg[id] = adaptor.outerHTML(root);
  }
  let defs = adaptor.outerHTML(svgJax.fontCache.getCache());   // <defs>…</defs>, every glyph used above
  // short glyph ids, numbered in order of first use
  const ids = new Map();
  const short = (long) => { if (!ids.has(long)) ids.set(long, "csg" + ids.size.toString(36)); return ids.get(long); };
  for (const k of Object.keys(svg)) {
    svg[k] = svg[k]
      .replace(/ xlink:href="#(MJX-[^"]+)"/g, (_, l) => ` href="#${short(l)}"`)
      .replace(/ xmlns(:xlink)?="[^"]*"/g, "")
      .replace(/ focusable="false"/, "");
  }
  defs = defs.replace(/ id="(MJX-[^"]+)"/g, (m, l) => (ids.has(l) ? ` id="${ids.get(l)}"` : m));
  defs = '<svg class="cs-defs" width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">' + defs + "</svg>";
  process.stdout.write(JSON.stringify({ svg, defs }));
});
