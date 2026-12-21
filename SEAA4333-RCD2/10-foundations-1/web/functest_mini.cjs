#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 10 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/10-foundations-1/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 10.1, app cases F3, F5 and F6, the quick
   checks) and against the Foundation Lab (pCalc for the pressure, sCalc for the punching scan, in labs/foundation.html).
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/10-foundations-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/foundation.html';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c){ fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace('−', '-'));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: five figures and their numbers');
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400);
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.closest('section.nsec').id + ':' + e.getAttribute('data-mini') + ':' + (e.querySelectorAll('svg *').length > 5)));
    ok(where.join(' ') === 'n2:u10-size:true n3:u10-ecc:true n4:u10-punch:true n5:u10-comb:true n6:u10-strip:true', 'one figure in each section from §2 on, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof pCalc === 'function' && typeof sCalc === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    let o = await outs(page, 'mini-n2'); ok(o.join(' ') === '7.33 112.5 156.7 123.6 kN/m²', '§2 Worked Example 10.1: A_req 7.33 m², W 112.5 kN, p_Ed 156.7, p 123.6 kN/m²: ' + o.join(' '));
    ok(/side ≥ 2.8 m/.test(await txt('mini-n2')) && /soil is safe/.test(await txt('mini-n2')), '§2 smallest side 2.8 m; the soil is safe');
    await set(page, 'mini-n2', { L: 2.6 }); o = await outs(page, 'mini-n2'); ok(o[3] === '160.4 kN/m²' && /enlarge the base/.test(await txt('mini-n2')), '§2 a 2.6 m side: (1000 + 84.5)/6.76 = 160.4 > 150, enlarge: ' + o.join(' '));
    await set(page, 'mini-n2', { L: 3, h: 900 }); o = await outs(page, 'mini-n2'); ok(o[2] === '156.7' && o[3] === '133.6 kN/m²', '§2 a thicker base changes p (self-weight) but not p_Ed: ' + o.join(' '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '0.200 187.5 62.5 2.40 m', '§3 Activity 10A: e = 0.200 m, 125(1 ± 0.5) = 187.5 and 62.5 kN/m², full contact: ' + o.join(' '));
    await page.click('#mini-n3 button:has-text("Case F3")'); o = await outs(page, 'mini-n3'); ok(o.join(' ') === '0.500 285.7 0.0 2.10 m' && /0.30 m of the base lifts off/.test(await txt('mini-n3')), '§3 app case F3 (the folded calculation): L_c = 2.10 m, p_max = 286 kN/m², 0.30 m lifts off: ' + o.join(' '));
    await page.click('#mini-n3 button:has-text("e = L/6")'); o = await outs(page, 'mini-n3'); ok(o.join(' ') === '0.400 250.0 0.0 2.40 m' && /at the limit/.test(await txt('mini-n3')), '§3 e = L/6: a triangle from 2N/A = 250 to zero: ' + o.join(' '));
    await set(page, 'mini-n3', { N: 900, M: 225, L: 3, B: 2 }); o = await outs(page, 'mini-n3'); ok(o[1] === '225.0' && o[2] === '75.0', '§3 the new quick check: 150 × 1.5 = 225 kN/m²: ' + o.join(' '));
    await set(page, 'mini-n3', { N: 200, M: 600 }); o = await outs(page, 'mini-n3'); ok(o[1] === 'Outside the base', '§3 e ≥ L/2: outside the base: ' + o.join(' '));
    let bad = [];
    for (const P of [{ N: 600, M: 120, L: 2.4, B: 2 }, { N: 600, M: 300, L: 2.4, B: 2 }, { N: 1500, M: 50, L: 3.5, B: 2.8 }, { N: 450, M: 405, L: 3.1, B: 1.3 }, { N: 1200, M: 0, L: 4, B: 3 }, { N: 800, M: 395, L: 2.9, B: 1.7 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const r = await lab.evaluate(P => pCalc(Object.assign({ M2: 0 }, P)), P);
      if (Math.abs(num(o[1]) - r.pmax) > 0.051 || Math.abs(num(o[2]) - r.pmin) > 0.051 || Math.abs(num(o[3]) - r.Lc) > 0.0051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + r.pmax + ' ' + r.Lc + ' ' + r.pmin);
    }
    ok(!bad.length, '§3: p_max, p_min and L_c are the Lab\'s (pCalc) for six bases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '448 0.72 0.73 0.90 ✓' && /a = 1.10d/.test(await txt('mini-n4')), '§4 Worked Example 10.1: d = 448 mm, 0.72 at 2d, column face 0.73, worst 0.90 at 1.1d: ' + o.join(' '));
    ok(/0.272 \/ 0.377/.test(await txt('mini-n4')) && /2.62 \/ 3.60/.test(await txt('mini-n4')), '§4 at 2d: v_Ed 0.272 against 0.377 N/mm²; face 2.62 against 3.60');
    await set(page, 'mini-n4', { ad: 1 }); o = await outs(page, 'mini-n4'); ok(o[1] === '0.89' && /0.674 \/ 0.754/.test(await txt('mini-n4')), '§4 at a = d: 0.674/0.754 = 0.89 (Step 7 of the example): ' + o.join(' '));
    bad = []; let n = 0;
    for (const P of [{ h: 500, N: 1410, L: 3 }, { h: 450, N: 1410, L: 3 }, { h: 400, N: 2000, L: 2.6 }, { h: 600, N: 2600, L: 3.4 }, { h: 700, N: 3000, L: 2.2 }, { h: 350, N: 900, L: 2.5 }, { h: 800, N: 2400, L: 4.5 }]) {
      const R = await lab.evaluate(P => { const R = sCalc({ L: P.L, h: P.h, c: 300, N: P.N, fck: 25, cn: 40, phi: 12, nb: 24 }); return { r: R.worst.r, a: R.worst.a, rho: R.rhoP, d: R.dav }; }, P);
      if (R.rho > 0) continue; n++;
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); if (Math.abs(num(o[3]) - R.r) > 0.0051 || num(o[0]) !== R.d) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.r);
    }
    ok(n >= 4 && !bad.length, '§4: the worst ratio of the scan is the Lab\'s (sCalc) wherever the Lab also takes v_min (' + n + ' pads): ' + bad.join(' | '));
    await set(page, 'mini-n4', { h: 400, N: 1410, L: 3 }); o = await outs(page, 'mini-n4'); ok(/✗/.test(o[3]) && /deepen the base/.test(await txt('mini-n4')), '§4 a 400 mm base fails in punching: ' + o.join(' '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '1.86 593.3 384 · 634 −352.8 kN m' && /x0 = NA\/w = 2.71 m/.test((await txt('mini-n5')).replace(/\s/g, ' ')), '§5 app case F6: x̄ 1.86 m, w 593.3 kN/m, 384 and 634 under the columns, −352.8 kN m at x0 = 2.71 m: ' + o.join(' '));
    await set(page, 'mini-n5', { NA: 1000, NB: 1500, s: 3 }); o = await outs(page, 'mini-n5'); ok(o[0] === '1.80', '§5 the new quick check: 1500 × 3.0/2500 = 1.80 m: ' + o.join(' '));
    await set(page, 'mini-n5', { NA: 1500, NB: 1500, s: 2, L: 9 }); o = await outs(page, 'mini-n5'); ok(o[3] === 'No hogging', '§5 long cantilevers and a short span: no hogging: ' + o.join(' '));
    await set(page, 'mini-n5', { NA: 500, NB: 3000, s: 5, L: 4 }); o = await outs(page, 'mini-n5'); ok(o[1] === 'Too short', '§5 a base that stops short of a column is refused: ' + o.join(' '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '180.0 0.643 37.2 63 137.3 kN/m²' && /VRd,c = 127 ✓/.test(await txt('mini-n6')), '§6 app case F5: p_Ed 180, l 0.643 m, 37.2 kN m/m, shear 63 ≤ 127 kN/m, p 137 ≤ 150: ' + o.join(' '));
    await set(page, 'mini-n6', { wall: 'concrete' }); o = await outs(page, 'mini-n6'); ok(o[1] === '0.585' && o[2] === '30.8', '§6 a concrete wall: section at the face, l = 0.585 m, 30.8 kN m/m: ' + o.join(' '));
    await set(page, 'mini-n6', { wall: 'masonry', B: 1.2 }); o = await outs(page, 'mini-n6'); ok(/widen the strip/.test(await txt('mini-n6')), '§6 a 1.2 m strip: 158.8 > 150, widen: ' + o.join(' '));
    await set(page, 'mini-n3', { N: 200, M: 600 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 1 && N.calc.every(Boolean), 'the worked calculation of §3 (case F3) is folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /Di luar tapak/.test(document.querySelector('#mini-n3 .mout').textContent)), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ['mini-n2', 'mini-n3', 'mini-n4', 'mini-n5', 'mini-n6']) {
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
