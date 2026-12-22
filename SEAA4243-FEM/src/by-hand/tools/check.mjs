// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Checks one content file, and shows what it looks like.

   node tools/check.mjs content/ch02/ex-2-2.md                      parse it, compile every formula, check the figures
   node tools/check.mjs <file> --pages <dir>                        also compare its numbers with the book's page text
                                                                    (<dir>/pNNN.txt, NNN = PDF page = book page + 6)
   NODE_PATH=$(npm root -g) node tools/check.mjs <file> --shots <dir>
                                                                    also render it (Chromium, at the width of the real page) into
                                                                    <dir>/<name>-01.png, -02.png … and list the formulas
                                                                    that are wider than their column
   Exit code 1 when the file has an error. */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { loadBook, buildPage, ROOT } from './build.mjs';

const a = process.argv.slice(2);
const file = a.find((x) => !x.startsWith('--') && a[a.indexOf(x) - 1] !== '--shots' && a[a.indexOf(x) - 1] !== '--pages');
if (!file) { console.error('usage: node tools/check.mjs <content file> [--pages <dir>] [--shots <dir>]'); process.exit(2); }
const opt = (k) => (a.includes(k) ? a[a.indexOf(k) + 1] : null);
const rel = path.relative(ROOT, path.resolve(file)).split(path.sep).join('/');
const src = fs.readFileSync(path.resolve(file), 'utf8');
const { book, errs, warn } = loadBook({ only: [rel] });
warn.forEach((w) => console.log('warning: ' + w));
if (errs.length) { errs.forEach((e) => console.log('ERROR ' + e)); console.log(`\n${errs.length} error(s) in ${rel}`); process.exit(1); }

// ---------- what the file holds ----------
const c = book.chapters[0]; let routes = [], what = '';
if (c && c.examples.length) {
  const e = c.examples[0]; routes = [e.id];
  const steps = e.rows.filter((r) => r.type === 'step'); const asks = e.rows.reduce((s, r) => s + r.asks.length, 0); const notes = e.rows.reduce((s, r) => s + r.notes.length + r.refs.length, 0) + (e.problemNotes || []).length;
  what = `Example ${e.num}: ${steps.length} steps, ${notes} side notes, ${asks} ::ask values, figures ${e.figs.join(', ') || 'none'}`;
  for (const r of steps) if (!r.out.length) console.log(`warning: Step ${r.n} has no "::: out" block (the Output column of that row stays empty)`);
  if (!e.rows.some((r) => r.type === 'picture')) console.log('note: no "## Physical picture" section');
  if (!e.rows.some((r) => r.type === 'interp')) console.log('note: no "## Interpretation" section');
  if (!asks) console.log('warning: no ::ask line at all: Try-first mode has nothing to check');
} else if (c && c.short) { routes = [`ch-${c.n}-sq`]; what = `Chapter ${c.n}: ${c.short.items.length} short questions (${c.short.items.map((q) => q.letter).join(' ')})`; }
else if (c && c.practice) { routes = [`ch-${c.n}-pp`]; what = `Chapter ${c.n}: ${c.practice.items.length} practice problems, ${c.practice.items.reduce((s, q) => s + q.asks.length, 0)} ::ask values`; }
else if (c) { routes = [`ch-${c.n}`, `ch-${c.n}-know`, `ch-${c.n}-exam`, `ch-${c.n}-key`]; what = `Chapter ${c.n} text: intro, what you must know, how it is examined, key takeaways`; }
else if (book.formulas) { routes = ['formulas']; what = `Formula sheet: ${book.formulas.sections.length} sections`; }
else if (book.front) { routes = ['about']; what = `Front matter: ${book.front.sections.length} sections`; }
console.log('ok  ' + rel + '  ·  ' + what);

