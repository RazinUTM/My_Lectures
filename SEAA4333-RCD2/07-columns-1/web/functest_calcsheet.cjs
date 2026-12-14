#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the calc sheets of the Unit 7 Examples view (shared/calcsheet.py, shared/calcsheet.css,
   web/src/examples_calc.py): Worked Example 7.1 and Faded Example 7.2 as Ref | Calculations | Output.

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_calcsheet.cjs http://localhost:8765 [folder for screenshots]
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks, and against what:
   - the shape of each sheet: header, given data, 8 and 6 numbered parts (the steps of Workbook 7.5 and 7.6),
     35 and 33 calculations numbered n.1, n.2, …; every equation drawn, every glyph it points to present;
     a "where" value cites only the given data or an earlier step;
   - the numbers. Every boxed result is read from the page as printed and compared with the Column Lab's own
     function (axisCalc, labs/column.html), which was written and tested separately: clear heights, I, K, k,
     l0, i, lambda, fcd, n, the imperfection moment, r_m, C and lambda_lim, about both axes; the verdicts
     with the Lab's; and the key values with those recorded for the Unit on 14 Nov 2026;
   - the page around it: the steps appear one part at a time, the last one completes the example and counts
     toward progress, the state survives a reload, "Hide the steps again" hides them;
   - Bahasa Melayu (no English left visible in a sheet), the dark theme, printing (all parts shown);
   - a phone (390 px): one column, no sideways scroll, also at the largest text size; an equation wider than
     the sheet scrolls inside its own box;
   - the tutor files carry every step with its LaTeX, and no build token is left in the page. */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '';
const PAGE = BASE + '/SEAA4333-RCD2/07-columns-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/column.html';
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const group = name => console.log('· ' + name);

async function open(browser, opt = {}){
  const phone = (opt.vp || {}).width < 700;
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, isMobile: phone, hasTouch: phone });
  if (opt.prefs) await ctx.addInitScript(p => { try { if (!localStorage.getItem('seaa4333-prefs')) localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs);
  const page = await ctx.newPage(), errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  await page.goto(PAGE + '#examples-x1'); await page.waitForSelector('#x1-cs');
  await page.evaluate(() => { if (window.RZSubtabs) window.RZSubtabs.show('examples', 'all'); });   // both sheets on screen (sub-tabs show one example at a time)
  return { ctx, page, errs };
}
const showAll = page => page.evaluate(() => document.querySelectorAll('#v-examples .xbar .btn.ghost').forEach(b => b.click()));

// a printed number: "75\,000" -> 75000 ± 0.5; "0.5625 \times 10^{9}" -> 5.625e8 ± 0.5e5
function printed(tex){
  const m = /^(-?[\d\\,]+(?:\.(\d+))?)(?: \\times 10\^\{(-?\d+)\})?$/.exec(tex.trim());
  if (!m) return null;
  const exp = m[3] ? +m[3] : 0, dec = m[2] ? m[2].length : 0;
  return { v: parseFloat(m[1].replace(/\\,/g, '')) * Math.pow(10, exp), tol: 0.5 * Math.pow(10, exp - dec) * 1.0001 };
}

// the given data of the two examples, as the Column Lab takes them (spans in metres)
const CASES = {
  x1: { inp: { brace: 'braced', base: 'same', b: 250, h: 300, H: 6000, N: 1200, fck: 30, zb: 250, zh: 600, zL1: 6, zL2: 0, yb: 250, yh: 600, yL1: 4.5, yL2: 4.5,
               Mzt: 60, Mzb: 35, Myt: 1, Myb: 0, cz: 'double', cy: 'double' },
        parts: 8, steps: 35, recorded: { 'l_{0,z}': 3191, 'l_{0,y}': 3191, '\\lambda_z': 36.8, '\\lambda_y': 44.2, '\\lambda_{lim,z}': 36.2, '\\lambda_{lim,y}': 11.1, n: 0.941, 'C_z': 2.283, 'C_y': 0.7 },
        slender: { z: true, y: true } },
  x2: { inp: { brace: 'unbraced', base: 'fixed', b: 300, h: 400, H: 3500, N: 1600, fck: 30, zb: 250, zh: 500, zL1: 6, zL2: 6, yb: 250, yh: 450, yL1: 5, yL2: 5,
               Mzt: 85, Mzb: 70, Myt: 30, Myb: 25, cz: 'double', cy: 'double' },
        parts: 6, steps: 33, recorded: { 'l_{0,z}': 4042, 'l_{0,y}': 3930, '\\lambda_z': 35.0, '\\lambda_y': 45.4, '\\lambda_{lim}': 12.2, n: 0.784, 'k_{2,z}': 0.3072, 'k_{2,y}': 0.1943, C: 0.7 },
        slender: { z: true, y: true } },
};
// symbol of a step -> the Lab's value (r: axisCalc about z and y)
function labValue(sym, r){
  const ax = (/[,_]\{?([zy])\}?$/.exec(sym) || /_\{[^}]*,([zy])\}$/.exec(sym) || [])[1], q = ax ? r[ax] : r.z;
  const base = sym.replace(/,([zy])\}$/, '}').replace(/_([zy])$/, '').replace(/_\{([zy])\}$/, '');
  switch (base){
    case 'l': return q.l;
    case 'A_c': return q.A;
    case 'I': return q.I;
    case 'K_{c}': return q.Kc;
    case 'I_{b}': return q.Ib;
    case 'K_{b}': return q.Ib / (q.spans[0] * 1000);
    case '\\textstyle\\sum K_{b}': return q.SKb;
    case 'k': case 'k_{2}': return q.kraw;
    case 'l_{0}': return q.l0;
    case 'i': return q.i;
    case '\\lambda': return q.lam;
    case 'f_{cd}': return q.fcd;
    case 'n': return q.n;
    case 'e_i': return q.l0 / 400;
    case 'N_{Ed}\\,e_i': return q.Mi;
    case 'r_{m}': return q.rm;
    case 'C': return q.C;
    case '\\lambda_{lim}': return q.lim;
  }
  return undefined;
}

