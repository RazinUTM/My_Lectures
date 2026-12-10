#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of a SEAA 4243 part (src/tools/mini_p<n>.js on shared/mini.js)
   and of the shape of its notes sections (two or three quick checks in every section).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4243-FEM/src/tools/functest_mini.cjs 01-heat-transfer-1 http://localhost:8765
   Numbers are checked against the worked numbers of the notes and against the formulas written out here, at other
   inputs too. Phone: 390 px, no label leaves a drawing, no sideways scroll, the drawing and the numbers stay in view
   above the last control. A part is added by a new entry in PARTS. */
const { chromium } = require('playwright');
const SLUG = process.argv[2] || '01-heat-transfer-1', BASE = (process.argv[3] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4243-FEM/' + SLUG + '/index.html';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c) { fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace(/−/g, '-'));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
const txt = (page, id) => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
const all = (page, id) => page.evaluate(id => document.getElementById(id).textContent, id);
const near = (a, b, tol) => Math.abs(a - b) <= tol;

const PARTS = {
  '01-heat-transfer-1': {
    where: 'mini-n2:ht1-source mini-n3:ht1-bc mini-n4:ht1-shape mini-n5:ht1-flux',
    bm: { set: ['mini-n3', { qb: 0 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n4').textContent) && /tiada tindakan/.test(document.querySelector('#mini-n3 .mout').textContent) },
    async body(page) {
      const N4 = (x, y) => [(2 - x) * (1 - y) / 2, x * (1 - y) / 2, x * y / 2, y * (2 - x) / 2];
      let o = await outs(page, 'mini-n2');
      ok(o[0] === '110.0' && o[1] === '−80' && o[2] === '80' && /= 160/.test(o[3]) && /x = 0\.50 m/.test(await txt(page, 'mini-n2')), '§2 the wall at its starting values: T_max = 100 + q_h L²/8k = 110.0 K at mid-thickness, 80 W/m² leaves each face, 160 W/m² generated: ' + o.join(' | '));
      await set(page, 'mini-n2', { qh: 0, TL: 140, TR: 100 }); o = await outs(page, 'mini-n2');
      ok(o[1] === '80' && o[2] === '80' && /Laplace/.test(await all(page, 'mini-n2')), '§2 no source, 140 and 100 K: a straight line, q_x = −k dT/dx = +80 W/m² through every section (Laplace): ' + o.join(' | '));
      let bad = [];
      for (const P of [{ qh: 160, k: 2, TL: 100, TR: 100 }, { qh: 400, k: 1, TL: 80, TR: 160 }, { qh: 20, k: 10, TL: 160, TR: 80 }, { qh: 240, k: 4.5, TL: 120, TR: 95 }, { qh: 0, k: 3, TL: 90, TR: 150 }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2');
        const dT = P.TR - P.TL, q0 = -P.k * dT - P.qh / 2, qL = -P.k * dT + P.qh / 2, xm = P.qh > 0 ? Math.min(1, Math.max(0, 0.5 + P.k * dT / P.qh)) : (dT > 0 ? 1 : 0), Tm = P.TL + dT * xm + P.qh * xm * (1 - xm) / (2 * P.k);
        if (!near(num(o[0]), Tm, 0.051) || !near(num(o[1]), q0, 0.51) || !near(num(o[2]), qL, 0.51) || !new RegExp('= ' + P.qh.toFixed(0) + '$').test(o[3])) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: T_max, the two face fluxes and the energy check follow k T″ = −q_h for five walls: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n3');
      ok(o[0] === '20.0' && o[1] === '120.0' && o[2] === '−40' && o[3] === 'a load in {b}', '§3 q_b = +40 W/m² inward, k = 2: slope +20 K/m, 120 K on the right edge, q_x = −q_b = −40, a load in {b}: ' + o.join(' | '));
      await set(page, 'mini-n3', { qb: 0 }); o = await outs(page, 'mini-n3');
      ok(o[0] === '0.0' && o[1] === '100.0' && o[3] === 'do nothing' && /insulated/.test(await txt(page, 'mini-n3')), '§3 q_b = 0: an insulated edge, zero slope, nothing to do in the FEM: ' + o.join(' | '));
      bad = [];
      for (const P of [{ Tb: 100, qb: 40, k: 2 }, { Tb: 160, qb: -80, k: 1 }, { Tb: 80, qb: 80, k: 10 }, { Tb: 125, qb: -30, k: 4.5 }]) {
        await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3');
        if (!near(num(o[0]), P.qb / P.k, 0.051) || !near(num(o[1]), P.Tb + P.qb / P.k, 0.051) || num(o[2]) !== -P.qb) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§3: k ∂T/∂x = q_b on the edge n = (1, 0), (2.15), for four cases: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n4');
      ok(o[0] === '0.525' && o[1] === '1.000' && o[2] === '136.0' && o[3] === '0.175 · 0.525 · 0.225 · 0.075', '§4 Activity 4 at (1.5, 0.3): N = 0.175, 0.525, 0.225, 0.075, sum 1.000, T = 136.0 K: ' + o.join(' | '));
      await set(page, 'mini-n4', { x: 1, y: 0.5 }); o = await outs(page, 'mini-n4'); ok(o[3] === '0.250 · 0.250 · 0.250 · 0.250' && o[2] === '130.0', '§4 the quick check: at the centre every N_i = 1/4 and T is the mean, 130.0 K: ' + o.join(' | '));
      await set(page, 'mini-n4', { x: 2, y: 1 }); o = await outs(page, 'mini-n4'); ok(o[3] === '0.000 · 0.000 · 1.000 · 0.000' && o[2] === '160.0' && /Kronecker delta/.test(await all(page, 'mini-n4')), '§4 on node 3: N_3 = 1, the others 0, T = 160 K (Kronecker delta): ' + o.join(' | '));
      await set(page, 'mini-n4', { x: 0.6, y: 0 }); o = await outs(page, 'mini-n4'); ok(/N3 and N4 are zero/.test(await all(page, 'mini-n4')) && o[2] === '112.0', '§4 on the edge y = 0: N_3 = N_4 = 0, T linear between nodes 1 and 2 (112.0 K at x = 0.6): ' + o.join(' | '));
      bad = [];
      for (const P of [{ x: 1.5, y: 0.3, n: 2 }, { x: 0.25, y: 0.85, n: 4 }, { x: 1.95, y: 0.05, n: 1 }, { x: 0.7, y: 0.6, n: 3 }, { x: 0, y: 0.45, n: 1 }]) {
        await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const N = N4(P.x, P.y), T = N[0] * 100 + N[1] * 140 + N[2] * 160 + N[3] * 120;
        if (!near(num(o[0]), N[P.n - 1], 0.00051) || o[1] !== '1.000' || !near(num(o[2]), T, 0.051) || o[3] !== N.map(v => v.toFixed(3)).join(' · ')) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§4: N_1 … N_4 of (2.21), their sum and T = {N}{T̂}ᵀ at five points: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n5');
      ok(o.join(' ') === '20.0 20.0 −40.0 −40.0', '§5 Activity 5 at (1.5, 0.3) with k = 2: ∂T/∂x = ∂T/∂y = 20 K/m, q_x = q_y = −40 W/m²: ' + o.join(' '));
      await set(page, 'mini-n5', { T3: 200 }); const a = await outs(page, 'mini-n5'); await set(page, 'mini-n5', { x: 0.4 }); const b2 = await outs(page, 'mini-n5'); await set(page, 'mini-n5', { y: 0.8 }); const c = await outs(page, 'mini-n5');
      ok(a[0] === b2[0] && a[1] !== b2[1] && c[0] !== b2[0] && c[1] === b2[1], '§5 with the xy term on (node 3 at 200 K): ∂T/∂x changes with y only and ∂T/∂y with x only: ' + [a, b2, c].map(v => v.slice(0, 2).join(',')).join(' | '));
      bad = [];
      for (const P of [{ x: 1.5, y: 0.3, T3: 160, k: 2 }, { x: 0.4, y: 0.8, T3: 200, k: 2 }, { x: 2, y: 0, T3: 100, k: 10 }, { x: 0.95, y: 0.55, T3: 240, k: 4.5 }, { x: 0, y: 1, T3: 130, k: 1 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const T = [100, 140, P.T3, 120], gx = (-(1 - P.y) * T[0] + (1 - P.y) * T[1] + P.y * T[2] - P.y * T[3]) / 2, gy = (-(2 - P.x) * T[0] - P.x * T[1] + P.x * T[2] + (2 - P.x) * T[3]) / 2;
        if (!near(num(o[0]), gx, 0.051) || !near(num(o[1]), gy, 0.051) || !near(num(o[2]), -P.k * gx, 0.051) || !near(num(o[3]), -P.k * gy, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§5: the gradient of (2.33) and the flux −[E] × gradient at five points: ' + bad.join(' ; '));
    }
  }
};

(async () => {
  const D = PARTS[SLUG]; if (!D) { console.log('no entry for ' + SLUG + ' in PARTS'); process.exit(2); }
  const ids = D.where.split(' ').map(w => w.split(':')[0]);
  const browser = await chromium.launch();
  try {
    group(SLUG + ', desktop: ' + ids.length + ' figures and their numbers');
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.route('https://fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400);
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.id + ':' + e.getAttribute('data-mini') + (e.querySelectorAll('svg *').length > 5 ? '' : ':empty')));
    ok(where.join(' ') === D.where, 'the figures are in their sections, drawn: ' + where.join(' '));
    await D.body(page);
    await set(page, D.bm.set[0], D.bm.set[1]);
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('.qc')].map(q => q.getAttribute('data-qc')) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section, every id used once: ' + N.qc.join(' '));
    await page.click('#btn-lang'); await page.waitForTimeout(250); ok(await page.evaluate(D.bm.test), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.route('https://fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ids) {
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
