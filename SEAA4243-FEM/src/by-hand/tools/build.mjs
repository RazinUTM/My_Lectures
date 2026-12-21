// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Builds SEAA4243-FEM/by-hand/index.html: one self-contained page (content, figures, KaTeX and its fonts inlined).

   node tools/build.mjs                    the whole book → ../../by-hand/index.html (stops on any error)
   node tools/build.mjs --draft            the same, but chapters or files that are still missing are tolerated
   node tools/build.mjs --only content/ch02/ex-2-2.md [more files] --out /tmp/x.html
                                           a page with these files only (used by tools/check.mjs for previews)
   node tools/build.mjs --check            validate only, write nothing

   Validation: every file parses (tools/mdparse.mjs), every formula compiles with KaTeX (throwOnError), every
   ::figure and "Figure n.m" names an extracted figure, every cross-reference and every id of content/types.json
   leads to an item that exists. */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { parseFile, inline, texOf, allHtml, ContentError } from './mdparse.mjs';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(HERE, '..');
const katex = require(path.join(ROOT, 'vendor/katex/katex.min.js'));
export const MACROS = JSON.parse(fs.readFileSync(path.join(ROOT, 'app/macros.json'), 'utf8'));
const rd = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');

export const TITLES = ['Fundamentals', 'Bar Element', 'Beam Element', 'Plane Truss', 'Plane Frame', 'Buckling of Beams and Columns',
  'Free Vibration of Bars, Beams and Frames', 'Two-Dimensional Heat Transfer', 'Plane Stress', 'Accuracy, Checks and Mixed Problems'];
export const COUNTS = { ex: [7, 7, 7, 7, 7, 7, 6, 7, 7, 6], pp: [6, 6, 7, 6, 6, 6, 6, 6, 6, 9] };

// ---------- validation of one parsed object ----------
export function checkTex(obj, name) {
  const errs = [];
  for (const { tex, display } of texOf(allHtml(obj))) {
    try { katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: 'ignore', macros: { ...MACROS } }); }
    catch (e) { errs.push(`${name}: KaTeX cannot typeset ${display ? '$$' : '$'}${tex.length > 160 ? tex.slice(0, 160) + ' …' : tex}${display ? '$$' : '$'} → ${String(e.message).replace(/^KaTeX parse error: /, '')}`); }
  }
  return errs;
}
export function figRefs(obj) {
  const h = allHtml(obj), out = new Set(); let m;
  const re = /data-fig(?:ref)?="(\d+\.\d+|S\d+[a-z]?)"/g; while ((m = re.exec(h))) out.add(m[1]);
  return [...out];
}
export function linkRefs(obj) {
  const h = allHtml(obj), out = new Set(); let m;
  const re = /href="#((?:ex|pp)-\d+-\d+)"/g; while ((m = re.exec(h))) out.add(m[1]);
  return [...out];
}

// ---------- figures ----------
export function loadFigs() {
  const list = JSON.parse(rd('figs/figs.json'));
  let caps = {}; try { caps = JSON.parse(rd('figs/captions.json')); } catch (e) { /* optional */ }
  const figs = {}, glyph = new Map(); let gN = 0, glyphs = '';
  for (const f of list) {
    let svg = rd(`figs/fig-${f.num.replace('.', '-')}.svg`).replace(/<\?xml[^>]*>\s*/, '').replace(/\s+xmlns:xlink="[^"]*"/, ' xmlns:xlink="http://www.w3.org/1999/xlink"');
    // glyph outlines repeat in every figure: keep one copy of each for the whole page
    const map = {};
    svg = svg.replace(/<path id="(f[0-9A-Za-z]+(?:_\d+)?_font_[^"]+)" d="([^"]+)"\/>/g, (all, id, d) => {
      let g = glyph.get(d); if (!g) { g = 'gl' + (gN++).toString(36); glyph.set(d, g); glyphs += `<path id="${g}" d="${d}"/>`; }
      map[id] = g; return '';
    });
    svg = svg.replace(/(xlink:href|href)="#(f[0-9A-Za-z]+(?:_\d+)?_font_[^"]+)"/g, (all, a, id) => (map[id] ? `${a}="#${map[id]}"` : all));
    let caption;
    try { caption = inline(caps[f.num] || f.caption); } catch (e) { throw new Error(`figs/captions.json, figure ${f.num}: ${e.message}`); }
    figs[f.num] = { caption, w: f.w, h: f.h, svg };
  }
  return { figs, glyphs };
}