(async () => {
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});

  // ------------------------------------------------------------------ desktop, English: shape and numbers
  let { ctx, page, errs } = await open(browser, { prefs: { lang: 'en', theme: 'light' } });
  group('the steps are hidden at first; the given data is not');
  for (const id of ['x1', 'x2']){
    const st = await page.evaluate(id => { const cs = document.getElementById(id + '-cs'), bar = cs.querySelector('.xbar');
      return { hidden: [...cs.querySelectorAll('.xstep')].every(s => s.hidden), given: cs.querySelectorAll('.cs-given .cs-g').length,
               givenShown: cs.querySelector('.cs-given').offsetHeight > 100, btn: bar ? bar.querySelector('.btn').textContent : '', after: document.querySelector('#' + id + ' .xafter').hidden }; }, id);
    ok(st.hidden && st.after, id + ': all parts and the answer hidden');
    ok(st.given >= 20 && st.givenShown, id + ': given data shown (' + st.given + ' rows)');
    ok(new RegExp('Show step 1 of ' + CASES[id].parts).test(st.btn), id + ': button reads "' + st.btn + '"');
  }

  group('one part per click; the last completes the example');
  const badge = () => page.evaluate(() => (document.querySelector('#t-examples .badge, [data-tab="examples"] .badge, #t-examples') || {}).textContent || '');
  const before = await badge();
  for (let k = 1; k <= CASES.x1.parts; k++){
    await page.click('#x1-cs .xbar .btn:not(.ghost)');
    await page.waitForTimeout(450);
    const st = await page.evaluate(k => { const cs = document.getElementById('x1-cs'), parts = [...cs.querySelectorAll('.xstep')], p = parts[k - 1], r = p.querySelector('h4').getBoundingClientRect();
      return { shown: parts.filter(s => !s.hidden).length, top: r.top, bottom: r.bottom, vh: innerHeight }; }, k);
    ok(st.shown === k, 'click ' + k + ' shows ' + st.shown + ' parts');
    ok(st.top >= 0 && st.bottom <= st.vh, 'part ' + k + ': its heading is on screen after the click (top ' + Math.round(st.top) + ')');
  }
  ok(await page.evaluate(() => !document.querySelector('#x1 .xafter').hidden && document.getElementById('x1').classList.contains('isread')), 'x1: answer shown and example marked done');
  ok((await badge()) !== before, 'the Examples badge moved (' + before.trim() + ' -> ' + (await badge()).trim() + ')');
  await page.reload(); await page.waitForSelector('#x1-cs');
  ok(await page.evaluate(() => [...document.querySelectorAll('#x1-cs .xstep')].every(s => !s.hidden)), 'x1 still open after a reload');
  await page.click('#x1-cs .xbar .linkbtn');
  ok(await page.evaluate(() => [...document.querySelectorAll('#x1-cs .xstep')].every(s => s.hidden)), '"Hide the steps again" hides them');
  await showAll(page);

  group('shape of the sheets');
  for (const id of ['x1', 'x2']){
    const sh = await page.evaluate(id => {
      const cs = document.getElementById(id + '-cs'), rows = [...cs.querySelectorAll('.cs-row')], defs = new Set([...document.querySelectorAll('.cs-defs [id]')].map(e => e.id));
      const nos = rows.map(r => r.querySelector('.cs-no').textContent), ids = rows.map(r => r.id);
      const bad = [], order = {}; nos.forEach((n, i) => order[n] = i);
      rows.forEach((r, i) => r.querySelectorAll('.cs-chip small .en').forEach(s => { const m = /^step (\d+\.\d+)$/.exec(s.textContent); if (m && !(order[m[1]] < i)) bad.push(nos[i] + ' cites ' + m[1]); }));
      const uses = [...cs.querySelectorAll('svg use')], lost = uses.filter(u => !defs.has((u.getAttribute('href') || '').slice(1))).length;
      const flat = [...cs.querySelectorAll('.eqwrap > svg')].filter(s => s.getBoundingClientRect().width < 8 || s.getBoundingClientRect().height < 8).length;
      const head = cs.querySelector('.cs-head'), row = rows[0];
      return { parts: cs.querySelectorAll('.xstep').length, rows: rows.length, nos, uniq: new Set(ids).size === ids.length, bad, uses: uses.length, lost, flat,
               cols: getComputedStyle(row).gridTemplateColumns.split(' ').length, headShown: head.offsetHeight > 0, w: cs.getBoundingClientRect().width,
               tokens: (cs.innerHTML.match(/@@/g) || []).length };
    }, id);
    ok(sh.parts === CASES[id].parts && sh.rows === CASES[id].steps, id + ': ' + sh.parts + ' parts, ' + sh.rows + ' calculations');
    let seq = true, part = 0, k = 0; for (const n of sh.nos){ const [a, b] = n.split('.').map(Number); if (a !== part){ seq = seq && a === part + 1 && b === 1; part = a; k = 1; } else { k++; seq = seq && b === k; } }
    ok(seq && sh.uniq, id + ': numbered n.1, n.2, … in order, ids unique');
    ok(sh.bad.length === 0, id + ': "where" cites only earlier steps ' + sh.bad.join('; '));
    ok(sh.uses > 500 && sh.lost === 0 && sh.flat === 0, id + ': ' + sh.uses + ' glyphs, ' + sh.lost + ' without outline, ' + sh.flat + ' equations not drawn');
    ok(sh.w >= 660 ? (sh.cols === 3 && sh.headShown) : true, id + ': three columns with a header at ' + Math.round(sh.w) + ' px');
    ok(sh.tokens === 0, id + ': no build token left');
  }

  group('every boxed result against the Column Lab (axisCalc)');
  const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof axisCalc === 'function');
  for (const id of ['x1', 'x2']){
    const r = await lab.evaluate(inp => ({ z: axisCalc(inp, 'z'), y: axisCalc(inp, 'y') }), CASES[id].inp);
    const rows = await page.evaluate(id => [...document.querySelectorAll('#' + id + '-cs .cs-row')].map(row => {
      const w = row.querySelector('.cs-eq .eqwrap'), tex = w ? w.getAttribute('data-tex') : '', v = row.querySelector('.cs-verdict .en, .cs-verdict');
      return { no: row.querySelector('.cs-no').textContent, tex, verdict: v ? v.textContent : '' }; }), id);
    let n = 0, seen = {};
    for (const row of rows){
      const m = /^\\begin\{aligned\}(.*?) &= .*\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}/.exec(row.tex);
      if (!m) continue;
      const sym = m[1], p = printed(m[2]), want = labValue(sym, r);
      ok(p !== null, id + ' ' + row.no + ': the result "' + m[2] + '" reads as a number');
      ok(want !== undefined, id + ' ' + row.no + ': the Lab has a value for ' + sym);
      if (p === null || want === undefined) continue;
      ok(Math.abs(p.v - want) <= p.tol, id + ' ' + row.no + ' ' + sym + ': sheet ' + p.v + ', Lab ' + want);
      seen[sym] = p.v; n++;
    }
    ok(n >= 24, id + ': ' + n + ' results compared');
    for (const [sym, v] of Object.entries(CASES[id].recorded)) ok(seen[sym] !== undefined && Math.abs(seen[sym] - v) < 1e-9, id + ' ' + sym + ': ' + seen[sym] + ', recorded ' + v);
    const vz = rows.filter(x => /^(Slender|Non-slender)$/.test(x.verdict)).map(x => x.verdict);
    ok(vz.length === 2 && (vz[0] === 'Slender') === r.z.slender && (vz[1] === 'Slender') === r.y.slender && r.z.slender === CASES[id].slender.z && r.y.slender === CASES[id].slender.y,
       id + ': verdicts ' + vz.join(', ') + ' (Lab: ' + r.z.slender + ', ' + r.y.slender + ')');
    const sum = await page.evaluate(id => [...document.querySelectorAll('#' + id + '-cs .cs-sum tr')].map(tr => [...tr.cells].map(c => (c.querySelector('.en') || c).textContent.trim())), id);
    ok(sum.filter(t => /^Verdict/.test(t[1]) && t[2] === 'Slender').length === 2, id + ': the summary gives both verdicts');
  }
  await lab.close();
  if (SHOTS){ await page.evaluate(() => document.getElementById('x1').scrollIntoView()); await page.screenshot({ path: path.join(SHOTS, 'calcsheet-desktop.png') }); }

  group('printing shows every part');
  await page.click('#x2-cs .xbar .linkbtn');
  await page.emulateMedia({ media: 'print' });
  ok(await page.evaluate(() => [...document.querySelectorAll('#x2-cs .xstep')].every(s => s.offsetHeight > 0) && getComputedStyle(document.querySelector('#x2-cs .xbar')).display === 'none'), 'x2: parts shown and the button bar hidden in print');
  await page.emulateMedia({ media: 'screen' });
  ok(errs.length === 0, 'no page errors (desktop): ' + errs.join(' | '));
  await ctx.close();

  // ------------------------------------------------------------------ Bahasa Melayu, dark
  ({ ctx, page, errs } = await open(browser, { prefs: { lang: 'ms', theme: 'dark' } }));
  group('Bahasa Melayu and the dark theme');
  await showAll(page);
  const ms = await page.evaluate(() => { const cs = document.getElementById('x1-cs');
    const en = [...cs.querySelectorAll('.en')].filter(e => e.offsetParent !== null).length, msn = [...cs.querySelectorAll('.ms')].filter(e => e.offsetParent !== null).length;
    const lum = c => { const m = c.match(/[\d.]+/g).map(Number); return (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255; };
    return { en, msn, h: cs.querySelector('.cs-given h4').textContent, chip: (cs.querySelector('.xstep .cs-chip small') || {}).innerText || '',
             ink: lum(getComputedStyle(cs.querySelector('.eqwrap svg')).color), ground: lum(getComputedStyle(cs).backgroundColor) }; });
  ok(ms.en === 0 && ms.msn > 150, 'x1: no English span visible, ' + ms.msn + ' Malay spans shown');
  ok(/Data yang diberi/i.test(ms.h) && /diberi|langkah/.test(ms.chip), 'heading "' + ms.h.trim() + '", chip "' + ms.chip + '"');
  ok(ms.ink > 0.7 && ms.ground < 0.2, 'dark theme: light ink (' + ms.ink.toFixed(2) + ') on a dark ground (' + ms.ground.toFixed(2) + ')');
  ok(errs.length === 0, 'no page errors (BM): ' + errs.join(' | '));
  await ctx.close();

  // ------------------------------------------------------------------ phone
  for (const font of [1, 1.3]){
    ({ ctx, page, errs } = await open(browser, { vp: { width: 390, height: 844 }, prefs: { lang: 'en', theme: 'light', font } }));
    group('phone, 390 px, text size ' + Math.round(font * 100) + '%');
    await showAll(page);
    const ph = await page.evaluate(() => { const de = document.documentElement, out = { sw: de.scrollWidth, cw: de.clientWidth, wide: 0, scroll: 0, over: 0, cols: [] };
      for (const cs of document.querySelectorAll('.cs')){
        const w = cs.getBoundingClientRect();
        out.cols.push(getComputedStyle(cs.querySelector('.cs-row')).display, getComputedStyle(cs.querySelector('.cs-head')).display);
        cs.querySelectorAll('.eqwrap').forEach(e => { const r = e.getBoundingClientRect(); if (r.right > w.right + 1) out.wide++; if (e.scrollWidth > e.clientWidth + 1) out.scroll++; });
        cs.querySelectorAll('.cs-chip, .cs-box, .cs-g, .cs-sum').forEach(e => { if (e.getBoundingClientRect().right > w.right + 1) out.over++; });
      }
      return out; });
    ok(ph.sw <= ph.cw, 'no sideways scroll of the page (' + ph.sw + ' against ' + ph.cw + ')');
    ok(ph.cols.every((c, i) => i % 2 ? c === 'none' : c === 'block'), 'one column, no header row');
    ok(ph.wide === 0 && ph.over === 0, 'nothing sticks out of a sheet (' + ph.wide + ' equations, ' + ph.over + ' other boxes); ' + ph.scroll + ' equations scroll inside their box');
    if (SHOTS && font === 1){ await page.evaluate(() => document.getElementById('x1-2-1').scrollIntoView()); await page.screenshot({ path: path.join(SHOTS, 'calcsheet-phone.png') }); }
    ok(errs.length === 0, 'no page errors (phone): ' + errs.join(' | '));
    await ctx.close();
  }
  await browser.close();

  // ------------------------------------------------------------------ the files beside the page
  group('tutor files and the built page');
  const topic = path.join(__dirname, '..');
  const blocks = JSON.parse(fs.readFileSync(path.join(topic, 'tutor', 'blocks-u7.json'), 'utf8')).blocks;
  for (const [id, last] of [['x1', '8.3'], ['x2', '6.6']]){
    const t = (blocks.find(b => b.id === 'examples-' + id) || { text: '' }).text;
    ok(t.includes('EQUATION ' + last + ':') && t.includes('\\boxed{') && !t.includes('@@'), id + ': the tutor text has the steps with their LaTeX');
  }
  const html = fs.readFileSync(path.join(topic, 'index.html'), 'utf8');
  ok(!/@@(EQ|SVG|NO):?/.test(html) && !html.includes('cs-slot'), 'no token or empty slot left in index.html');
  ok((html.match(/class="cs-defs"/g) || []).length === 1, 'the glyphs are in the page once');

  console.log((fails ? 'FAILED: ' + fails + ' of ' : 'passed: ') + total + ' checks');
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
