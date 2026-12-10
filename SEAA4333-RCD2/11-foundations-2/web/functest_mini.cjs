#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 11 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/11-foundations-2/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 11.1, app case F8, Faded Example 11.2,
   the figure of §6, the quick checks) and against the Foundation Lab (pCalc for the pad on the boundary, tCalc for the
   strap, gCalc for the pile groups, in labs/foundation.html).
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/11-foundations-2/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/foundation.html';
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
    ok(where.join(' ') === 'n1:u11-edge:true n2:u11-strap:true n3:u11-sfbm:true n4:u11-trap:true n5:u11-npile:true n6:u11-pmom:true', 'one figure in each section, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof pCalc === 'function' && typeof tCalc === 'function' && typeof gCalc === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '0.85 0.45 1365 kN/m²' && /6.8 times/.test(await txt('mini-n1')), '§1 Worked Example 11.1: e 0.85 m, L_c 0.45 m, 1365 kN/m², 6.8 times q_all: ' + o.join(' '));
    await set(page, 'mini-n1', { L: 3 }); o = await outs(page, 'mini-n1'); ok(o[1] === '0.45' && o[2] === '1365 kN/m²', '§1 the new quick check: a 3.0 m pad keeps L_c = 0.45 m and the same pressure: ' + o.join(' '));
    let bad = [];
    for (const P of [{ L: 2, B: 3.5, N: 1075 }, { L: 1.2, B: 2, N: 500 }, { L: 4, B: 6, N: 2000 }]) { await set(page, 'mini-n1', P); o = await outs(page, 'mini-n1'); const r = await lab.evaluate(P => pCalc({ L: P.L, B: P.B, N: P.N, M: P.N * (P.L / 2 - 0.15), M2: 0 }), P); if (Math.abs(num(o[2]) - r.pmax) > 0.51 || Math.abs(num(o[1]) - r.Lc) > 0.0051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + r.pmax); }
    ok(!bad.length, '§1: L_c and p_max are the Lab\'s (pCalc) for three pads: ' + bad.join(' | '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '0.85 1382.3 3.46 · 2.95 1736.1 kN', '§2 Worked Example 11.1: e 0.85 m, R_A 1382.3 kN, B_A 3.46 m, S_B 2.95 m, R_B 1736.1 kN: ' + o.join(' '));
    bad = [];
    for (const P of [{ LA: 2, L: 6, NA: 1075, NB: 1725 }, { LA: 2, L: 6, NA: 1075, NB: 1525 }, { LA: 3.1, L: 5.2, NA: 1800, NB: 900 }, { LA: 1.2, L: 8.5, NA: 600, NB: 2400 }]) {
      await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const R = await lab.evaluate(P => { const R = tCalc({ GA: P.NA, QA: 0, cA: 300, GB: P.NB, QB: 0, cB: 300, L: P.L, LA: P.LA, q: 200, h: 700, BA: 3.5, SB: 2.95, bs: 300, hs: 900, d: 810, fck: 30 }); return { RA: R.RA10, RB: R.RB10, BA: R.BAreq, SB: R.SBreq }; }, P);
      const bs = o[2].split(' · ').map(num); if (Math.abs(num(o[1]) - R.RA) > 0.051 || Math.abs(num(o[3]) - R.RB) > 0.051 || Math.abs(bs[0] - R.BA) > 0.0051 || Math.abs(bs[1] - R.SB) > 0.0051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + JSON.stringify(R));
    }
    ok(!bad.length, '§2: R_A, R_B, B_A and S_B are the Lab\'s (tCalc, 10 % weights) for four straps: ' + bad.join(' | '));
    await set(page, 'mini-n2', { LA: 3.5, L: 6, NA: 1075, NB: 100 }); o = await outs(page, 'mini-n2'); ok(/would lift column B/.test(await txt('mini-n2')), '§2 a light column B: the strap would lift it: ' + o.join(' '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '884.5 −1227 1.70 −1044.1 kN m' && /between the footings: 261 kN/.test(await txt('mini-n3')), '§3 Worked Example 11.1: w_A 884.5 kN/m, V −1227 kN at the face of A and 261 between the footings, x0 1.70 m, M_max −1044.1 kN m: ' + o.join(' '));
    bad = [];
    for (const P of [{ NA: 1492.5, LA: 2, L: 6 }, { NA: 2000, LA: 3, L: 7.5 }, { NA: 900, LA: 1.4, L: 5 }, { NA: 2500, LA: 3.5, L: 9 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const R = await lab.evaluate(P => { const R = tCalc({ GA: P.NA / 1.35, QA: 0, cA: 300, GB: 2437.5 / 1.35, QB: 0, cB: 300, L: P.L, LA: P.LA, q: 200, h: 700, BA: 3.5, SB: 2.95, bs: 300, hs: 900, d: 810, fck: 30 }); return { wA: R.wA, x0: R.x0, M: R.Mmax, V: R.V(R.fa) }; }, P);
      if (Math.abs(num(o[0]) - R.wA) > 0.051 || Math.abs(num(o[1]) - R.V) > 0.51 || Math.abs(num(o[2]) - R.x0) > 0.0051 || Math.abs(num(o[3]) - R.M) > 0.051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + JSON.stringify(R));
    }
    ok(!bad.length, '§3: w_A, V at the face, x0 and M_max are the Lab\'s (tCalc) for four straps: ' + bad.join(' | '));
    await set(page, 'mini-n3', { view: 'V', NA: 1492.5, LA: 2, L: 6 }); ok(await page.evaluate(() => [...document.querySelectorAll('#mini-n3 svg text.num')].map(t => t.textContent).join(' ')) === '1492.5 2437.5 −1227 261', '§3 the shear diagram carries −1227 and 261 kN');
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '3.85 1.99 3.01 186.8 kN/m²', '§4 app case F8: x̄ 3.85 m, b1 1.99 m, b2 3.01 m, 186.8 ≤ 200 kN/m²: ' + o.join(' '));
    await set(page, 'mini-n4', { NA: 1400, NB: 1400, L: 6.3 }); o = await outs(page, 'mini-n4'); ok(o[1] === o[2] && /rectangle/.test(await page.evaluate(() => document.querySelector('#mini-n4 .mnote').textContent)), '§4 equal loads on a base centred on them: a rectangle: ' + o.join(' '));
    const cen = await page.evaluate(() => { const m = document.getElementById('mini-n4').__mini; m.set('NA', 700); m.set('NB', 2300); m.set('L', 8); m.set('A', 20); const b = [...document.querySelectorAll('#mini-n4 .mo b')].map(x => parseFloat(x.childNodes[0].textContent)); return { b, A: 8 * (b[1] + b[2]) / 2, xb: 8 / 3 * (b[1] + 2 * b[2]) / (b[1] + b[2]) }; });
    ok(Math.abs(cen.A - 20) < 0.06 && Math.abs(cen.xb - cen.b[0]) < 0.02, '§4 the widths give back the area and put the centroid on the resultant (Eq. (11.7)): ' + JSON.stringify(cen));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '5.33 900 2400 × 1500 6', '§5 Faded Example 11.2: n = 5.33, six piles at 900 mm, cap 2400 × 1500 mm: ' + o.join(' '));
    await set(page, 'mini-n5', { N: 2400, Wc: 150, Fp: 700 }); o = await outs(page, 'mini-n5'); ok(o[0] === '3.64' && o[3] === '4', '§5 the quick check of the section: 2550/700 = 3.64, four piles: ' + o.join(' '));
    bad = [];
    for (const [N, ph, lay, n] of [[1900, 300, '2x2', 4], [3000, 400, '3x2', 6], [4300, 500, '4x2', 8], [5000, 300, '3x3', 9], [6600, 400, '4x3', 12]]) {
      await set(page, 'mini-n5', { N, Wc: 200, Fp: 600, ph }); o = await outs(page, 'mini-n5'); const R = await lab.evaluate(([ph, lay]) => { const R = gCalc({ N: 1000, My: 0, Mx: 0, gF: 1.4, ph, Fp: 600, k: 3, h: 1100, lay }); return R.Lc + ' × ' + R.Bc; }, [ph, lay]);
      if (o[2] !== R || o[3] !== String(n)) bad.push(N + ': ' + o.join(' ') + ' / ' + R);
    }
    ok(!bad.length, '§5: the cap of the rectangular groups is the Lab\'s (gCalc, Eq. (11.9)) for five groups: ' + bad.join(' | '));
    await set(page, 'mini-n5', { N: 8000, Fp: 300 }); o = await outs(page, 'mini-n5'); ok(o[1] === 'More than 12 piles', '§5 more than twelve piles is refused: ' + o.join(' '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '5.760 500.0 75.0 575.0 kN' && /Pmin = 425.0 kN/.test(await txt('mini-n6')), '§6 the figure of the section: Σx² 5.76 m², 500 ± 75 = 575 and 425 kN: ' + o.join(' '));
    await set(page, 'mini-n6', { lay: '3x3', N: 4500, M: 270, s: 1.2 }); o = await outs(page, 'mini-n6'); ok(o[0] === '8.640' && o[3] === '537.5 kN', '§6 the quick check of the section: 3 × 3, 500 + 37.5 = 537.5 kN: ' + o.join(' '));
    await set(page, 'mini-n6', { lay: '2x2', N: 2000, M: 240, s: 1.2 }); o = await outs(page, 'mini-n6'); ok(o[0] === '1.440' && o[3] === '600.0 kN', '§6 the new quick check: 2 × 2, 500 + 100 = 600 kN: ' + o.join(' '));
    await set(page, 'mini-n6', { lay: '3x2', N: 3099, M: 53.6, s: 0.9 }); o = await outs(page, 'mini-n6'); ok(o[0] === '3.240' && o[3] === '531.4 kN', '§6 Faded Example 11.2 in service: 516.5 + 14.9 = 531.4 kN: ' + o.join(' '));
    bad = [];
    for (const P of [{ lay: '3x2', N: 4200, M: 75, s: 0.9 }, { lay: '2x3', N: 4200, M: 75, s: 0.9 }, { lay: '2x2', N: 1800, M: 400, s: 1.5 }, { lay: '3x3', N: 5200, M: 900, s: 1.2 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const R = await lab.evaluate(P => gCalc({ N: P.N, My: P.M, Mx: 0, gF: 1, ph: P.s * 1000 / 3, Fp: 600, k: 3, h: 1100, lay: P.lay }).Pumax, P);
      if (Math.abs(num(o[3]) - R) > 0.051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R);
    }
    ok(!bad.length, '§6: the largest pile load is the Lab\'s (gCalc) for four groups, 720.8 kN for Faded Example 11.2 at the ultimate limit state: ' + bad.join(' | '));
    await set(page, 'mini-n6', { lay: '2x2', N: 1000, M: 900, s: 0.9 }); ok(/more piles or a wider spacing/.test(await txt('mini-n6')), '§6 a large moment on a small group is refused');
    await set(page, 'mini-n4', { NA: 1075, NB: 1725, L: 11.6, A: 18 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 3 && N.calc.every(Boolean), 'the worked calculations of §1, §3 and §4 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /Tidak boleh/.test(document.querySelector('#mini-n4 .mout').textContent)), 'the BM button turns the figures to Malay');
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