// ---------- numbers against the book ----------
const pagesDir = opt('--pages');
if (pagesDir) {
  const pd = src.match(/^pdfpages:\s*(.+)$/m), pl = pd || src.match(/^pages:\s*(.+)$/m), off = pd ? 0 : 6, list = [];
  if (pl) for (const part of pl[1].split(',')) { const m = part.trim().match(/^(\d+)\s*(?:[–-]\s*(\d+))?$/); if (m) for (let p = +m[1]; p <= +(m[2] || m[1]); p++) list.push(p + off); }
  if (!list.length) console.log('numbers: no usable "pages:" (book pages) or "pdfpages:" line in the front matter, so nothing to compare with');
  else {
    let txt = '';
    for (const p of list) { try { txt += fs.readFileSync(path.join(pagesDir, `p${String(p).padStart(3, '0')}.txt`), 'utf8') + '\n'; } catch (e) { console.log('numbers: no text for PDF page ' + p); } }
    const p0 = list[0], p1 = list[list.length - 1];
    const norm = (s) => s.replace(/[\u2212\u2013]/g, '-').replace(/(\d)[\u2009\u202f ](\d{3})(?!\d)/g, '$1$2');
    const toks = (s) => new Set((s.match(/\d+(?:\.\d+)?/g) || []).filter((x) => x.includes('.') || x.length >= 3));
    const bookT = toks(norm(txt)), bookRaw = toks(txt);
    const body = src.replace(/^---[\s\S]*?\n---/, '').replace(/\\[,;!]/g, '').replace(/\{,\}/g, '');
    const mine = toks(norm(body));
    const extra = [...mine].filter((x) => !bookT.has(x) && !bookRaw.has(x));
    const missing = [...bookT].filter((x) => x.includes('.') && !mine.has(x));
    console.log(`numbers: ${mine.size} distinct in the file, PDF pages ${p0}–${p1}`);
    if (extra.length) console.log(`numbers in the file that these book pages do NOT contain (check each: a typing slip, or a number from another page?): ${extra.join('  ')}`);
    else console.log('numbers: every number of the file occurs on these book pages');
    if (missing.length) console.log(`decimal numbers on these book pages that the file does not contain (other examples on the same pages are included; check the ones that belong to this item): ${missing.slice(0, 120).join('  ')}${missing.length > 120 ? ' …' : ''}`);
  }
}

// ---------- pictures ----------
const shots = opt('--shots');
if (shots) {
  const require = createRequire(import.meta.url);
  let chromium; try { ({ chromium } = require('playwright')); } catch (e) { console.log('shots: Playwright not found (run with NODE_PATH=$(npm root -g))'); process.exit(0); }
  fs.mkdirSync(shots, { recursive: true });
  const name = rel.replace(/^content\//, '').replace(/[\/.]/g, '_').replace(/_md$/, '');
  const html = path.join(path.resolve(shots), name + '.html'); fs.writeFileSync(html, buildPage(book));
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1014, height: 900 } }); const pg = await ctx.newPage();
  const perr = []; pg.on('pageerror', (e) => perr.push(e.message));
  await pg.addInitScript(() => { try { localStorage.setItem('seaa4243-prefs', JSON.stringify({ lang: 'en', theme: 'light', font: 1 })); } catch (e) {} });
  let k = 0; const files = [];
  for (const r of routes) {
    await pg.goto('file://' + html + '#' + r); await pg.waitForTimeout(500);
    await pg.evaluate(() => { document.querySelectorAll('.model, .ppans, .rate').forEach((x) => { x.hidden = false; }); document.querySelectorAll('.top, .toolbar, .foot, .panel, .prevnext, #rz-annotate, .rz-annotate, [id^="rzan"]').forEach((x) => { x.style.display = 'none'; }); document.getElementById('layout').classList.add('single'); });
    const info = await pg.evaluate(() => {
      const wide = []; document.querySelectorAll('#view d-m').forEach((el) => { if (el.scrollWidth > el.clientWidth + 2) wide.push(Math.round(el.scrollWidth - el.clientWidth) + ' px: ' + (el.querySelector('annotation') ? el.querySelector('annotation').textContent : '').replace(/\s+/g, ' ').slice(0, 90)); });
      const tb = []; document.querySelectorAll('#view .tblscroll').forEach((el) => { if (el.scrollWidth > el.clientWidth + 2) tb.push(Math.round(el.scrollWidth - el.clientWidth) + ' px'); });
      return { wide, tb, kerr: document.querySelectorAll('.katex-error').length, h: document.documentElement.scrollHeight };
    });
    if (info.kerr) console.log(`shots: ${info.kerr} formula(s) failed to typeset in the browser`);
    info.wide.forEach((w) => console.log('wide formula (wider than its column by ' + w + ' …) → break it over lines with aligned, or shorten the line'));
    info.tb.forEach((w) => console.log('wide table (wider than its column by ' + w + ')'));
    const H = info.h, step = 1500;
    for (let y = 0; y < H; y += step) { const f = path.join(shots, `${name}-${String(++k).padStart(2, '0')}.png`); await pg.screenshot({ path: f, fullPage: true, clip: { x: 0, y, width: 1014, height: Math.min(step, H - y) } }); files.push(f); }
  }
  perr.forEach((e) => console.log('shots: page error: ' + e));
  await b.close(); fs.unlinkSync(html);
  console.log('shots: ' + files.join('  '));
}