// ---------- content ----------
function parse(rel) {
  try { return parseFile(rd(rel), rel); }
  catch (e) { if (e instanceof ContentError) throw new Error(`${rel}: ${e.message}`); throw e; }
}
const blurbOf = (fmSummary, html) => fmSummary || '';

export function loadBook({ only = null, draft = false } = {}) {
  const errs = [], warn = [];
  const want = (rel) => !only || only.includes(rel);
  const has = (rel) => fs.existsSync(path.join(ROOT, rel)) && want(rel);
  const get = (rel, required) => {
    if (!has(rel)) { if (required && !draft && !only) errs.push(`${rel}: missing`); return null; }
    try { const o = parse(rel); errs.push(...checkTex(o, rel)); return o; } catch (e) { errs.push(e.message); return null; }
  };
  const chapters = [];
  for (let n = 1; n <= 10; n++) {
    const dir = `content/ch${String(n).padStart(2, '0')}`;
    const ch = get(`${dir}/ch.md`, true);
    const c = { n, title: ch ? ch.title : inline(TITLES[n - 1]), intro: '', know: '', exam: '', key: '', examples: [], short: null, practice: null };
    if (ch) { if (ch.ch !== n) errs.push(`${dir}/ch.md: chapter is ${ch.ch}, expected ${n}`); [c.intro, c.know, c.exam, c.key] = ch.sections.map((s) => s.html); }
    for (let k = 1; k <= COUNTS.ex[n - 1]; k++) {
      const rel = `${dir}/ex-${n}-${k}.md`, e = get(rel, true);
      if (!e) continue;
      if (e.num !== `${n}.${k}`) errs.push(`${rel}: number is ${e.num}, expected ${n}.${k}`);
      const fm = rd(rel).match(/^summary:\s*(.+)$/m); e.blurb = fm ? fm[1].trim() : '';
      if (!e.blurb) warn.push(`${rel}: no "summary:" line in the front matter`);
      c.examples.push(e);
    }
    const sq = get(`${dir}/sq.md`, true); if (sq) c.short = { intro: sq.intro, items: sq.items };
    const pp = get(`${dir}/pp.md`, true);
    if (pp) {
      c.practice = { intro: pp.intro, items: pp.items };
      if (!only && pp.items.length !== COUNTS.pp[n - 1]) errs.push(`${dir}/pp.md: ${pp.items.length} practice problems, expected ${COUNTS.pp[n - 1]}`);
      pp.items.forEach((q, i) => { if (q.num !== `${n}.${i + 1}`) errs.push(`${dir}/pp.md: item ${i + 1} is numbered ${q.num}`); if (!q.asks.length) warn.push(`${dir}/pp.md: Practice Problem ${q.num} has no ::ask line`); });
    }
    if (only && !ch && !c.examples.length && !c.short && !c.practice) continue;
    chapters.push(c);
  }
  const front = get('content/front.md', true), formulas = get('content/formulas.md', true);
  if (formulas) formulas.sections.forEach((s) => { const m = s.raw.match(/\(Chapters?\s+(\d+)/); s.ch = m ? +m[1] : 0; });
  // Appendix B: each entry "2.2" or "10.1(c)" becomes a link; ids are what the overview filters by
  let types = [];
  if (fs.existsSync(path.join(ROOT, 'content/types.json'))) {
    const cell = (list, pre, ids) => list.map((x) => {
      if (typeof x !== 'string') return `<a href="${x.href}">${inline(x.text)}</a>`;
      const m = x.match(/^(\d+)\.(\d+)(.*)$/); if (!m) throw new Error('content/types.json: cannot read "' + x + '"');
      const id = `${pre}-${m[1]}-${m[2]}`; if (!ids.includes(id)) ids.push(id);
      return `<a href="#${id}">${m[1]}.${m[2]}</a>${m[3] ? inline(m[3]) : ''}`;
    }).join(', ');
    types = JSON.parse(rd('content/types.json')).map((g) => ({ group: g.group, items: g.items.map((it) => { const ids = []; const ex = cell(it.ex, 'ex', ids), pp = cell(it.pp, 'pp', ids); return { type: inline(it.type), plain: it.type.replace(/\$[^$]*\$/g, (m) => m.slice(1, -1).replace(/[\\{}^_]/g, '')), ids, ex: ex || '–', pp: (pp || '–') + (it.ppNote ? ' ' + inline(it.ppNote) : '') }; }) }));
  } else if (!draft && !only) errs.push('content/types.json: missing');

  // references
  const { figs, glyphs } = loadFigs();
  const ids = new Set(); chapters.forEach((c) => { c.examples.forEach((e) => ids.add(e.id)); (c.practice ? c.practice.items : []).forEach((q) => ids.add(q.id)); });
  const all = { chapters, front, formulas };
  for (const f of figRefs(all)) if (!figs[f]) errs.push(`a figure reference names Figure ${f}, which is not among the extracted figures`);
  if (!only) {
    if (!draft) for (const id of linkRefs(all)) if (!ids.has(id)) errs.push(`a cross-reference leads to #${id}, which does not exist`);
    for (const g of types) for (const it of g.items) for (const id of it.ids) if (!draft && !ids.has(id)) errs.push(`content/types.json: "${it.type}" lists ${id}, which does not exist`);
    // every figure of the book should be shown somewhere
    const used = new Set(figRefs(all)); const unused = Object.keys(figs).filter((f) => !used.has(f));
    if (unused.length) (draft ? warn : errs).push(`figures never shown with ::figure or cited: ${unused.join(', ')}`);
  }
  const usedFigs = {}; const keep = only ? new Set(figRefs(all)) : null;
  for (const k of Object.keys(figs)) if (!keep || keep.has(k)) usedFigs[k] = figs[k];
  const book = { meta: { draft: 'Draft v12, 11 October 2026', version: '1.0' }, macros: MACROS, chapters,
    front: front ? { sections: front.sections.map((s) => ({ title: s.title, html: s.html })) } : null,
    formulas: formulas ? { sections: formulas.sections.map((s) => ({ title: s.title, raw: s.raw, html: s.html, ch: s.ch })) } : null,
    types, figs: usedFigs, glyphs };
  return { book, errs, warn };
}

// ---------- the page ----------
export function buildPage(book) {
  let css = rd('vendor/katex/katex.min.css');
  // only the woff2 fonts, inlined
  css = css.replace(/src:url\(fonts\/([\w-]+\.woff2)\) format\("woff2"\)(?:,url\([^)]*\) format\("[^"]*"\))*/g, (all, f) =>
    `src:url(data:font/woff2;base64,${fs.readFileSync(path.join(ROOT, 'vendor/katex/fonts', f)).toString('base64')}) format("woff2")`);
  if (/url\(fonts\//.test(css)) throw new Error('KaTeX CSS still refers to font files');
  const safe = (js) => js.replace(/<\/(script)/gi, '<\\/$1');
  const json = JSON.stringify(book).replace(/</g, '\\u003c').replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');
  const shared = path.resolve(ROOT, '../../shared');
  const parts = {
    KATEX_CSS: css, APP_CSS: rd('app/app.css'), KATEX_JS: safe(rd('vendor/katex/katex.min.js')), BOOK_JSON: json, APP_JS: safe(rd('app/app.js')),
    SHARE_JS: safe(fs.readFileSync(path.join(shared, 'rz-share.js'), 'utf8')), ANNOTATE_JS: safe(fs.readFileSync(path.join(shared, 'annotate.js'), 'utf8')),
  };
  let html = rd('app/shell.html');
  for (const [k, v] of Object.entries(parts)) {
    const mark = `/*${k}*/`; if (!html.includes(mark)) throw new Error('shell.html has no ' + mark);
    html = html.split(mark).join('\u0000' + k + '\u0000');
  }
  return html.replace(/\u0000(\w+)\u0000/g, (all, k) => parts[k]);
}

// ---------- command line ----------
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2); const flag = (f) => a.includes(f);
  const io = a.indexOf('--out'); const out = io >= 0 ? path.resolve(a[io + 1]) : path.resolve(ROOT, '../../by-hand/index.html');
  const oi = a.indexOf('--only'); let only = null;
  if (oi >= 0) { only = []; for (let i = oi + 1; i < a.length && !a[i].startsWith('--'); i++) only.push(path.relative(ROOT, path.resolve(a[i])).split(path.sep).join('/')); }
  const { book, errs, warn } = loadBook({ only, draft: flag('--draft') });
  warn.forEach((w) => console.error('warning: ' + w));
  if (errs.length) { errs.forEach((e) => console.error('ERROR ' + e)); console.error(`${errs.length} error(s)`); if (!flag('--force')) process.exit(1); }
  if (!flag('--check')) {
    const html = buildPage(book); fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, html);
    const n = book.chapters.reduce((s, c) => s + c.examples.length, 0);
    console.log(`${path.relative(process.cwd(), out)}: ${(html.length / 1e6).toFixed(2)} MB · ${book.chapters.length} chapters · ${n} examples · ${Object.keys(book.figs).length} figures`);
  } else console.log('ok');
}
