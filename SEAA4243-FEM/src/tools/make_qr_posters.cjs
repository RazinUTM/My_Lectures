#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* QR posters to print: one A4 PDF per course, for the classroom door, the front of a workbook or a slide in
   UTM eLearning, where no screen shows the QR button of the pages.

   What: page 1 carries a large QR code of the course home; the next pages carry a grid of cards, one QR code per
   Unit or part page and per Explorer, with its title and address. The addresses are the public ones
   (https://razinutm.github.io/My_Lectures/...), the titles are read from the built pages, and the QR encoder is
   the one embedded in shared/rz-share.js (QR Code Generator for JavaScript, Kazuhiko Arase, MIT), so the posters
   and the QR button always agree.

   How to call it, from anywhere (writes <course>/qr/qr-poster.pdf in each of the four courses):
     NODE_PATH=$(npm root -g) node SEAA4243-FEM/src/tools/make_qr_posters.cjs
   Give course folders as arguments to make only those posters (node make_qr_posters.cjs SEAA4243-FEM).
   Needs Node with Playwright and its Chromium (the PDF is printed by the browser). Run it again when a page is
   added or renamed. */
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', '..', '..'), SITE = 'https://razinutm.github.io/My_Lectures/';

/* the QR encoder, taken from rz-share.js between its markers (one copy of the library in the repository) */
const share = fs.readFileSync(path.join(ROOT, 'SEAA4243-FEM/shared/rz-share.js'), 'utf8');
const lib = share.slice(share.indexOf('\n', share.indexOf('// ==QRCODE-GENERATOR-BEGIN==')) + 1, share.indexOf('// ==QRCODE-GENERATOR-END=='));
const qrcode = new Function(lib + '\nreturn qrcode;')();
function svg(text){
  const q = qrcode(0, 'M'); q.addData(text); q.make();
  const n = q.getModuleCount(), z = 4, s = n + 2 * z; let d = '';
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) d += `M${c + z} ${r + z}h1v1h-1z`;
  return `<svg viewBox="0 0 ${s} ${s}" shape-rendering="crispEdges"><rect width="${s}" height="${s}" fill="#fff"/><path d="${d}" fill="#000"/></svg>`;
}
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const titleOf = rel => { const m = /<title>([^<]*)<\/title>/.exec(fs.readFileSync(path.join(ROOT, rel), 'utf8')); return m ? m[1].trim() : rel; };
const pub = rel => SITE + rel.replace(/(^|\/)index\.html$/, '$1');
const dirs = (course, re) => fs.readdirSync(path.join(ROOT, course)).filter(d => re.test(d)).sort();

const COURSES = [
  { dir: 'SEAA4333-RCD2', code: 'SEAA 4333', name: 'Reinforced Concrete Design II', home: 'SEAA4333-RCD2/index.html', groups: [
    ['Units', '', dirs('SEAA4333-RCD2', /^\d\d-/).map(d => ({ rel: `SEAA4333-RCD2/${d}/index.html`, t: titleOf(`SEAA4333-RCD2/${d}/index.html`).replace(/^SEAA 4333 · /, '') }))],
    ['Explorers', '', ['staircase', 'frame', 'wind', 'column', 'foundation', 'retaining-wall'].map(n => ({ rel: `SEAA4333-RCD2/labs/${n}.html`, t: titleOf(`SEAA4333-RCD2/labs/${n}.html`).replace(/ · SEAA 4333$/, '') }))]] },
  { dir: 'SEAA4243-FEM', code: 'SEAA 4243', name: 'Finite Element Method', home: 'SEAA4243-FEM/index.html', groups: [
    ['Parts', 'Bahagian', [...dirs('SEAA4243-FEM', /^1d-\d\d-/), ...dirs('SEAA4243-FEM', /^\d\d-/)].map(d => ({ rel: `SEAA4243-FEM/${d}/index.html`, t: titleOf(`SEAA4243-FEM/${d}/index.html`).replace(/^SEAA 4243 · /, '') }))],
    ['Explorers', '', ['bar', 'shape', 'heat', 'cant', 'stress'].map(n => ({ rel: `SEAA4243-FEM/labs/${n}.html`, t: titleOf(`SEAA4243-FEM/labs/${n}.html`) }))]] },
  { dir: 'SEAA3012-CE-Lab-II', code: 'SEAA 3012', name: 'Civil Engineering Laboratory II', home: 'SEAA3012-CE-Lab-II/index.html', groups: [
    ['Lab S2 Influence Lines', '', [['', 'Lab S2 · the page'], ['#notes', 'Lab S2 · Notes'], ['#slides', 'Lab S2 · Slides'], ['#explorer', 'Lab S2 · Explorer'], ['#exercises', 'Lab S2 · Exercises'], ['#lab', 'Lab S2 · Lab data sheet']]
      .map(([h, t]) => ({ rel: 'SEAA3012-CE-Lab-II/S2-influence-lines/index.html', hash: h, t }))]] },
  { dir: 'Research-NURBS-Meshfree', code: 'Research primer', name: 'NURBS–meshfree research primer', home: 'Research-NURBS-Meshfree/index.html', groups: [
    ['Parts and Explorer', 'Bahagian dan Explorer', [{ rel: 'Research-NURBS-Meshfree/01-foundations/index.html', t: 'Part 1 · Foundations' }, { rel: 'Research-NURBS-Meshfree/labs/rk-bspline.html', t: 'B-spline and RK Explorer' }]]] },
];

