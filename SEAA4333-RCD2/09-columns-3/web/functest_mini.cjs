#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 9 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/09-columns-3/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 9.1, the tables of §3 and §4, the quick
   checks) and, for the exponent a of EC2 Eq. 5.39, against the Column Lab (aExp9 in labs/column.html). Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/09-columns-3/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/column.html';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c){ fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace('−', '-'));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: six figures and their numbers');
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400);
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.closest('section.nsec').id + ':' + e.getAttribute('data-mini') + ':' + (e.querySelectorAll('svg *').length > 5)));
    ok(where.join(' ') === 'n1:u9-so:true n2:u9-nc:true n3:u9-med:true n4:u9-kr:true n5:u9-screen:true n6:u9-biax:true', 'one figure in each section, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof aExp9 === 'function');
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '30.0 80.0 60', '§1 the quick check of the section: 50 + 1000 × 0.030 = 80 kN m, +60 %: ' + o.join(' '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '1.903 1.132 39.0 39.0', '§2 Worked Example 9.1 about z: 1/r0 = 1.903e-5, K_phi = 1.132, e2 = 39.0 mm, M2 = 39.0 kN m: ' + o.join(' '));
    await set(page, 'mini-n2', { Kr: 1 }); o = await outs(page, 'mini-n2'); ok(o[2] === '53.8' && o[3] === '53.8', '§2 with K_r = 1 (pass 1 of the notes): 53.8 mm and 53.8 kN m: ' + o.join(' '));
    await set(page, 'mini-n2', { h: 250 }); o = await outs(page, 'mini-n2'); ok(o[0] === '2.369', '§2 the quick check: d = 204 mm gives 2.37e-5 per mm: ' + o[0]);
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '52.5 52.5 91.5 kN m' && await page.evaluate(() => /M₀ₑ \+ M₂ governs/.test(document.querySelector('#mini-n3 .mout').textContent)), '§3 Worked Example 9.1 (card C): M0e + M2 = 91.5 kN m governs: ' + o.join(' '));
    const cand = () => page.evaluate(() => [...document.querySelectorAll('#mini-n3 svg text.num')].map(t => t.textContent).join(' '));
    ok(await cand() === '52.5 91.5 72.0 20.0', '§3 the four candidates of the notes: ' + await cand());
    await set(page, 'mini-n3', { cv: 'double', Ma: 35, Mb: 25, M2: 17 }); o = await outs(page, 'mini-n3'); ok(o[0] === '47.5' && /M₀₂ governs/.test(await page.evaluate(() => document.querySelector('#mini-n3 .mout').textContent)), '§3 double curvature with a small M2 (card A): the end moment M02 governs: ' + o.join(' '));
    await set(page, 'mini-n3', { fr: 'unbraced', Ma: 40, M2: 32 }); o = await outs(page, 'mini-n3'); ok(o[1] === '84.5 kN m', '§3 unbraced: M02 + M2 = 52.5 + 32.0: ' + o.join(' '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '0.654 0.319 0.724', '§4 pass 4 of the notes: n = 0.654, ω = 0.319, K_r = 0.724: ' + o.join(' '));
    await set(page, 'mini-n4', { As: 1257 }); o = await outs(page, 'mini-n4'); ok(o[2] === '0.735', '§4 with 4H20 provided K_r rises to 0.735 (the quick check): ' + o.join(' '));
    await set(page, 'mini-n4', { As: 1512 }); o = await outs(page, 'mini-n4'); ok(o[1] === '0.430' && o[2] === '0.754', '§4 pass 1: ω = 0.430, new K_r = 0.754: ' + o.join(' '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '1.00 1.73 Biaxial', '§5 Worked Example 9.1: (94.9/300)/(54.9/300) = 1.73, biaxial check: ' + o.join(' '));
    await set(page, 'mini-n5', { h: 600, b: 250, Mz: 100, My: 4 }); o = await outs(page, 'mini-n5'); ok(o[0] === '2.40' && o[2] === 'Biaxial', '§5 the quick check (250 × 600): λ ratio 2.4 fails although one moment dominates: ' + o.join(' '));
    await set(page, 'mini-n5', { h: 300, b: 300, Mz: 100, My: 10 }); o = await outs(page, 'mini-n5'); ok(o[2] === 'Separate', '§5 a ratio of 10 with equal slenderness: separate designs: ' + o.join(' '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '1.50 0.90 OK', '§6 the quick check: 0.75^1.5 + 0.40^1.5 = 0.90: ' + o.join(' '));
    let bad = [];
    for (const nr of [0, 0.05, 0.1, 0.25, 0.4, 0.7, 0.85, 1]) { await set(page, 'mini-n6', { nr }); o = await outs(page, 'mini-n6'); const a = await lab.evaluate(r => aExp9(r), nr); if (Math.abs(num(o[0]) - a) > 0.0051) bad.push(nr + ': ' + o[0] + ' / ' + a); }
    ok(!bad.length, '§6: the exponent a is the Lab\'s (aExp9) at eight axial ratios: ' + bad.join(' | '));
    await set(page, 'mini-n6', { nr: 0.1, uz: 0.6, uy: 0.5 }); o = await outs(page, 'mini-n6'); ok(o[1] === '1.10' && o[2] === 'Not OK', '§6 at a = 1 the shares add: 0.6 + 0.5 = 1.10, not OK: ' + o.join(' '));
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 1 && N.calc.every(Boolean), 'the worked calculation of §2 is folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent)), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ['mini-n1', 'mini-n2', 'mini-n3', 'mini-n4', 'mini-n5', 'mini-n6']) {
      const r = await pg.evaluate(id => { const m = document.getElementById(id), cs = m.querySelectorAll('.mctl input[type=range], .mctl .mseg'), last = cs[cs.length - 1];
        scrollTo(0, last.getBoundingClientRect().bottom + scrollY - innerHeight + 30); const f = m.querySelector('.mfig').getBoundingClientRect(), o = m.querySelector('.mout').getBoundingClientRect(), l = last.getBoundingClientRect(), nav = document.querySelector('.navwrap').getBoundingClientRect(), s = m.querySelector('svg').getBoundingClientRect();
        return { view: f.top >= nav.bottom - 1 && o.bottom <= l.top + 1 && l.bottom <= innerHeight, texts: [...m.querySelectorAll('svg text')].filter(t => { const b = t.getBoundingClientRect(); return b.left < s.left - 1 || b.right > s.right + 1 || b.top < s.top - 1 || b.bottom > s.bottom + 1; }).map(t => t.textContent),
          small: [...m.querySelectorAll('input[type=range], .mseg button')].filter(e => e.getBoundingClientRect().height < 35.5).length }; }, id);
      ok(r.view, `${id}: the drawing and the numbers are in view above the last control`); ok(!r.texts.length, `${id}: no label leaves the drawing: ${r.texts.join(' / ')}`); ok(!r.small, `${id}: controls at least 36 px high`);
    }
    ok(!pe.length, 'no errors: ' + pe.join(' | ')); await pc.close();
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