const CSS = `@page{size:A4;margin:14mm}
*{box-sizing:border-box}body{margin:0;font-family:"IBM Plex Sans","Segoe UI",Roboto,"DejaVu Sans",Arial,sans-serif;color:#111}
.pg{height:264mm;overflow:hidden;display:flex;flex-direction:column;page-break-after:always;break-after:page}.pg:last-child{page-break-after:auto;break-after:auto}
.k{font:700 9.5pt/1.3 inherit;letter-spacing:.12em;text-transform:uppercase;color:#555;margin:0}
h1{font-size:26pt;line-height:1.15;margin:4mm 0 0}h2{font-size:16pt;margin:0 0 4mm}
.big{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4mm;text-align:center}
.big .qr{width:125mm;height:125mm}.big .u{font:500 11pt/1.3 "JetBrains Mono",ui-monospace,"DejaVu Sans Mono",monospace}
.note{font-size:10.5pt;line-height:1.45;color:#333;max-width:150mm;margin:2mm auto 0}.note i{color:#666}
.grid{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,minmax(0,1fr));gap:4mm}
.card{min-height:0;border:0.4mm solid #bbb;border-radius:3mm;padding:3mm;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2mm;text-align:center}
.card .qr{width:50mm;height:50mm}.card b{font-size:12pt;line-height:1.25}.card .u{font:9pt/1.3 "JetBrains Mono",ui-monospace,"DejaVu Sans Mono",monospace;color:#444;overflow-wrap:anywhere}
.qr svg{display:block;width:100%;height:100%}
.ft{display:flex;justify-content:space-between;gap:6mm;font-size:8pt;color:#666;border-top:0.3mm solid #ccc;padding-top:2mm;margin-top:4mm}`;

function poster(c){
  const foot = (n, m) => `<div class="ft"><span>© 2026 Ahmad Razin Zainal Abidin, co-authors and Universiti Teknologi Malaysia (Faculty of Civil Engineering). CC BY-NC-SA 4.0.</span><span>${esc(c.code)} · ${n}/${m}</span></div>`;
  const pages = [];                    // each group starts on a page of its own, six cards to a page
  c.groups.forEach(([g, gms, items]) => { const cs = items.map(it => ({ url: pub(it.rel) + (it.hash || ''), t: it.t })); for (let i = 0; i < cs.length; i += 6) pages.push({ head: g + (gms ? ' · ' + gms : ''), cards: cs.slice(i, i + 6) }); });
  const cards = pages.flatMap(x => x.cards);
  const m = pages.length + 1, home = pub(c.home);
  let html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>${esc(c.code)} · QR poster</title><style>${CSS}</style></head><body>`;
  html += `<section class="pg"><p class="k">Scan to open on your phone · Imbas untuk membuka di telefon</p><h1>${esc(/^SEAA/.test(c.code) ? c.code + ' ' + c.name : c.name)}</h1>
    <div class="big"><div class="qr">${svg(home)}</div><div class="u">${esc(home)}</div>
    <p class="note">Notes, slides, worked examples, exercises and the Explorers, in English and Bahasa Melayu. Every page also has a QR button at the top right that shows that page on the screen.<br><i>Nota, slaid, contoh, latihan dan Explorer, dalam Bahasa Melayu dan English. Setiap halaman juga ada butang QR di kanan atas yang memaparkan halaman itu pada skrin.</i></p></div>${foot(1, m)}</section>`;
  pages.forEach((pg, i) => {
    html += `<section class="pg"><h2>${esc(c.code)} · ${esc(pg.head)}</h2><div class="grid">` +
      pg.cards.map(x => `<div class="card"><div class="qr">${svg(x.url)}</div><b>${esc(x.t)}</b><span class="u">${esc(x.url)}</span></div>`).join('') +
      `</div>${foot(i + 2, m)}</section>`;
  });
  return { html: html + '</body></html>', cards: cards.length, pages: m };
}

(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const only = process.argv.slice(2);              // optional: course folders to make, e.g. SEAA4243-FEM (default: all four)
  for (const c of COURSES.filter(c => !only.length || only.includes(c.dir))){
    const { html, cards, pages } = poster(c), out = path.join(ROOT, c.dir, 'qr', 'qr-poster.pdf');
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.setContent(html, { waitUntil: 'load' });
    await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
    console.log(`${path.relative(ROOT, out)}: ${pages} pages, the course home and ${cards} cards`);
  }
  await b.close();
})();
