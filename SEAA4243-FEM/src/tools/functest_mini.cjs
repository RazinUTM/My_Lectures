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
      ok(!bad.length, '§2: T_max, the two face fluxes and the energy check follow k d²T/dx² = −q_h for five walls: ' + bad.join(' ; '));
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
  },
  '1d-01-bar-1': {
    where: 'mini-n3:b1-exact mini-n4:b1-colloc mini-n5:b1-weight',
    bm: { set: ['mini-n5', { n: 1 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /sama dengan nilai tepat/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      const EA = 8e6, L = 5;
      let o = await outs(page, 'mini-n3');
      ok(o.join(' ') === '15.00 5.469 9.375 20.00', '§3 the worked example at x = 2.5 m: F = 15 kN (quick check 3), u = 5.469, u(L) = 9.375 × 10⁻⁶ m, F(0) = 20 kN: ' + o.join(' '));
      await set(page, 'mini-n3', { P: 20 }); o = await outs(page, 'mini-n3'); ok(o[2] === '15.625', '§3 the new quick check: P = 20 kN gives u(L) = 15.625 × 10⁻⁶ m: ' + o[2]);
      await set(page, 'mini-n3', { P: 7, q: 0 }); o = await outs(page, 'mini-n3'); ok(o[0] === '7.00' && o[3] === '7.00' && near(num(o[2]), 1e6 * 7 * L / EA, 0.00051) && /PL\/EA/.test(await all(page, 'mini-n3')), '§3 q = 0: the same force at every section and u(L) = PL/EA: ' + o.join(' '));
      let bad = [];
      for (const P of [{ P: 10, q: 2, x: 2.5 }, { P: 0, q: 4, x: 5 }, { P: 20, q: 0.5, x: 0 }, { P: 13, q: 3.5, x: 3.75 }, { P: 4, q: 1, x: 0.25 }]) {
        await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const u = x => 1e6 * ((P.P + P.q * L) * x - P.q * x * x / 2) / EA;
        if (!near(num(o[0]), P.P + P.q * (L - P.x), 0.0051) || !near(num(o[1]), u(P.x), 0.00051) || !near(num(o[2]), u(L), 0.00051) || !near(num(o[3]), P.P + P.q * L, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§3: F = P + q(L − x) and u of (1.4) at five states: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n4');
      ok(o.join(' ') === '−3.125 0.833 12.50 7.031' && /−6\.3%/.test(await txt(page, 'mini-n4')) && /−10\.0%/.test(await txt(page, 'mini-n4')), '§4 collocation at L/2, as in the notes: a3 = −q0/8EA = −3.125 × 10⁻⁸, reaction 12.50 against 13.33 kN, tip 10.0% low: ' + o.join(' '));
      await set(page, 'mini-n4', { t: 1 / Math.sqrt(3) }); o = await outs(page, 'mini-n4'); ok(o[2] === '13.33' && o[1] === '0.000' && o[3] === '7.292' && /L\/√3/.test(await all(page, 'mini-n4')), '§4 at L/√3 the areas cancel and the reaction is exact, 13.33 kN (the a3 of weight 1): ' + o.join(' '));
      await set(page, 'mini-n4', { t: Math.SQRT1_2 }); o = await outs(page, 'mini-n4'); ok(o[3] === '7.813' && o[2] === '15.00' && /sama dengan|equal to the exact/.test(await txt(page, 'mini-n4')), '§4 at L/√2 the tip is exact, 7.813 × 10⁻⁶ m, and the reaction is 15.00 kN: ' + o.join(' '));
      bad = [];
      for (const t of [0.2, 0.35, 0.5, 0.64, 0.8, 1]) {
        await set(page, 'mini-n4', { t }); o = await outs(page, 'mini-n4'); const a3 = -2 * t * t / (2 * EA), F0 = 10 - 2 * EA * a3 * L, uL = 1e6 * (10 * L / EA - a3 * L * L), net = 2 * L * (1 / 3 - t * t);
        if (!near(num(o[0]), 1e8 * a3, 0.00051) || !near(num(o[1]), net, 0.00051) || !near(num(o[2]), F0, 0.0051) || !near(num(o[3]), uL, 0.00051) || !near(13.3333 - F0, net, 1e-3)) bad.push(t + ': ' + o.join(' '));
      }
      ok(!bad.length, '§4: a3 from R(x_c) = 0, EA du/dx at x = 0 and u(L) of the guess, and the area under R equal to the force missing at the support, at six points: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { n: 0 }); o = await outs(page, 'mini-n5');
      ok(o.join(' ') === '−1.283 + 1.283 −4.167 13.33 7.292' && /−6\.7%/.test(await txt(page, 'mini-n5')), '§5 weight 1, as in the notes: a3 = −q0/6EA, reaction 13.33 kN exact, tip 6.7% low: ' + o.join(' '));
      await set(page, 'mini-n5', { n: 1 }); o = await outs(page, 'mini-n5'); ok(o[2] === '15.00' && o[3] === '7.813' && o[1] === '−6.250', '§5 weight x: tip exact (7.813), reaction 15.00 kN, a3 = −q0/4EA: ' + o.join(' '));
      await set(page, 'mini-n5', { n: 2 }); o = await outs(page, 'mini-n5'); ok(o[2] === '16.00' && o[3] === '8.125' && o[1] === '−7.500', '§5 weight x²: neither exact (16.00 kN, 8.125): ' + o.join(' '));
      bad = [];
      for (const P of [{ n: 0, P: 10, q0: 2 }, { n: 1, P: 0, q0: 4 }, { n: 2, P: 20, q0: 0.5 }, { n: 0, P: 3, q0: 3.5 }, { n: 1, P: 17, q0: 1 }, { n: 2, P: 6, q0: 2.5 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const c2 = (P.n + 1) / (P.n + 3), a3 = -P.q0 * c2 / (2 * EA);
        // the weighted integral of R = 2 EA a3 + q0 x²/L², by Simpson's rule with 2000 strips, must vanish
        let I = 0; const f = x => Math.pow(x, P.n) * (2 * EA * a3 + P.q0 * x * x / (L * L)), N = 2000; for (let i = 0; i <= N; i++) I += (i === 0 || i === N ? 1 : i % 2 ? 4 : 2) * f(L * i / N); I *= L / N / 3;
        const F0 = P.P - 2 * EA * a3 * L, uL = 1e6 * (P.P * L / EA - a3 * L * L), exF = P.P + P.q0 * L / 3, exU = 1e6 * (P.P * L + P.q0 * L * L / 4) / EA, t = await txt(page, 'mini-n5');
        if (Math.abs(I) > 1e-9 || !near(num(o[1]), 1e8 * a3, 0.00051) || !near(num(o[2]), F0, 0.0051) || !near(num(o[3]), uL, 0.00051) || (P.n === 0) !== near(F0, exF, 1e-9) || (P.n === 1) !== near(uL, exU, 1e-9)) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' I=' + I);
      }
      ok(!bad.length, '§5: ∫ w R dx = 0 (Simpson, written out here) for the a3 shown, the reaction and the tip; weight 1 alone gives the exact reaction and weight x alone the exact tip, for six cases: ' + bad.join(' ; '));
    }
  },
  '1d-02-bar-2': {
    where: 'mini-n2:b2-shape mini-n4:b2-load mini-n5:b2-assem mini-n6:b2-mesh',
    bm: { set: ['mini-n6', { n: 2, P: 10, q: 2 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /tepat pada setiap mesh/.test(document.querySelector('#mini-n6 .mout').textContent) },
    async body(page) {
      const EA = 8e6, L = 5, ue = x => (20 * x - x * x) / 8;
      let o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '0.375 · 0.750 · −0.125 | 1.000 | 2.930 | 2.930', '§2 quadratic element at x = L/4: N = 0.375, 0.750 (quick check 2), −0.125; u = 2.93 × 10⁻⁶ m as in (2.72): ' + o.join(' | '));
      await set(page, 'mini-n2', { el: 'lin', t: 0.5 }); o = await outs(page, 'mini-n2'); ok(o[0] === '0.500 · 0.500' && o[2] === '4.688' && o[3] === '5.469' && /14\.3% low/.test(await txt(page, 'mini-n2')), '§2 one linear element at mid-length: 4.688 against the exact 5.469 × 10⁻⁶ m: ' + o.join(' | '));
      await set(page, 'mini-n2', { el: 'quad', t: 0.5 }); o = await outs(page, 'mini-n2'); ok(o[0] === '0.000 · 1.000 · 0.000' && /Kronecker delta/.test(await all(page, 'mini-n2')), '§2 on the mid-node: N2 = 1, the others 0: ' + o[0]);
      let bad = [];
      for (const el of ['lin', 'quad']) for (const t of [0, 0.15, 0.4, 0.75, 0.9, 1]) {
        await set(page, 'mini-n2', { el, t }); o = await outs(page, 'mini-n2');
        const N = el === 'quad' ? [(1 - 2 * t) * (1 - t), 4 * t * (1 - t), t * (2 * t - 1)] : [1 - t, t], U = el === 'quad' ? [0, ue(2.5), ue(5)] : [0, ue(5)], u = N.reduce((a, v, i) => a + v * U[i], 0);
        if (o[0] !== N.map(v => v.toFixed(3).replace('-', '−').replace(/^−0\.000$/, '0.000')).join(' · ') || o[1] !== '1.000' || !near(num(o[2]), u, 0.00051) || !near(num(o[3]), ue(t * L), 0.00051) || (el === 'quad' && !near(u, ue(t * L), 1e-9))) bad.push(el + ' ' + t + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: N of (2.16) and (2.20), their sum, u = N_i u_i and the exact u at six points of each element; the quadratic element equals the exact u: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { el: 'lin', load: 'uni', q: 2, L: 2.5 }); o = await outs(page, 'mini-n4');
      ok(o.join(' | ') === '2.500 · 2.500 | 5.000 | 3.20', '§4 the element of Worked Example 2.1: 2.5 and 2.5 kN, k11 = EA/L = 3.2 × 10⁶ kN/m: ' + o.join(' | '));
      await set(page, 'mini-n4', { el: 'quad' }); o = await outs(page, 'mini-n4'); ok(o.join(' | ') === '0.833 · 3.333 · 0.833 | 5.000 | 7.47', '§4 the quadratic element of (2.71): 0.833, 3.333, 0.833 kN and k11 = 7.47 × 10⁶: ' + o.join(' | '));
      await set(page, 'mini-n4', { el: 'lin', load: 'tri', q: 6, L: 2 }); o = await outs(page, 'mini-n4'); ok(o.join(' | ') === '2.000 · 4.000 | 6.000 | 4.00', '§4 the new quick check: q0 = 6 kN/m, L = 2 m gives 2 and 4 kN: ' + o.join(' | '));
      bad = [];
      const Nf = { lin: [t => 1 - t, t => t], quad: [t => (1 - 2 * t) * (1 - t), t => 4 * t * (1 - t), t => t * (2 * t - 1)] };
      for (const P of [{ el: 'lin', load: 'uni', q: 3.5, L: 4.25 }, { el: 'lin', load: 'tri', q: 0.5, L: 1 }, { el: 'quad', load: 'uni', q: 6, L: 5 }, { el: 'quad', load: 'tri', q: 4, L: 3.75 }, { el: 'quad', load: 'tri', q: 1.5, L: 1.25 }]) {
        await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4');
        // q_i = ∫ q N_i dx by Simpson's rule with 400 strips, written out here
        const qi = Nf[P.el].map(Ni => { let I = 0; const N = 400; for (let i = 0; i <= N; i++) { const t = i / N; I += (i === 0 || i === N ? 1 : i % 2 ? 4 : 2) * (P.load === 'uni' ? P.q : P.q * t) * Ni(t); } return I * P.L / N / 3; });
        const shown = o[0].split(' · ').map(num);
        if (shown.length !== qi.length || shown.some((v, i) => !near(v, qi[i], 0.00051)) || !near(num(o[1]), (P.load === 'uni' ? 1 : 0.5) * P.q * P.L, 0.00051) || !near(num(o[2]), (P.el === 'quad' ? 7 / 3 : 1) * EA / P.L / 1e6, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | ') + ' / ' + qi.map(v => v.toFixed(4)));
      }
      ok(!bad.length, '§4: q_i = ∫ q N_i dx (Simpson, written out here), their sum and k11 for five elements: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n5');
      ok(o.join(' ') === '6.4 3.125 6.250 −10.00', '§5 two elements of Worked Example 2.1 with P alone: K22 = 2k = 6.4, U3 = PL/EA = 6.25 × 10⁻⁶ m, B1 = −10 kN: ' + o.join(' '));
      bad = [];
      for (const P of [{ k1: 3.2, k2: 3.2, P: 10 }, { k1: 0.8, k2: 8, P: 20 }, { k1: 6.4, k2: 1.2, P: 3 }, { k1: 2, k2: 4.4, P: 0 }, { k1: 8, k2: 8, P: 17 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5');
        // solve the 2 × 2 system left after striking row and column 1, by Cramer's rule
        const a = P.k1 + P.k2, b = -P.k2, d = P.k2, det = a * d - b * b, U2 = (0 * d - b * P.P) / det, U3 = (a * P.P - b * 0) / det;
        const cells = await page.evaluate(() => [...document.querySelectorAll('#mini-n5 svg text.num, #mini-n5 svg text.ac')].map(t => t.textContent));
        if (!near(num(o[0]), a, 0.051) || !near(num(o[1]), U2, 0.00051) || !near(num(o[2]), U3, 0.00051) || !near(num(o[3]), -P.P, 0.0051) || cells.length !== 9 || Math.abs(cells.map(num).reduce((x, y) => x + y, 0)) > 0.051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + cells.join(','));
      }
      ok(!bad.length, '§5: K22 = k1 + k2, U2 and U3 from the condensed 2 × 2 system (Cramer, written out here), B1 = −P, nine entries of [K] that add to zero, for five cases: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n6');
      ok(o.join(' ') === '9.375 17.50 −20.00 437.5' && /12\.5% low/.test(await txt(page, 'mini-n6')), '§6 Worked Example 2.1: U3 = 9.375 × 10⁻⁶ m, EA du/dx = 17.5 kN (12.5% low), b1 = −20 kN, σ = 437.5 kN/m²: ' + o.join(' '));
      await set(page, 'mini-n6', { n: 4 }); o = await outs(page, 'mini-n6'); ok(o[1] === '18.75' && o[0] === '9.375' && o[2] === '−20.00', '§6 four elements: EA du/dx = 18.75 kN, half the error; the tip and the reaction unchanged: ' + o.join(' '));
      bad = [];
      for (const P of [{ n: 1, P: 10, q: 2 }, { n: 2, P: 0, q: 4 }, { n: 4, P: 20, q: 0.5 }, { n: 8, P: 7, q: 3.5 }, { n: 8, P: 10, q: 2 }, { n: 4, P: 5, q: 0 }]) {
        await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const Le = L / P.n, uL = 1e6 * (P.P * L + P.q * L * L / 2) / EA, F1 = P.P + P.q * (L - Le / 2);
        if (!near(num(o[0]), uL, 0.00051) || !near(num(o[1]), F1, 0.0051) || !near(num(o[2]), -(P.P + P.q * L), 0.0051) || !near(num(o[3]), F1 / 0.04, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§6: the assembled solution gives the exact u(L) of (1.4), the exact force at the midpoint of element 1 and the exact reaction, for six meshes and loads: ' + bad.join(' ; '));
    }
  },
  '1d-03-beam': {
    where: 'mini-n1:bm-exact mini-n2:bm-hermite mini-n4:bm-load mini-n5:bm-assem mini-n6:bm-recover',
    phone: [['mini-n4', { load: 'pt' }]],
    bm: { set: ['mini-n5', { L1: 2, L2: 2 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n1').textContent) && /tepat pada setiap mesh/.test(document.querySelector('#mini-n6 .mout').textContent) },
    async body(page) {
      const EI = 26660, L = 4;
      const M = (P, q, x) => P * (L - x) + q * (L - x) ** 2 / 2, V = (P, q, x) => -P - q * (L - x), w = (P, q, x) => (P * (L * x * x / 2 - x ** 3 / 6) + q * (L * L * x * x / 4 - L * x ** 3 / 6 + x ** 4 / 24)) / EI;
      const H = (t, Le) => [1 - 3 * t * t + 2 * t ** 3, Le * (t - 2 * t * t + t ** 3), 3 * t * t - 2 * t ** 3, Le * (-t * t + t ** 3)];
      let o = await outs(page, 'mini-n1');
      ok(o.join(' | ') === '−2.101 | −14.00 | 9.00 | 13.00 · 36.00', '§1 Worked Example 3.1 at x = 2 m: w = −2.101 × 10⁻³ m, M = −14 kN m, V = 9 kN; reactions 13 kN and 36 kN m: ' + o.join(' | '));
      await set(page, 'mini-n1', { x: 4 }); o = await outs(page, 'mini-n1'); ok(o[0] === '−6.402' && o[1] === '0.00' && o[2] === '5.00', '§1 at the tip: w = −6.402 × 10⁻³ m, M = 0, V = 5 kN: ' + o.join(' | '));
      let bad = [];
      for (const P of [{ P: -5, q: -2, x: 2 }, { P: 0, q: -4, x: 0 }, { P: -10, q: 0, x: 3.25 }, { P: -7, q: -1.5, x: 0.75 }, { P: -3, q: -3.5, x: 4 }]) {
        await set(page, 'mini-n1', P); o = await outs(page, 'mini-n1');
        // the exact solution must satisfy EI d²w/dx² = M: checked here by a central difference of w
        const h = 1e-3, xx = Math.min(L - h, Math.max(h, P.x)), d2 = EI * (w(P.P, P.q, xx + h) - 2 * w(P.P, P.q, xx) + w(P.P, P.q, xx - h)) / (h * h);
        if (!near(num(o[0]), 1e3 * w(P.P, P.q, P.x), 0.00051) || !near(num(o[1]), M(P.P, P.q, P.x), 0.0051) || !near(num(o[2]), V(P.P, P.q, P.x), 0.0051) || !near(d2, M(P.P, P.q, xx), 1e-3) || o[3] !== [V(P.P, P.q, 0), -M(P.P, P.q, 0)].map(v => v.toFixed(2)).join(' · ')) bad.push(JSON.stringify(P) + ': ' + o.join(' | ') + ' d2=' + d2);
      }
      ok(!bad.length, '§1: w, M = EI d²w/dx² (central difference, written out here) and V of (3.52), and the reactions, at five states: ' + bad.join(' ; '));
      o = await outs(page, 'mini-n2');
      ok(o[0] === '0.500 · 0.500 · 0.500 · −0.500' && o[1] === '1.000' && o[2] === '−2.051' && o[3] === '−2.101', '§2 at mid-length: N2 = L/8 = 0.5 m for L = 4 m (quick check 2); one cubic gives −2.051 against the exact −2.101 × 10⁻³ m: ' + o.join(' | '));
      await set(page, 'mini-n2', { t: 1 }); o = await outs(page, 'mini-n2'); ok(o[0] === '0.000 · 0.000 · 1.000 · 0.000' && o[2] === '−6.402' && o[3] === '−6.402', '§2 at node 2: N3 = 1, the others 0, w = the nodal value: ' + o.join(' | '));
      bad = [];
      const dH = [0, 0, w(-5, -2, 4), (-5 * (16 - 8) - 2 * (32 - 32 + 64 / 6)) / EI];
      for (const t of [0, 0.1, 0.35, 0.5, 0.8, 0.95]) {
        await set(page, 'mini-n2', { t, i: 1 + Math.round(t * 3) }); o = await outs(page, 'mini-n2'); const N = H(t, 4), wh = N.reduce((a, v, i) => a + v * dH[i], 0);
        // the error of the Hermite interpolant of the exact quartic is q x²(L − x)²/24EI
        if (o[0] !== N.map(v => v.toFixed(3).replace('-', '−').replace(/^−0\.000$/, '0.000')).join(' · ') || o[1] !== '1.000' || !near(num(o[2]), 1e3 * wh, 0.00051) || !near(num(o[3]), 1e3 * w(-5, -2, 4 * t), 0.00051) || !near(w(-5, -2, 4 * t) - wh, -2 * (4 * t) ** 2 * (4 - 4 * t) ** 2 / (24 * EI), 1e-12)) bad.push(t + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: N1 … N4 of (3.18)–(3.19), N1 + N3 = 1, w = N_i d_i and the exact w at six points; the gap is q x²(L − x)²/24EI: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { load: 'uni', mag: -10, L: 3 }); o = await outs(page, 'mini-n4');
      ok(o.join(' | ') === '−15.00 · −15.00 | −7.50 · 7.50 | −30.00 | −45.00', '§4 quick check 4: q = −10 kN/m on 3 m gives q4 = +7.5 kN m; total −30 kN, moment −45 kN m: ' + o.join(' | '));
      await set(page, 'mini-n4', { mag: -2, L: 2 }); o = await outs(page, 'mini-n4'); ok(o[0] === '−2.00 · −2.00' && o[1] === '−0.67 · 0.67', '§4 the element of Worked Example 3.1: −2, −0.67, −2, 0.67, (3.54): ' + o.join(' | '));
      await set(page, 'mini-n4', { load: 'pt', mag: -8, L: 2, a: 0.5 }); o = await outs(page, 'mini-n4'); ok(o[0] === '−4.00 · −4.00' && o[1] === '−2.00 · 2.00', '§4 the new quick check: P = −8 kN at mid-length of 2 m gives {−4, −2, −4, +2}: ' + o.join(' | '));
      await set(page, 'mini-n4', { a: 1 }); o = await outs(page, 'mini-n4'); ok(o[0] === '0.00 · −8.00' && o[1] === '0.00 · 0.00', '§4 a point load on node 2 goes to node 2 alone, no couples: ' + o.join(' | '));
      bad = [];
      for (const P of [{ load: 'uni', mag: -7, L: 4.5 }, { load: 'pt', mag: -20, L: 6, a: 0.25 }, { load: 'pt', mag: -3, L: 1.5, a: 0.8 }, { load: 'uni', mag: -1, L: 1 }, { load: 'pt', mag: -11, L: 3, a: 0.05 }]) {
        await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4');
        // q_i = ∫ q N_i dx by Simpson's rule with 400 strips (uniform load), or P N_i(a) (point load)
        const qi = P.load === 'uni' ? [0, 1, 2, 3].map(i => { let I = 0; const N = 400; for (let k = 0; k <= N; k++) I += (k === 0 || k === N ? 1 : k % 2 ? 4 : 2) * P.mag * H(k / N, P.L)[i]; return I * P.L / N / 3; }) : H(P.a, P.L).map(v => P.mag * v);
        const f = o[0].split(' · ').map(num), c = o[1].split(' · ').map(num), tot = P.load === 'uni' ? P.mag * P.L : P.mag, mom = P.load === 'uni' ? P.mag * P.L * P.L / 2 : P.mag * P.a * P.L;
        if (!near(f[0], qi[0], 0.0051) || !near(c[0], qi[1], 0.0051) || !near(f[1], qi[2], 0.0051) || !near(c[1], qi[3], 0.0051) || !near(num(o[2]), tot, 0.0051) || !near(num(o[3]), mom, 0.0051) || !near(qi[0] + qi[2], tot, 1e-9) || !near(qi[1] + qi[3] + P.L * qi[2], mom, 1e-9)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§4: the four nodal loads (Simpson, or P N_i(a), written out here) and the two checks of the notes for five loads: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { L1: 2, L2: 2 }); o = await outs(page, 'mini-n5');
      ok(o.join(' ') === '8.00 0.00 10.66', '§5 Worked Example 3.1: K33 = 8.00, K34 = 0, K44 = 10.66 × 10⁴: ' + o.join(' '));
      bad = [];
      for (const P of [{ L1: 1, L2: 4 }, { L1: 3.5, L2: 1.5 }, { L1: 4, L2: 4 }, { L1: 2.5, L2: 2 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5');
        if (!near(num(o[0]), 12 * EI * (1 / P.L1 ** 3 + 1 / P.L2 ** 3) / 1e4, 0.0051) || !near(num(o[1]), 6 * EI * (1 / P.L2 ** 2 - 1 / P.L1 ** 2) / 1e4, 0.0051) || !near(num(o[2]), 4 * EI * (1 / P.L1 + 1 / P.L2) / 1e4, 0.0051) || (P.L1 === P.L2) !== (o[1] === '0.00')) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§5: K33, K34 and K44 from (3.43) for four pairs of lengths; K34 = 0 only for equal lengths: ' + bad.join(' ; '));
      await set(page, 'mini-n6', { n: 2, P: -5, q: -2 }); o = await outs(page, 'mini-n6');
      ok(o.join(' ') === '−35.33 −36.00 11.00 13.00', '§6 two elements, as in the notes: EI d²w/dx² = −35.33 against −b2 = −36 kN m; EI d³w/dx³ = 11 against b1 = 13 kN: ' + o.join(' '));
      const mesh = {}; for (const n of [1, 2, 4, 8]) { await set(page, 'mini-n6', { n }); mesh[n] = (await outs(page, 'mini-n6'))[0]; }
      ok(mesh[1] === '−33.33' && mesh[4] === '−35.83' && mesh[8] === '−35.96', '§6 the mesh list of the notes: −33.33, −35.33, −35.83, −35.96 for 1, 2, 4, 8 elements: ' + JSON.stringify(mesh));
      bad = [];
      for (const P of [{ n: 1, P: -5, q: -2 }, { n: 2, P: 0, q: -4 }, { n: 4, P: -10, q: -0.5 }, { n: 8, P: -7, q: -3.5 }, { n: 4, P: -6, q: 0 }, { n: 8, P: -5, q: -2 }]) {
        await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const Le = L / P.n;
        if (!near(num(o[0]), M(P.P, P.q, 0) - P.q * Le * Le / 12, 0.0051) || !near(num(o[1]), M(P.P, P.q, 0), 0.0051) || !near(num(o[2]), V(P.P, P.q, Le / 2), 0.0051) || !near(num(o[3]), V(P.P, P.q, 0), 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§6: the assembled solution gives EI d²w/dx² at x = 0 equal to M(0) − qL_e²/12, EI d³w/dx³ = the exact shear at the middle of element 1, and exact end forces, for six meshes and loads: ' + bad.join(' ; '));
    }
  },
  '1d-04-truss': {
    where: 'mini-n2:tr-cs mini-n3:tr-k mini-n4:tr-map mini-n5:tr-solve mini-n6:tr-forces',
    bm: { set: ['mini-n6', { Px: 0, Py: -10, h: 5 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /member force mengimbangi load/.test(document.querySelector('#mini-n6 .mout').textContent) },
    async body(page) {
      const EA = 8e6;
      let o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '5.0000 | 0.6000 · 0.8000 | 53.1 | 0.6000', '§2 quick check 2: (1, 1) to (4, 5) gives L = 5, c = 0.6, s = 0.8; 1 mm along x is 0.6 mm along the member: ' + o.join(' | '));
      await set(page, 'mini-n2', { dx: -4, dy: 5, dir: 'y' }); o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '6.4031 | −0.6247 · 0.7809 | 128.7 | 0.7809', '§2 element 2 of Worked Example 4.1: L = √41 = 6.4031 m, c = −0.6247, s = 0.7809, β = 128.7°: ' + o.join(' | '));
      await set(page, 'mini-n2', { dx: 0, dy: 0 }); ok(/coincide/.test(await txt(page, 'mini-n2')), '§2 Δx = Δy = 0: no member, said on the page');
      let bad = [];
      for (const P of [{ dx: 3, dy: 4, dir: 'x' }, { dx: -5, dy: -0.5, dir: 'y' }, { dx: 0, dy: -2.5, dir: 'x' }, { dx: 4.5, dy: 0, dir: 'y' }, { dx: -1.5, dy: 3, dir: 'x' }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const L = Math.hypot(P.dx, P.dy), c = P.dx / L, s = P.dy / L, cs = o[1].split(' · ').map(num);
        if (!near(num(o[0]), L, 0.000051) || !near(cs[0], c, 0.000051) || !near(cs[1], s, 0.000051) || !near(num(o[3]), P.dir === 'x' ? c : s, 0.000051) || !near(Math.cos(num(o[2]) * Math.PI / 180), c, 2e-3)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: L, c, s and β from the coordinates and u′ = c u + s v, (4.1), for five members: ' + bad.join(' ; '));
      const cells = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text.sm')].filter(t => !t.classList.contains('mu')).map(t => t.textContent), id);
      await set(page, 'mini-n3', { beta: 90 }); let k = await cells('mini-n3');
      ok(k.join(' ') === '0.000 0.000 0.000 0.000 0.000 1.000 0.000 −1.000 0.000 0.000 0.000 0.000 0.000 −1.000 0.000 1.000', '§3 quick check 3: a vertical member has only k22, k24, k42, k44: ' + k.join(' '));
      await set(page, 'mini-n3', { beta: 128.7 }); k = await cells('mini-n3');
      ok([0, 1, 2, 3].map(j => (12.5 * num(k[j])).toFixed(2)).join(' ') === '4.89 -6.10 -4.89 6.10', '§3 element 2: row 1 × EA/L = (4.89, −6.10, −4.89, 6.10) × 10⁵, (4.23): ' + k.slice(0, 4).join(' '));
      bad = [];
      for (const beta of [0, 30, 45, 77, 135, 180]) {
        await set(page, 'mini-n3', { beta }); k = (await cells('mini-n3')).map(num); const c = Math.cos(beta * Math.PI / 180), s = Math.sin(beta * Math.PI / 180);
        // [k] = [T]ᵀ[k′][T] multiplied out here, entry by entry
        const T = [[c, s, 0, 0], [0, 0, c, s]], kp = [[1, -1], [-1, 1]], ref = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let v = 0; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) v += T[a][i] * kp[a][b] * T[b][j]; ref.push(v); }
        if (k.length !== 16 || k.some((v, i) => !near(v, ref[i], 0.00051))) bad.push(beta + ': ' + k.join(' '));
      }
      ok(!bad.length, '§3: the sixteen entries equal [T]ᵀ[k′][T] multiplied out in the test, at six angles: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { i: 2, j: 4, a: 3, b: 1 }); o = await outs(page, 'mini-n4');
      ok(o[0] === '3 · 4 · 7 · 8' && /K73/.test((await txt(page, 'mini-n4')).replace(/\s/g, '')), '§4 quick check 4: an element from node 2 to node 4 has dofs 3, 4, 7, 8 and its k31 goes to K73: ' + o.join(' | '));
      await set(page, 'mini-n4', { i: 3, j: 3 }); ok(/two different nodes/.test(await txt(page, 'mini-n4')), '§4 the same node twice is refused');
      bad = [];
      for (const P of [{ i: 1, j: 2, a: 1, b: 1 }, { i: 4, j: 1, a: 2, b: 3 }, { i: 3, j: 4, a: 4, b: 4 }, { i: 2, j: 3, a: 1, b: 4 }]) {
        await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const d = [2 * P.i - 1, 2 * P.i, 2 * P.j - 1, 2 * P.j], shown = (await txt(page, 'mini-n4')).replace(/\s/g, '');
        const n = await page.evaluate(() => [document.querySelectorAll('#mini-n4 svg rect.block').length, document.querySelectorAll('#mini-n4 svg rect.baracc').length]);
        if (o[0] !== d.join(' · ') || !shown.includes('K' + d[P.a - 1] + d[P.b - 1] + 'row' + d[P.a - 1] + ',column' + d[P.b - 1]) || n[0] !== 15 || n[1] !== 1) bad.push(JSON.stringify(P) + ': ' + o.join(' | ') + ' ' + n);
      }
      ok(!bad.length, '§4: dofs 2i − 1, 2i, 2j − 1, 2j and the place of k_ab, sixteen cells shaded, for four elements: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { Px: 0, Py: -10, h: 5 }); o = await outs(page, 'mini-n5');
      ok(o.join(' | ') === '−4.00 | −22.58 | −6.25 | 8.00 · 10.00 · −8.00', '§5 Worked Example 4.1 with exact coordinates: U3 = −4.00, U4 = −22.58, U6 = −6.25 × 10⁻⁶ m (notes, with L2 = 6.4 m: −4.01, −22.6, −6.25); reactions 8, 10, −8 kN: ' + o.join(' | '));
      await set(page, 'mini-n6', { Px: 0, Py: -10, h: 5 }); o = await outs(page, 'mini-n6');
      ok(o.join(' | ') === '−8.00 | 12.81 | −10.00 | 0.00 · 0.00' && /320\.2 kN\/m²/.test(await txt(page, 'mini-n6')), '§6 Worked Example 4.1: N = −8.00, +12.81, −10.00 kN (notes: −8.01, +12.81, −10); joint 2 in equilibrium: ' + o.join(' | '));
      bad = [];
      for (const P of [{ Px: 0, Py: -10, h: 5 }, { Px: 12, Py: 0, h: 3 }, { Px: -7, Py: 15, h: 7 }, { Px: 20, Py: -20, h: 4.5 }, { Px: -3, Py: -1, h: 6 }]) {
        await set(page, 'mini-n5', P); await set(page, 'mini-n6', P); const u = (await outs(page, 'mini-n5')), f = (await outs(page, 'mini-n6')), B = u[3].split(' · ').map(num);
        // the method of joints, written out here: joint 2, joint 3, joint 1; then displacements by the unit-load method
        const L2 = Math.hypot(4, P.h), N2 = -P.Py * L2 / P.h, N1 = P.Px + 4 * P.Py / P.h, N3 = P.Py, B5 = 4 * P.Py / P.h, B1 = -N1, B2 = -N3;
        const U3 = N1 * 4 / EA, U6 = N3 * P.h / EA, n1 = 4 / P.h, n2 = -L2 / P.h, n3 = 1, U4 = (N1 * n1 * 4 + N2 * n2 * L2 + N3 * n3 * P.h) / EA;
        if (!near(num(f[0]), N1, 0.0051) || !near(num(f[1]), N2, 0.0051) || !near(num(f[2]), N3, 0.0051) || f[3] !== '0.00 · 0.00' || !near(B[0], B1, 0.0051) || !near(B[1], B2, 0.0051) || !near(B[2], B5, 0.0051) || !near(num(u[0]), 1e6 * U3, 0.0051) || !near(num(u[1]), 1e6 * U4, 0.0051) || !near(num(u[2]), 1e6 * U6, 0.0051)) bad.push(JSON.stringify(P) + ': ' + u.join(' | ') + ' // ' + f.join(' | ') + ' ref ' + [N1, N2, N3, 1e6 * U3, 1e6 * U4, 1e6 * U6].map(v => v.toFixed(2)));
      }
      ok(!bad.length, '§5, §6: the assembled solution equals the method of joints (member forces, reactions) and the unit-load method (U3, U4, U6), written out here, for five trusses: ' + bad.join(' ; '));
    }
  },
  '1d-05-frame': {
    where: 'mini-n2:fr-load mini-n3:fr-T mini-n4:fr-solve mini-n5:fr-nvm mini-n6:fr-portal',
    bm: { set: ['mini-n4', { H: 10, q: -5, h: 5 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /statik dipenuhi/.test(document.querySelector('#mini-n4 .mout').textContent) },
    async body(page) {
      const EI = 200e6 * 1.333e-4, EA = 200e6 * 0.04;
      let o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '0.00 · 0.00 | −24.00 · −24.00 | −24.00 · 24.00', '§2 quick check 2: 8 kN/m down on 6 m gives q′2 = −24 kN and q′3 = −24 kN m: ' + o.join(' | '));
      await set(page, 'mini-n2', { q: -5, qx: 0, L: 4 }); o = await outs(page, 'mini-n2'); ok(o[1] === '−10.00 · −10.00' && o[2] === '−6.67 · 6.67', '§2 the beam of Worked Example 4.2: qL/2 = −10 kN, qL²/12 = −6.67 kN m: ' + o.join(' | '));
      let bad = [];
      for (const P of [{ q: -10, qx: 6, L: 8 }, { q: 0, qx: 2.5, L: 3 }, { q: -3.5, qx: 0.5, L: 2 }]) {
        await set(page, 'mini-n2', P); o = (await outs(page, 'mini-n2')).map(t => t.split(' · ').map(num));
        if (!near(o[0][0], P.qx * P.L / 2, 0.0051) || !near(o[0][1], P.qx * P.L / 2, 0.0051) || !near(o[1][0], P.q * P.L / 2, 0.0051) || !near(o[1][1], P.q * P.L / 2, 0.0051) || !near(o[2][0], P.q * P.L ** 2 / 12, 0.0051) || !near(o[2][1], -P.q * P.L ** 2 / 12, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: the six entries of (4.44) for three loads: ' + bad.join(' ; '));
      const cells = () => page.evaluate(() => [...document.querySelectorAll('#mini-n3 svg text.sm')].filter(t => !t.classList.contains('mu')).map(t => t.textContent));
      await set(page, 'mini-n3', { beta: 90 }); o = await outs(page, 'mini-n3');
      ok(o[0] === '2.56' && o[1] === '1600.00' && o[2] === '−6.40 · 0.00' && o[3] === '21.33', '§3 the column of Worked Example 4.2: k11 = 2.56, k22 = 1600, k13 = −6.40 (× 10³), (4.56): ' + o.join(' | '));
      bad = [];
      for (const beta of [0, 30, 45, 90, 135, 180]) {
        await set(page, 'mini-n3', { beta }); const k = (await cells()).map(num), c = Math.cos(beta * Math.PI / 180), s = Math.sin(beta * Math.PI / 180), a = EA / 5 / 1e3, b = 12 * EI / 125 / 1e3, c6 = 6 * EI / 25 / 1e3, d = 4 * EI / 5 / 1e3;
        // the node-1 block of [T]ᵀ[k′][T], multiplied out by hand
        const ref = [c * c * a + s * s * b, c * s * (a - b), -s * c6, c * s * (a - b), s * s * a + c * c * b, c * c6, -s * c6, c * c6, d];
        if (k.length !== 9 || k.some((v, i) => !near(v, ref[i], 0.0051))) bad.push(beta + ': ' + k.join(' '));
      }
      ok(!bad.length, '§3: the nine entries of the block equal [T]ᵀ[k′][T] multiplied out by hand in the test, at six angles: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { H: 10, q: -5, h: 5 }); o = await outs(page, 'mini-n4');
      ok(o.join(' | ') === '76.2 · −155.4 | 5.25 · −5.26 | 0.49 · 8.42 | −10.49 · 11.58 · −8.79 | 0.00 · 0.00 · 0.00', '§4 Worked Example 4.2: D3 = 7.62 × 10⁻⁵, D6 = −1.55 × 10⁻⁴, D4 = 5.25 × 10⁻⁶, D5 = −5.26 × 10⁻⁶; B = 0.49, 8.42, −10.49, 11.58, −8.79: ' + o.join(' | '));
      await set(page, 'mini-n5', { H: 10, q: -5, h: 5 }); o = await outs(page, 'mini-n5');
      ok(o[0] === '−2.47' && o[1] === '4.62' && o[2] === '−8.79' && /1\.684 m/.test(await txt(page, 'mini-n5')), '§5 Worked Example 4.2: M = −2.47 at the knee, 4.62 at 1.684 m, −8.79 kN m at the clamp: ' + o.join(' | '));
      bad = [];
      for (const P of [{ H: 0, q: -5, h: 5 }, { H: 20, q: 0, h: 3 }, { H: 7, q: -10, h: 6 }, { H: 13, q: -2.5, h: 4.5 }]) {
        await set(page, 'mini-n4', P); await set(page, 'mini-n5', P); const u = await outs(page, 'mini-n4'), f = await outs(page, 'mini-n5'), B12 = u[2].split(' · ').map(num), B789 = u[3].split(' · ').map(num), NV = f[3].split(' · ').map(num);
        // statics written out here: the whole frame; the column cut at the knee (pinned base, no load on it); the beam cut at its ends
        const Mk = -B12[0] * P.h, Mc = Mk + B12[1] * 4 + P.q * 16 / 2;
        if (!near(B12[0] + B789[0] + P.H, 0, 0.011) || !near(B12[1] + B789[1] + P.q * 4, 0, 0.011) || u[4] !== '0.00 · 0.00 · 0.00' || !near(num(f[0]), Mk, 0.03) || !near(num(f[2]), Mc, 0.06) || !near(num(f[2]), B789[2], 0.0051) || !near(NV[0], -B12[1], 0.0051) || !near(NV[1], -B12[0], 0.0051)) bad.push(JSON.stringify(P) + ': ' + u.join(' | ') + ' // ' + f.join(' | '));
      }
      ok(!bad.length, '§4, §5: reactions balance the loads; the knee moment is −B1 h, the clamp moment follows from the beam’s statics and equals B9; column N = −B2 and V = −B1, for four frames: ' + bad.join(' ; '));
      await set(page, 'mini-n6', { rb: 2, h: 5, H: 10 }); o = await outs(page, 'mini-n6');
      ok(o.join(' ') === '2.500 13.28 11.72 2.320', '§6 the portal of the notes: ρ = 2.5, 13.28 and 11.72 kN m, sway 2.320 × 10⁻³ m: ' + o.join(' '));
      bad = [];
      for (const P of [{ rb: 0.1, h: 3, H: 5 }, { rb: 10, h: 6, H: 20 }, { rb: 1, h: 4, H: 12 }, { rb: 4.5, h: 5.5, H: 8 }]) {
        await set(page, 'mini-n6', P); o = (await outs(page, 'mini-n6')).map(num); const rho = P.rb * P.h / 4, m = P.H * P.h / 2;
        if (!near(o[0], rho, 0.00051) || !near(o[1], m * (1 + 3 * rho) / (1 + 6 * rho), 0.0051) || !near(o[2], m * 3 * rho / (1 + 6 * rho), 0.0051) || !near(o[1] + o[2], m, 0.011) || !near(o[3], 1e3 * P.H * P.h ** 3 * (2 + 3 * rho) / (12 * EI * (1 + 6 * rho)), 0.00051) || o[2] > m / 2 + 0.006 || o[1] < m / 2 - 0.006) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§6: the slope-deflection formulas of the notes; base + top = Hh/2, the top never above Hh/4 and the base never below it, for four portals: ' + bad.join(' ; '));
    }
  },
  '1d-06-buckling': {
    where: 'mini-n2:bk-euler mini-n3:bk-kg mini-n4:bk-amp mini-n5:bk-mesh mini-n6:bk-K',
    bm: { set: ['mini-n5', { n: 2, mode: 1 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /sentiasa dari atas/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      const EI = 200e6 * 0.2 ** 4 / 12, n0 = t => parseFloat(String(t).replace(/\s/g, '').replace(/−/g, '-').replace(/^[+×]/, ''));
      let o = await outs(page, 'mini-n2');
      ok(n0(o[0]) === 16449.3 && !/ /.test(o[0]) && o[1] === '1' && o[2] === '4.000', '§2 the column of Worked Example 5.2: P1 = π²EI/L² = 16 449.3 kN: ' + o.join(' | '));
      let bad = [];
      for (const P of [{ n: 2, L: 4 }, { n: 3, L: 4 }, { n: 4, L: 8 }, { n: 1, L: 2 }, { n: 2, L: 6.5 }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const ref = P.n ** 2 * Math.PI ** 2 * EI / P.L ** 2;
        if (!near(n0(o[0]), ref, ref < 1e5 ? 0.051 : 0.51) || o[1] !== String(P.n * P.n) || !near(n0(o[2]), P.L / P.n, 0.00051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: P_n = n²π²EI/L² (65 797 and 148 044 kN for modes 2 and 3) for five columns: ' + bad.join(' ; '));
      const cells = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text.sm')].filter(t => !t.classList.contains('mu')).map(t => t.textContent), id);
      await set(page, 'mini-n3', { L: 2 }); o = await outs(page, 'mini-n3'); let k = (await cells('mini-n3')).map(num);
      ok(o.join(' | ') === '0.6000 | 0.1000 | 0.2667 · −0.0667' && k.length === 16, '§3 the element of Worked Example 5.2, (5.85): 0.6, 0.1, 0.2667, −0.0667: ' + o.join(' | '));
      bad = [];
      const H1 = (t, L) => [(-6 * t + 6 * t * t) / L, 1 - 4 * t + 3 * t * t, (6 * t - 6 * t * t) / L, -2 * t + 3 * t * t];   // dN_i/dx of the Hermite functions
      for (const L of [1, 2, 3, 4.5, 6]) {
        await set(page, 'mini-n3', { L }); k = (await cells('mini-n3')).map(num);
        // k_Gij = ∫ (dN_i/dx)(dN_j/dx) dx by Simpson's rule with 200 strips, written out here
        const ref = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let I = 0; const N = 200; for (let q = 0; q <= N; q++) { const h = H1(q / N, L); I += (q === 0 || q === N ? 1 : q % 2 ? 4 : 2) * h[i] * h[j]; } ref.push(I * L / N / 3); }
        if (k.length !== 16 || k.some((v, i) => !near(v, ref[i], 0.000051))) bad.push(L + ': ' + k.join(' '));
      }
      ok(!bad.length, '§3: the sixteen entries equal ∫ (dN_i/dx)(dN_j/dx) dx (Simpson, written out here) for five lengths (L = 3 m: quick check 3): ' + bad.join(' ; '));
      o = await outs(page, 'mini-n4'); ok(o[0] === '5.00' && o[1] === '20', '§4 quick check 4: at 0.8 P_cr the deflection is 5 times as large, 20% of the stiffness is left: ' + o.join(' | '));
      bad = []; for (const r of [0, 0.5, 0.95, 0.98]) { await set(page, 'mini-n4', { r }); o = await outs(page, 'mini-n4'); if (!near(num(o[0]), 1 / (1 - r), 0.0051)) bad.push(r + ': ' + o[0]); }
      ok(!bad.length, '§4: 1/(1 − P/P_cr) = 1, 2, 20, 50, the last row of the table in the notes: ' + bad.join(' ; '));
      const T53 = { 1: [20000, 100000], 2: [16573.1, 80000, 214538, 400000], 4: [16458, 66292, 152974, 320000], 8: [16450, 65831, 148414, 265169] };
      bad = [];
      for (const n of [1, 2, 4, 8]) for (let m = 1; m <= T53[n].length; m++) {
        await set(page, 'mini-n5', { n, mode: m }); o = await outs(page, 'mini-n5'); const ex = m * m * Math.PI ** 2 * EI / 16;
        if (!near(n0(o[0]), T53[n][m - 1], T53[n][m - 1] < 1e5 && n === 2 ? 0.06 : 0.6) || !near(n0(o[1]), ex, ex < 1e5 ? 0.051 : 0.51) || !near(n0(o[2]), 100 * (n0(o[0]) - ex) / ex, 0.006) || n0(o[0]) < ex) bad.push(n + '/' + m + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§5: the roots found in the browser equal Table 5.3 of the notes for 2, 4 and 8 elements (and 12EI/L², 60EI/L² for one), all above the exact loads: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { n: 1, mode: 3 }); ok(/two modes only/.test(await txt(page, 'mini-n5')), '§5 one element has two modes only, said on the page');
      await set(page, 'mini-n5', { n: 2, mode: 1 }); o = await outs(page, 'mini-n5'); ok(n0(o[0]) === 16573.1 && o[2] === '+0.75', '§5 Worked Example 5.2: P1 = 16 573.1 kN, 0.75% above Euler: ' + o.join(' | '));
      await set(page, 'mini-n6', { e: 'ff', L: 6 }); o = await outs(page, 'mini-n6');
      ok(o[0] === '2.000' && o[1] === '12.00' && /× 0\.25/.test(await txt(page, 'mini-n6')), '§6 quick check 6: a 6 m fixed–free column has L_eff = 12 m and a quarter of the pinned load: ' + o.join(' | '));
      bad = [];
      for (const [e, K] of [['pp', 1], ['ff', 2], ['fp', 0.699], ['fx', 0.5]]) for (const L of [2, 4, 7.5]) {
        await set(page, 'mini-n6', { e, L }); o = await outs(page, 'mini-n6'); const ref = Math.PI ** 2 * EI / (K * L) ** 2;
        if (!near(num(o[0]), K, 0.00051) || !near(num(o[1]), K * L, 0.0051) || !near(n0(o[2]), ref, ref < 1e5 ? 0.051 : 0.51)) bad.push(e + ' ' + L + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§6: K = 1, 2, 0.699, 0.5 and P_cr = π²EI/(KL)² for twelve columns: ' + bad.join(' ; '));
    }
  },
  '1d-07-vibration': {
    where: 'mini-n1:vb-sdof mini-n2:vb-bar mini-n3:vb-mass mini-n4:vb-barfe mini-n5:vb-beam',
    bm: { set: ['mini-n5', { n: 2, mode: 1 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n1').textContent) && /sentiasa dari atas/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      const c = Math.sqrt(200e6 / 76), n0 = t => parseFloat(String(t).replace(/−/g, '-').replace(/^\+/, ''));
      let o = await outs(page, 'mini-n1');
      ok(o.join(' ') === '400.0 20.00 3.183 0.314', '§1 quick check 1: λ = 400 s⁻² gives ω = 20 rad/s, f = 3.183 Hz, T = 0.314 s: ' + o.join(' '));
      let bad = [];
      for (const P of [{ k: 1600, m: 0.5 }, { k: 100, m: 8 }, { k: 750, m: 3.5 }]) { await set(page, 'mini-n1', P); o = (await outs(page, 'mini-n1')).map(num); const w = Math.sqrt(P.k / P.m); if (!near(o[0], P.k / P.m, 0.051) || !near(o[1], w, 0.0051) || !near(o[2], w / 2 / Math.PI, 0.00051) || !near(o[3], 2 * Math.PI / w, 0.00051)) bad.push(JSON.stringify(P) + ': ' + o.join(' ')); }
      ok(!bad.length, '§1: ω = √(k/m), f = ω/2π, T = 1/f for three systems: ' + bad.join(' ; '));
      bad = [];
      for (const [n, ref] of [[1, 637.04], [2, 1911.13], [3, 3185.21]]) { await set(page, 'mini-n2', { n, L: 4 }); o = await outs(page, 'mini-n2'); if (!near(num(o[0]), ref, 0.0051) || o[2] !== String(2 * n - 1)) bad.push(n + ': ' + o.join(' ')); }
      await set(page, 'mini-n2', { n: 2, L: 6.5 }); o = await outs(page, 'mini-n2'); if (!near(num(o[0]), 3 * Math.PI * c / 13, 0.0051) || !near(num(o[1]), 3 * c / 26, 0.0051)) bad.push('L = 6.5: ' + o.join(' '));
      ok(!bad.length, '§2: ω_n = (2n − 1)πc/2L: 637.04, 1911.13, 3185.21 rad/s for L = 4 m, as in the notes: ' + bad.join(' ; '));
      await set(page, 'mini-n3', { mt: 6, kind: 'con' }); o = await outs(page, 'mini-n3');
      ok(o[0] === '2.000 · 1.000' && o[1] === '6.000' && o[2] === '1.732 c/L' && /\+10\.3%/.test(await txt(page, 'mini-n3')), '§3 quick check 3: ρAL = 6 t gives m11 = 2, m12 = 1 t; one element then gives √3 c/L, +10.3%: ' + o.join(' | '));
      await set(page, 'mini-n3', { kind: 'lum', mt: 9.5 }); o = await outs(page, 'mini-n3');
      ok(o[0] === '4.750 · 0.000' && o[1] === '9.500' && o[2] === '1.414 c/L' && /−10\.0%/.test(await txt(page, 'mini-n3')), '§3 lumped: half the mass on each node, the total kept, √2 c/L, 10.0% low: ' + o.join(' | '));
      const BAR = { 1: [702.44], 2: [653.52, 2282.98] }, BEAM = { 2: [20.59, 130.08, 439.94, 1276.91], 4: [20.58, 129.13], 8: [20.58, 128.99] };
      bad = [];
      for (const n of [1, 2]) for (let m = 1; m <= BAR[n].length; m++) { await set(page, 'mini-n4', { n, mode: m }); o = await outs(page, 'mini-n4'); if (!near(num(o[0]), BAR[n][m - 1], 0.0051) || !near(num(o[1]), (2 * m - 1) * Math.PI * c / 8, 0.0051)) bad.push(n + '/' + m + ': ' + o.join(' ')); }
      const e = []; for (const n of [1, 2, 4, 8]) { await set(page, 'mini-n4', { n, mode: 1 }); e.push(n0((await outs(page, 'mini-n4'))[2])); }
      ok(!bad.length && near(e[0], 10.27, 0.011) && near(e[1], 2.59, 0.011) && near(e[2], 0.644, 0.0051) && near(e[3], 0.161, 0.0051), '§4: one and two bar elements equal the hand results of the notes (702.44; 653.52 and 2282.98 rad/s) and the error of ω1 is 10.3, 2.59, 0.644, 0.161 % for 1, 2, 4, 8 elements, the table of §5: ' + bad.join(' ; ') + ' ' + e.join(', '));
      await set(page, 'mini-n4', { n: 1, mode: 2 }); ok(/1 mode only/.test(await txt(page, 'mini-n4')), '§4 one bar element has one mode, said on the page');
      bad = [];
      const exB = [20.58, 128.98, 361.15, 707.72];
      for (const n of [2, 4, 8]) for (let m = 1; m <= BEAM[n].length; m++) { await set(page, 'mini-n5', { n, mode: m }); o = await outs(page, 'mini-n5'); if (!near(num(o[0]), BEAM[n][m - 1], 0.0051) || !near(num(o[1]), exB[m - 1], 0.0051) || num(o[0]) < num(o[1]) - 0.005) bad.push(n + '/' + m + ': ' + o.join(' ')); }
      await set(page, 'mini-n5', { n: 1, mode: 1 }); o = await outs(page, 'mini-n5'); const one1 = num(o[0]); await set(page, 'mini-n5', { n: 1, mode: 2 }); const one2 = num((await outs(page, 'mini-n5'))[0]), sq = Math.sqrt(200e6 * 0.2 ** 4 / 12 / (3.04 * 256));
      ok(!bad.length && near(one1, 3.5327 * sq, 0.0051) && near(one2, 34.807 * sq, 0.011), '§5: the roots found in the browser equal the notes: 20.59, 130.08, 439.94, 1276.91 rad/s with two elements, Table 5.2 for 4 and 8, and 3.5327, 34.807 √(EI/ρAL⁴) for one: ' + bad.join(' ; ') + ' ' + one1 + ' ' + one2);
      await set(page, 'mini-n5', { n: 2, mode: 4 }); o = await outs(page, 'mini-n5'); ok(o[2] === '+80.43' || /^\+80\.4/.test(o[2]), '§5 quick check 5: with two elements ω4 is 80.4% too high: ' + o.join(' '));
    }
  },
  '02-heat-transfer-2': {
    where: 'mini-n2:ht2-k mini-n3:ht2-conn mini-n4:ht2-solve mini-n5:ht2-post',
    bm: { set: ['mini-n4', { qh: 600, k: 300, Tb: 0 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /semua yang dijana/.test(document.querySelector('#mini-n4 .mout').textContent) },
    async body(page) {
      const sv = (a, b, kx, ky) => [b * kx / (3 * a) + a * ky / (3 * b), -b * kx / (3 * a) + a * ky / (6 * b), -b * kx / (6 * a) - a * ky / (6 * b), b * kx / (6 * a) - a * ky / (3 * b)];
      const cells = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text.sm')].filter(t => !t.classList.contains('mu')).map(t => t.textContent), id);
      let o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '200.0 · −50.0 | −100.0 · −50.0 | 0.0 | 37.50', '§2 the element of the text: s = 200, −50, −100, −50 (2.51), row sum 0, load 37.5 (2.52): ' + o.join(' | '));
      let bad = [];
      const dN = (x, y, a, b) => [[-(b - y), b - y, y, -y].map(v => v / (a * b)), [-(a - x), -x, x, a - x].map(v => v / (a * b))];   // ∂N/∂x and ∂N/∂y of the bilinear element
      for (const P of [{ a: 0.5, b: 0.5, kx: 300, ky: 300 }, { a: 2, b: 0.25, kx: 50, ky: 600 }, { a: 0.75, b: 1.5, kx: 450, ky: 100 }, { a: 1, b: 1, kx: 600, ky: 600 }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const k = (await cells('mini-n2')).map(num), s = sv(P.a, P.b, P.kx, P.ky);
        // k_ij = ∫∫ (kx N_i,x N_j,x + ky N_i,y N_j,y) dA by the 2 × 2 Gauss rule, exact for these integrands
        const ref = [], gp = [0.5 - 0.5 / Math.sqrt(3), 0.5 + 0.5 / Math.sqrt(3)];
        for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let I = 0; for (const u of gp) for (const v of gp) { const d = dN(u * P.a, v * P.b, P.a, P.b); I += (P.kx * d[0][i] * d[0][j] + P.ky * d[1][i] * d[1][j]) * P.a * P.b / 4; } ref.push(I); }
        const sh = o[0].split(' · ').concat(o[1].split(' · ')).map(num);
        if (k.length !== 16 || k.some((v, i) => !near(v, ref[i], 0.051)) || sh.some((v, i) => !near(v, s[i], 0.051)) || num(o[2]) !== 0 || !near(num(o[3]), 600 * P.a * P.b / 4, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: s1 … s4 of (2.49) and the sixteen entries against ∫∫ {∂N}ᵀ[E]{∂N} dA by Gauss integration written out in the test, for four elements: ' + bad.join(' ; '));
      const KF = [[200, -50, 0, -50, -100, 0, 0, 0, 0], [-50, 400, -50, -100, -100, -100, 0, 0, 0], [0, -50, 200, 0, -100, -50, 0, 0, 0], [-50, -100, 0, 400, -100, 0, -50, -100, 0], [-100, -100, -100, -100, 800, -100, -100, -100, -100], [0, -100, -50, 0, -100, 400, 0, -100, -50], [0, 0, 0, -50, -100, 0, 200, -50, 0], [0, 0, 0, -100, -100, -100, -50, 400, -50], [0, 0, 0, 0, -100, -50, 0, -50, 200]];
      bad = [];
      for (let I = 1; I <= 9; I++) for (let J = 1; J <= 9; J++) { await set(page, 'mini-n3', { I, J }); o = await outs(page, 'mini-n3'); if (num(o[1]) !== KF[I - 1][J - 1] || (KF[I - 1][J - 1] === 0) !== /none/.test(o[0])) bad.push(I + ',' + J + ': ' + o.join(' | ')); }
      ok(!bad.length, '§3: all 81 entries K_IJ equal the matrix (2.53) typed from the notes; a zero exactly where no element holds both nodes: ' + bad.join(' ; '));
      await set(page, 'mini-n3', { I: 2, J: 5 }); o = await outs(page, 'mini-n3'); ok(o[0] === '1 · 2' && o[1] === '−100', '§3 quick check 3: two elements contribute to K25 = −100: ' + o.join(' | '));
      await set(page, 'mini-n4', { qh: 600, k: 300, Tb: 0 }); o = await outs(page, 'mini-n4');
      ok(o.join(' ') === '0.482 0.621 0.386 600.0', '§4 the plate of the text, (2.55): T2 = 0.482, T3 = 0.621, T5 = 0.386 °C; 600 W/m leaves, all that is generated: ' + o.join(' '));
      await set(page, 'mini-n4', { Tb: 20 }); o = await outs(page, 'mini-n4'); ok(o.join(' ') === '20.482 20.621 20.386 600.0', '§4 the new quick check: held edges at 20 °C lift every free temperature by 20 °C: ' + o.join(' '));
      bad = [];
      for (const P of [{ qh: 1200, k: 100, Tb: 50 }, { qh: 100, k: 600, Tb: 5 }, { qh: 0, k: 250, Tb: 35 }, { qh: 900, k: 450, Tb: 0 }]) {
        await set(page, 'mini-n4', P); o = (await outs(page, 'mini-n4')).map(num); const f = P.qh / 600 * 300 / P.k;
        // the reduced system (2.54) of the notes scales with q_h/k; residual of its first row checked with the shown values
        const t2 = o[0] - P.Tb, t3 = o[1] - P.Tb, t5 = o[2] - P.Tb, res = (400 * t2 - 50 * t3 - 100 * t5 - 100 * t2) * P.k / 300 - 75 * P.qh / 600;
        if (!near(t2, 0.48214 * f, 0.0011) || !near(t3, 0.62143 * f, 0.0011) || !near(t5, 0.38571 * f, 0.0011) || Math.abs(res) > 0.25 * Math.max(1, f) || !near(o[3], P.qh, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' res ' + res);
      }
      ok(!bad.length, '§4: the rise above T̄ scales with q_h/k, the first row of (2.54) is satisfied, and the heat leaving equals q_h × 1 m², for four plates: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { x: 0.3, y: 0.2 }); o = await outs(page, 'mini-n5');
      ok(/^1 · \(0\.30, 0\.20\)/.test(o[0]) && o[1] === '0.24 · 0.36 · 0.24 · 0.16' && o[2] === '0.266', '§5 Activity 6: (0.3, 0.2) lies in element 1, N = 0.24, 0.36, 0.24, 0.16, T = 0.266 °C: ' + o.join(' | '));
      await set(page, 'mini-n5', { x: 0.8, y: 0.2 }); o = await outs(page, 'mini-n5'); ok(/^2 · \(0\.30, 0\.20\)/.test(o[0]), '§5 quick check 5: (0.8, 0.2) lies in element 2 with local coordinates (0.3, 0.2): ' + o[0]);
      await set(page, 'mini-n5', { x: 0.75, y: 0.25 }); o = await outs(page, 'mini-n5'); ok(o[3] === '−70.7 · 70.7', '§5 the centroid of element 2: q = (−70.7, +70.7) W/m², as in the notes: ' + o[3]);
      const a5 = (await outs(page, 'mini-n5'))[3]; await set(page, 'mini-n5', { x: 0.95 }); const b5 = (await outs(page, 'mini-n5'))[3]; await set(page, 'mini-n5', { y: 0.45 }); const c5 = (await outs(page, 'mini-n5'))[3];
      ok(a5.split(' · ')[0] === b5.split(' · ')[0] && b5.split(' · ')[0] !== c5.split(' · ')[0], '§5 the new quick check: inside an element q_x does not change along x and does change with y: ' + [a5, b5, c5].join(' | '));
      bad = [];
      const Tn = [0, 0.482143, 0.621429, 0, 0.385714, 0.482143, 0, 0, 0], conn = [[1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 8, 7], [5, 6, 9, 8]];
      for (const P of [{ x: 0.3, y: 0.2 }, { x: 1, y: 0 }, { x: 0.55, y: 0.9 }, { x: 0.1, y: 0.65 }, { x: 0.5, y: 0.5 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const ix = P.x > 0.5 ? 1 : 0, iy = P.y > 0.5 ? 1 : 0, c = conn[2 * iy + ix], xl = P.x - 0.5 * ix, yl = P.y - 0.5 * iy, N = [(0.5 - xl) * (0.5 - yl), xl * (0.5 - yl), xl * yl, yl * (0.5 - xl)].map(v => v / 0.25), T = N.reduce((s, v, i) => s + v * Tn[c[i] - 1], 0);
        if (!near(num(o[2]), T, 0.00051) || o[1] !== N.map(v => v.toFixed(2)).join(' · ')) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§5: the element, the shape functions and T = {N}{T̂} from the nodal values of the notes, at five points: ' + bad.join(' ; '));
    }
  },
  '03-plane-stress-1': {
    where: 'mini-n3:ps1-E mini-n4:ps1-strain mini-n5:ps1-trac mini-n6:ps1-N',
    bm: { set: ['mini-n5', { edge: 'top', sxx: 0, syy: 0, sxy: 0 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /tidak menanggung apa-apa/.test(document.getElementById('mini-n5').textContent) },
    async body(page) {
      let o = await outs(page, 'mini-n3');
      ok(o.join(' ') === '224.44 74.07 75.19', '§3 Activity 3: E = 200 × 10⁶, ν = 0.33 in plane stress: 224.44, 74.07, 75.19 × 10⁶ N/m²: ' + o.join(' '));
      let bad = [];
      for (const P of [{ E: 200, nu: 0.33, kind: 'strain' }, { E: 30, nu: 0.2, kind: 'stress' }, { E: 30, nu: 0.2, kind: 'strain' }, { E: 220, nu: 0, kind: 'strain' }, { E: 70, nu: 0.45, kind: 'stress' }]) {
        await set(page, 'mini-n3', P); o = (await outs(page, 'mini-n3')).map(num); const G = P.E / (2 * (1 + P.nu));
        // 3D Hooke's law written out here: plane stress eliminates σzz = 0, plane strain sets εzz = 0
        const lam = P.E * P.nu / ((1 + P.nu) * (1 - 2 * P.nu)), d3 = lam + 2 * G, ref = P.kind === 'strain' ? [d3, lam, G] : [d3 - lam * lam / d3, lam - lam * lam / d3, G];
        if (o.some((v, i) => !near(v, ref[i], 0.0051))) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' ref ' + ref.map(v => v.toFixed(2)));
      }
      ok(!bad.length, '§3: [E] of (3.11) and of plane strain against 3D Hooke’s law (Lamé constants) written out in the test; E33 = G in both: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { a: 0, b: 2, c: 0, d: 0 }); o = await outs(page, 'mini-n4');
      ok(o.join(' ') === '0.0 0.0 2.0 −1.00', '§4 quick check 4: u = 0.002y gives ε_xy = 0.002 and no direct strain: ' + o.join(' '));
      await set(page, 'mini-n4', { a: 0, b: -2, c: 2, d: 0 }); o = await outs(page, 'mini-n4'); ok(o.join(' ') === '0.0 0.0 0.0 2.00' && /rigid body/.test(await all(page, 'mini-n4')), '§4 the new quick check: u = −θy, v = θx is a rigid rotation, all strains zero: ' + o.join(' '));
      bad = [];
      for (const P of [{ a: 3, b: -1.5, c: 4, d: -4 }, { a: -0.5, b: 0, c: 0, d: 2.5 }, { a: 0, b: 1, c: 1, d: 0 }]) { await set(page, 'mini-n4', P); o = (await outs(page, 'mini-n4')).map(num); if (o[0] !== P.a || o[1] !== P.d || o[2] !== P.b + P.c || !near(o[3], (P.c - P.b) / 2, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' ')); }
      ok(!bad.length, '§4: ε_xx = ∂u/∂x, ε_yy = ∂v/∂y, ε_xy = ∂u/∂y + ∂v/∂x for three fields: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { edge: 'right', sxx: 0, syy: 0, sxy: -50 }); o = await outs(page, 'mini-n5');
      ok(o[1] === '0' && o[2] === '−50', '§5 the loaded edge of the cantilever: b_x = σ_xx = 0, b_y = σ_xy, downward: ' + o.join(' | '));
      bad = [];
      const nn = { right: [1, 0], left: [-1, 0], top: [0, 1], bottom: [0, -1] };
      for (const edge of ['right', 'left', 'top', 'bottom']) for (const S of [{ sxx: 80, syy: -30, sxy: 40 }, { sxx: -100, syy: 100, sxy: -10 }]) {
        await set(page, 'mini-n5', Object.assign({ edge }, S)); o = await outs(page, 'mini-n5'); const n = nn[edge];
        if (num(o[1]) !== S.sxx * n[0] + S.sxy * n[1] || num(o[2]) !== S.sxy * n[0] + S.syy * n[1]) bad.push(edge + JSON.stringify(S) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§5: b = [σ]n, (3.18a) and (3.19a), on the four edges for two stress states: ' + bad.join(' ; '));
      await set(page, 'mini-n6', { x: 1.5, y: 0.3 }); o = await outs(page, 'mini-n6');
      ok(o.join(' | ') === '0.175 · 0.525 · 0.225 · 0.075 | 0.0118 | −0.1087', '§6 Activity 5: N = 0.175, 0.525, 0.225, 0.075; u = 0.0118 m, v = −0.1087 m: ' + o.join(' | '));
      bad = [];
      const UE = [0, 0, 0.042, 0.031], VE = [-0.043, -0.130, -0.131, -0.046];
      for (const P of [{ x: 0, y: 0 }, { x: 2, y: 1 }, { x: 1, y: 0.5 }, { x: 0.4, y: 0.85 }]) {
        await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const N = [(2 - P.x) * (1 - P.y) / 2, P.x * (1 - P.y) / 2, P.x * P.y / 2, P.y * (2 - P.x) / 2];
        if (!near(num(o[1]), N.reduce((s, v, i) => s + v * UE[i], 0), 0.000051) || !near(num(o[2]), N.reduce((s, v, i) => s + v * VE[i], 0), 0.000051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§6: u = ΣN_i u_i and v = ΣN_i v_i at two nodes, the centroid (the averages) and one more point: ' + bad.join(' ; '));
    }
  },
  '04-plane-stress-2': {
    where: 'mini-n2:ps2-B mini-n3:ps2-k mini-n4:ps2-load mini-n5:ps2-solve mini-n6:ps2-mesh',
    bm: { set: ['mini-n5', { Q: -5000, E: 200, nu: 0.33 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n2').textContent) && /load itu/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      const cells = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text.sm')].filter(t => !t.classList.contains('mu')).map(t => t.textContent), id);
      const U4 = [0, -0.043013, 0, -0.130421, 0.041967, -0.130578, 0.030966, -0.045520];
      await set(page, 'mini-n2', { x: 1.5, y: 0.3 }); let k = (await cells('mini-n2')).map(num), o = await outs(page, 'mini-n2');
      ok(k.join(' ') === '-0.35 0 0.35 0 0.15 0 -0.15 0 0 -0.25 0 -0.75 0 0.75 0 0.25 -0.25 -0.35 -0.75 0.35 0.75 0.15 0.25 -0.15' && o[3] === '0.00 · 0.00 · 0.00', '§2 [B] at (1.5, 0.3) equals the matrix of the notes; every row adds to zero: ' + k.join(' '));
      let bad = [];
      for (const P of [{ x: 0, y: 0 }, { x: 2, y: 1 }, { x: 0.7, y: 0.55 }, { x: 1.5, y: 0.3 }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const h = 1e-5, N = (x, y) => [(2 - x) * (1 - y) / 2, x * (1 - y) / 2, x * y / 2, y * (2 - x) / 2];
        // strains by central differences of u = ΣN_i u_i and v = ΣN_i v_i, written out here
        const uv = (x, y) => { const n = N(x, y); return [n.reduce((s, v, i) => s + v * U4[2 * i], 0), n.reduce((s, v, i) => s + v * U4[2 * i + 1], 0)]; }, xx = Math.min(2 - h, Math.max(h, P.x)), yy = Math.min(1 - h, Math.max(h, P.y));
        const dx = [0, 1].map(i => (uv(xx + h, P.y)[i] - uv(xx - h, P.y)[i]) / (2 * h)), dy = [0, 1].map(i => (uv(P.x, yy + h)[i] - uv(P.x, yy - h)[i]) / (2 * h));
        if (!near(num(o[0]), 1e3 * dx[0], 0.0006) || !near(num(o[1]), 1e3 * dy[1], 0.0006) || !near(num(o[2]), 1e3 * (dy[0] + dx[1]), 0.0006)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§2: [B]{û} equals the strains found by differencing u and v of element 4 in the test, at four points: ' + bad.join(' ; '));
      await set(page, 'mini-n3', { a: 2, b: 1, nu: 0.33 }); k = (await cells('mini-n3')).map(num); o = await outs(page, 'mini-n3');
      const K344 = [0.875, 0.373, -0.123, -0.003, -0.438, -0.373, -0.314, 0.003, 0.373, 1.622, 0.003, 0.623, -0.373, -0.811, -0.003, -1.434];
      ok(o[0] === '0.875 · 1.622' && o[1] === '0.373 · −0.123' && o[2] === '−0.003 · 0.003' && o[3] === '0.000' && K344.every((v, i) => near(k[i], v, 0.0051)), '§3 the cantilever element, (3.44): 0.875, 0.373, −0.123, −0.003 …, 1.622; row 1 adds to zero: ' + o.join(' | '));
      await set(page, 'mini-n3', { nu: 1 / 3 }); o = await outs(page, 'mini-n3'); ok(o[2] === '0.000 · 0.000', '§3 quick check 3: for ν = 1/3, s4 = s8 = 0: ' + o[2]);
      bad = [];
      const kq4 = (a, b, nu) => { const f = 2 / (1 - nu * nu), D = [[f, f * nu, 0], [f * nu, f, 0], [0, 0, f * (1 - nu) / 2]], gp = [0.5 - 0.5 / Math.sqrt(3), 0.5 + 0.5 / Math.sqrt(3)], K = Array.from({ length: 8 }, () => Array(8).fill(0));
        for (const u of gp) for (const v of gp) { const x = u * a, y = v * b, dx = [-(b - y), b - y, y, -y].map(q => q / (a * b)), dy = [-(a - x), -x, x, a - x].map(q => q / (a * b)), B = [[], [], []];
          for (let i = 0; i < 4; i++) { B[0].push(dx[i], 0); B[1].push(0, dy[i]); B[2].push(dy[i], dx[i]); }
          for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { let q = 0; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) q += B[r][i] * D[r][c] * B[c][j]; K[i][j] += q * a * b / 4; } }
        return K.flat(); };
      for (const P of [{ a: 2, b: 1, nu: 0.33 }, { a: 0.5, b: 2, nu: 0 }, { a: 3, b: 0.75, nu: 0.45 }, { a: 1, b: 1, nu: 0.2 }]) {
        await set(page, 'mini-n3', P); k = (await cells('mini-n3')).map(num); const ref = kq4(P.a, P.b, P.nu);
        if (k.length !== 64 || k.some((v, i) => !near(v, ref[i], 0.0051))) bad.push(JSON.stringify(P));
      }
      ok(!bad.length, '§3: the 64 entries built from the closed forms (3.42) equal t∫[B]ᵀ[E][B] dA by Gauss integration written out in the test, for four elements: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { p2: -5000, p3: -5000, l: 1 }); o = await outs(page, 'mini-n4');
      ok(o.join(' ') === '−2500.0 −2500.0 −5000.0', '§4 the cantilever’s edge, (3.45): −2500 N to each node: ' + o.join(' '));
      await set(page, 'mini-n4', { p2: 0, p3: -6000, l: 1 }); o = await outs(page, 'mini-n4'); ok(o.join(' ') === '−1000.0 −2000.0 −3000.0', '§4 the new quick check: a triangle of 6 kN/m on 1 m gives 1 and 2 kN: ' + o.join(' '));
      bad = [];
      for (const P of [{ p2: -10000, p3: -500, l: 2 }, { p2: -1500, p3: -8000, l: 0.25 }, { p2: -4000, p3: 0, l: 1.75 }]) {
        await set(page, 'mini-n4', P); o = (await outs(page, 'mini-n4')).map(num);
        // ∫ p(s) N(s) ds on the side by Simpson's rule, written out here
        let r2 = 0, r3 = 0; const N = 200; for (let i = 0; i <= N; i++) { const t = i / N, w = (i === 0 || i === N ? 1 : i % 2 ? 4 : 2), p = P.p2 + (P.p3 - P.p2) * t; r2 += w * p * (1 - t); r3 += w * p * t; } r2 *= P.l / N / 3; r3 *= P.l / N / 3;
        if (!near(o[0], r2, 0.051) || !near(o[1], r3, 0.051) || !near(o[2], P.l * (P.p2 + P.p3) / 2, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§4: the nodal loads equal ∫ p N ds on the side (Simpson, written out here), for three loads: ' + bad.join(' ; '));
      await set(page, 'mini-n5', { Q: -5000, E: 200, nu: 0.33 }); o = await outs(page, 'mini-n5');
      ok(o.join(' | ') === '−0.1306 · −0.1304 · −0.1306 | −0.0420 · 0.0000 · 0.0420 | 10000 | 40000', '§5 the solution table of the notes: v = −0.1306, −0.1304, −0.1306 m, u = ∓0.0420 m; ΣR_y = 10 000 N, ΣM = 40 000 N m: ' + o.join(' | '));
      bad = [];
      for (const P of [{ Q: -10000, E: 50, nu: 0.33 }, { Q: -2500, E: 250, nu: 0.33 }, { Q: -7000, E: 120, nu: 0 }, { Q: -500, E: 200, nu: 0.45 }]) {
        await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const v = o[0].split(' · ').map(num), u = o[1].split(' · ').map(num), f = (P.Q / -5000) * (200 / P.E);
        if (num(o[2]) !== -2 * P.Q || num(o[3]) !== -8 * P.Q || u[1] !== 0 || !near(u[0], -u[2], 1e-9) || !near(v[0], v[2], 1e-9) || (P.nu === 0.33 && (!near(v[0], -0.130578 * f, 0.00006) || !near(u[2], 0.041967 * f, 0.00006)))) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§5: the reactions balance the load and its moment; u is antisymmetric with zero at mid-height; the displacements scale with Q_y/E, for four cases: ' + bad.join(' ; '));
      bad = [];
      for (const [mesh, v, e] of [['2x2', -0.1306, -32], ['4x2', -0.1643, -14], ['8x4', -0.1824, -5.0], ['16x8', -0.1886, -1.7]]) { await set(page, 'mini-n6', { mesh }); o = await outs(page, 'mini-n6'); if (num(o[0]) !== v || o[1] !== '−0.1919' || !near(num(o[2]), e, 0.51)) bad.push(mesh + ': ' + o.join(' | ')); }
      ok(!bad.length, '§6: the four meshes solved in the browser give the refinement table of the notes: −0.1306, −0.1643, −0.1824, −0.1886 m against 0.1919 m (−32, −14, −5.0, −1.7 %): ' + bad.join(' ; '));
      await set(page, 'mini-n6', { mesh: '2x2' });
    }
  },
  '05-plane-stress-3': {
    where: 'mini-n1:ps3-stress mini-n2:ps3-principal mini-n3:ps3-depth mini-n4:ps3-corner mini-n5:ps3-q8',
    bm: { set: ['mini-n5', { kind: 'q8', q: -5000, l: 2 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n1').textContent) && /keseluruhan load/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      await set(page, 'mini-n1', { x: 3.5, y: 1.3 }); let o = await outs(page, 'mini-n1');
      ok(/^4 · \(1\.50, 0\.3\)/.test(o[0]) && o[1] === '1.650 · −0.745 · −4.135' && o[2] === '315.2' && o[3] === '−44.9 · −310.9', '§1 Activity 1 at (3.5, 1.3): element 4, ε = 1.650, −0.745, −4.135 × 10⁻³, σ = 315.2, −44.9, −310.9 kN/m²: ' + o.join(' | '));
      await set(page, 'mini-n1', { x: 2, y: 1.3 }); o = await outs(page, 'mini-n1'); ok(o[2] === '856.9' && /184\.7/.test(await txt(page, 'mini-n1')), '§1 on the side shared by elements 3 and 4: 857 on one side, 185 on the other, as in the table of §3: ' + o.join(' | '));
      let bad = [];
      for (const [x, y, ref] of [[1, 1.5, 1645], [3, 1.5, 519], [1, 0.5, -1645], [3, 0.5, -519]]) { await set(page, 'mini-n1', { x, y }); o = await outs(page, 'mini-n1'); if (!near(num(o[2]), ref, 0.6)) bad.push(x + ',' + y + ': ' + o[2]); }
      ok(!bad.length, '§1: σ_xx at the four element centroids of the 2 × 2 mesh: ±1645 and ±519 kN/m², the table of §3: ' + bad.join(' ; '));
      await set(page, 'mini-n2', { sxx: 315.2, syy: -44.9, sxy: -310.9 }); o = await outs(page, 'mini-n2');
      ok(o.join(' | ') === '494.4 · −224.1 | −30.0 | 636.8 | 270.3', '§2 the point of §1: σ1 = 494.4, σ2 = −224.1 kN/m², θp = −30.0°, σvM = 636.8; invariant 270.3: ' + o.join(' | '));
      await set(page, 'mini-n2', { sxx: 0, syy: 0, sxy: 100 }); o = await outs(page, 'mini-n2'); ok(o[0] === '100.0 · −100.0' && o[1] === '45.0', '§2 quick check 2: pure shear of 100 gives σ1,2 = ±100 kN/m² at 45°: ' + o.join(' | '));
      bad = [];
      for (const P of [{ sxx: 200, syy: 0, sxy: 0 }, { sxx: -500, syy: 300, sxy: 120 }, { sxx: 150, syy: 150, sxy: 0 }, { sxx: 40, syy: -260, sxy: -500 }]) {
        await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const pr = o[0].split(' · ').map(num), th = num(o[1]) * Math.PI / 180, c = Math.cos(th), sn = Math.sin(th);
        // rotate the stress tensor by θp, written out here: the rotated shear must vanish and the rotated σ_x′x′ must be σ1
        const s11 = P.sxx * c * c + P.syy * sn * sn + 2 * P.sxy * sn * c, s12 = (P.syy - P.sxx) * sn * c + P.sxy * (c * c - sn * sn), vm = Math.sqrt(pr[0] ** 2 - pr[0] * pr[1] + pr[1] ** 2);
        if (!near(s11, pr[0], 0.6) || Math.abs(s12) > 1.5 || !near(num(o[2]), vm, 0.11) || !near(num(o[3]), P.sxx + P.syy, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' | ') + ' s12=' + s12.toFixed(2));
      }
      ok(!bad.length, '§2: rotating the stress by θp (written out here) removes the shear and gives σ1; σvM from the principal stresses; the invariant, for four states: ' + bad.join(' ; '));
      await set(page, 'mini-n3', { mesh: '2x2', x: 1, y: 1.5 }); o = await outs(page, 'mini-n3');
      ok(o[0] === '1645' && o[1] === '2250', '§3 the table: (1.0, 1.5) on the 2 × 2 mesh gives 1645 against 2250 kN/m² by beam theory: ' + o.join(' | '));
      await set(page, 'mini-n3', { x: 3.5, y: 1.3 }); o = await outs(page, 'mini-n3'); ok(o[0] === '315' && o[1] === '225', '§3 (3.5, 1.3): 315 against 225 kN/m²: ' + o.join(' | '));
      bad = [];
      for (const [mesh, x, y] of [['2x2', 1, 1.5], ['4x2', 1.5, 1.5], ['8x4', 1.75, 1.75], ['16x8', 1.875, 1.875]]) { await set(page, 'mini-n3', { mesh, x, y }); o = await outs(page, 'mini-n3'); bad.push(num(o[0]) / num(o[1])); }
      ok(near(bad[0], 0.731, 0.002) && near(bad[1], 0.885, 0.002) && near(bad[2], 0.970, 0.002) && near(bad[3], 0.992, 0.002), '§3: at the centroid of the top element just left of mid-span, elements / beam theory = 0.73, 0.89, 0.97, 0.99 for 2 × 2, 4 × 2, 8 × 4, 16 × 8: the centroid values converge: ' + bad.map(v => v.toFixed(3)).join(', '));
      await set(page, 'mini-n3', { mesh: '2x2', x: 1, y: 1.5 });
      bad = [];
      for (const [mesh, fe, bm, ratio] of [['8x4', 4134, 4219, 0.98], ['16x8', 5372, 5086, 1.06], ['32x16', 6400, 5537, 1.16], ['64x32', 7467, 5767, 1.29]]) { await set(page, 'mini-n4', { mesh }); o = await outs(page, 'mini-n4'); if (num(o[0]) !== fe || num(o[1]) !== bm || num(o[2]) !== ratio) bad.push(mesh + ': ' + o.join(' | ')); }
      ok(!bad.length, '§4: the corner table of the notes, solved in the browser: 4134, 5372, 6400, 7467 against 4219, 5086, 5537, 5767 kN/m² (ratios 0.98, 1.06, 1.16, 1.29, as the notes since 12 Dec 2026): ' + bad.join(' ; '));
      await set(page, 'mini-n4', { mesh: '8x4' });
      await set(page, 'mini-n5', { kind: 'q8', q: -5000, l: 2 }); o = await outs(page, 'mini-n5');
      ok(o.join(' | ') === '−1667 · −6667 · −1667 | −10000', '§5 the cantilever’s edge as one three-node side, (3.51): −1667, −6667, −1667 N: ' + o.join(' | '));
      await set(page, 'mini-n5', { kind: 'q4' }); o = await outs(page, 'mini-n5'); ok(o[0] === '−2500 · −5000 · −2500', '§5 as two two-node sides: −2500, −5000, −2500 N, the loads of Part 2: ' + o[0]);
      bad = [];
      for (const P of [{ kind: 'q8', q: -3000, l: 3.5 }, { kind: 'q8', q: -10000, l: 0.5 }]) {
        await set(page, 'mini-n5', P); o = (await outs(page, 'mini-n5'))[0].split(' · ').map(num);
        // ∫ q N ds with the three quadratic shape functions of a side, by Simpson's rule (exact for them)
        const N = [t => (1 - t) * (1 - 2 * t), t => 4 * t * (1 - t), t => t * (2 * t - 1)], ref = N.map(f => P.q * P.l * (f(0) + 4 * f(0.5) + f(1)) / 6);
        if (o.some((v, i) => !near(v, ref[i], 0.6))) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
      }
      ok(!bad.length, '§5: qℓ/6, 2qℓ/3, qℓ/6 equal ∫ q N ds with the quadratic shape functions of a side, for two loads: ' + bad.join(' ; '));
    }
  },
  '06-ansys-demo': {
    where: 'mini-n1:an-load mini-n2:an-plate mini-n3:an-study mini-n4:an-wrong mini-n5:an-gate mini-n7:an-func',
    phone: [['mini-n7', { H: 10, t: 1, y: 10 }], ['mini-n3', { order: 'lin', tol: 1 }]],
    bm: { set: ['mini-n5', { r: 0.3, fe: 33.4 }], test: () => /Cuba di sini/.test(document.getElementById('mini-n1').textContent) && /di dalam gate/.test(document.querySelector('#mini-n5 .mout').textContent) },
    async body(page) {
      const sp = t => num(String(t).replace(/\s/g, ''));      // "−10 000" -> −10000
      let o = await outs(page, 'mini-n1');
      ok(sp(o[0]) === -500 && sp(o[1]) === -10000 && sp(o[2]) === -10000, '§1 the worked conversion: q = −5 kN/m on 2 m, t = 0.01 m gives Pressure −500 kPa, Force −10 000 N, and Pressure × (ℓ t) returns the Force: ' + o.join(' | '));
      ok(/only −100\sN: 100 times too little/.test(await all(page, 'mini-n1')), '§1 the note: q typed into the Pressure field gives −100 N, 100 times too little');
      await set(page, 'mini-n1', { q: 3, l: 1.5, t: 0.02 }); o = await outs(page, 'mini-n1');
      ok(sp(o[0]) === 150 && sp(o[1]) === 4500 && sp(o[2]) === 4500, '§1 quick check 1: 3 kN/m on 1.5 m, t = 0.02 m gives 150 kPa and 4500 N: ' + o.join(' | '));
      let bad = [];
      for (const P of [{ q: -12.5, l: 3.5, t: 0.015 }, { q: 7, l: 0.5, t: 0.05 }, { q: -0.5, l: 6, t: 0.005 }]) {
        await set(page, 'mini-n1', P); o = (await outs(page, 'mini-n1')).map(sp);
        if (!near(o[0], P.q / P.t, 0.051) || !near(o[1], 1000 * P.q * P.l, 0.6) || !near(o[2], (P.q / P.t) * 1000 * P.l * P.t, 0.6)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
      }
      ok(!bad.length, '§1: Pressure = q/t, Force = q ℓ and their check, written out here, for three loads: ' + bad.join(' ; '));
      await set(page, 'mini-n1', { q: -5, l: 2, t: 0.01 });
      // §2: the 2 × 2 plate of Heat Transfer Part 2 solved here from its own four equations (K_22 = 400, K_23 = −50, K_25 = −100, K_26 = −100, K_33 = 200, K_35 = −100, K_36 = −50, K_55 = 800, K_56 = −100, K_66 = 400; loads 75, 37.5, 150, 75)
      const A = [[400, -50, -100, -100], [-50, 200, -100, -50], [-100, -100, 800, -100], [-100, -50, -100, 400]], F = [75, 37.5, 150, 75], T = [0, 0, 0, 0];
      for (let i = 0; i < 4; i++) for (let j = i + 1; j < 4; j++) { const f = A[j][i] / A[i][i]; for (let k = i; k < 4; k++) A[j][k] -= f * A[i][k]; F[j] -= f * F[i]; }
      for (let i = 3; i >= 0; i--) { let f = F[i]; for (let k = i + 1; k < 4; k++) f -= A[i][k] * T[k]; T[i] = f / A[i][i]; }
      o = await outs(page, 'mini-n2');
      ok(o[0] === '0.6214' && o[1] === '+5.4' && o[2] === '9 · 0.5 m' && o[3] === '600.0' && /0\.4821/.test(await txt(page, 'mini-n2')), '§2 the hand mesh: 0.6214 °C at the corner (+5.4%), 0.4821 at the mid-edges, 9 nodes, Element Size 0.5 m, 600 W out: ' + o.join(' | '));
      ok(near(num(o[0]), T[1], 6e-5) && near(T[0], 0.4821, 6e-5) && near(T[0], T[3], 1e-12), '§2: the four equations of Part 2, solved in this test, give the same corner value (and T_2 = T_6 = 0.4821): ' + T.map(v => v.toFixed(4)).join(', '));
      bad = [];
      for (const [mesh, corner, nodes] of [['4x4', '0.5968', '25 · 0.25 m'], ['8x8', null, '81 · 0.125 m'], ['16x16', '0.5898', '289 · 0.0625 m']]) {
        await set(page, 'mini-n2', { mesh }); o = await outs(page, 'mini-n2'); const e = 100 * (num(o[0]) - 0.5897) / 0.5897;
        if ((corner && o[0] !== corner) || o[2] !== nodes || o[3] !== '600.0' || !near(num(o[1]), e, 0.03)) bad.push(mesh + ': ' + o.join(' | '));
        if (mesh === '16x16' && o[1] !== '+0.02') bad.push('16x16 difference ' + o[1]);
      }
      ok(!bad.length, '§2: 4 × 4 gives 0.5968 (25 nodes, the case of quick check 2), 16 × 16 gives 0.5898 (+0.02%), and 600 W leaves on every mesh: ' + bad.join(' ; '));
      await set(page, 'mini-n2', { mesh: '2x2' });
      // §3: the changes of the notes' table and Timoshenko's deflection, written out here
      const vq = [0.17796, 0.18846, 0.19059, 0.19125], chg = vq.slice(1).map((v, i) => (100 * (v - vq[i]) / v).toFixed(2) + '%'), G = 200e6 / (2 * 1.33), timo = 10000 * 64 / (3 * 200e6 * 0.01 * 8 / 12) + 1.2 * 10000 * 4 / (G * 0.02);
      o = await outs(page, 'mini-n3'); let t3 = await all(page, 'mini-n3');
      ok(chg.join(' ') === '5.57% 1.12% 0.35%' && chg.every(c => t3.includes(c)) && near(timo, 0.1919, 5e-5), '§3: the changes of the quadratic table are 5.57%, 1.12%, 0.35% (computed here and shown above the meshes); Timoshenko gives ' + timo.toFixed(4) + ' m');
      ok(o[0] === '8 × 4' && o[1] === '0.1906' && o[2] === '242' && /0\.35%/.test(await txt(page, 'mini-n3')) && /−0\.7%/.test(await txt(page, 'mini-n3')), '§3 at 1%: report the quadratic 8 × 4 mesh, 0.1906 m, 242 dofs, 0.7% below Timoshenko (the box of the notes and quick check 3): ' + o.join(' | '));
      await set(page, 'mini-n3', { tol: 2 }); o = await outs(page, 'mini-n3'); ok(o[0] === '4 × 2' && o[1] === '0.1885', '§3 at 2%: the 4 × 2 mesh, 0.1885 m: ' + o.join(' | '));
      await set(page, 'mini-n3', { tol: 0.25 }); o = await outs(page, 'mini-n3'); ok(/finer than 16 × 8/.test(o[0]) && /refine again/.test(await all(page, 'mini-n3')), '§3 at 0.25%: none of the four meshes passes; refine again: ' + o.join(' | '));
      await set(page, 'mini-n3', { order: 'lin', tol: 1 }); o = await outs(page, 'mini-n3'); t3 = await all(page, 'mini-n3');
      ok(o[0] === '32 × 16' && o[1] === '0.1906' && o[2] === '1122' && ['22.88%', '9.93%', '3.29%', '1.05%', '0.35%'].every(c => t3.includes(c)) && /8 × 4, with 242 dofs against 1122/.test(t3), '§3 linear at 1%: 32 × 16, 0.1906 m, 1122 dofs, where the quadratic element needs 242: ' + o.join(' | '));
      bad = [];
      for (const [tol, mesh, v] of [[10, '4 × 2', '0.1643'], [5, '8 × 4', '0.1824'], [2, '16 × 8', '0.1886']]) { await set(page, 'mini-n3', { tol }); o = await outs(page, 'mini-n3'); if (o[0] !== mesh || o[1] !== v) bad.push(tol + '%: ' + o.join(' | ')); }
      ok(!bad.length, '§3: the four-node meshes solved in the browser give the linear values of the notes, 0.1643, 0.1824, 0.1886 m: ' + bad.join(' ; '));
      await set(page, 'mini-n3', { order: 'quad', tol: 1 });
      o = await outs(page, 'mini-n4');
      ok(o[0] === '0.899' && o[1] === '0.891' && o[2] === '1' && sp(o[3]) === 10000 && /0\.1915 → 0\.1722 m \(−10\.1%\)/.test(await txt(page, 'mini-n4')), '§4 wrong model (a) at ν = 0.33: plane strain ÷ plane stress = 0.899, the tips 0.1915 → 0.1722 m (−10.1%) of the table of the notes, 1 − ν² = 0.891: ' + o.join(' | '));
      await set(page, 'mini-n4', { t: '1' }); o = await outs(page, 'mini-n4'); ok(o[2] === '1/100' && /0\.001915 m/.test(await txt(page, 'mini-n4')) && sp(o[3]) === 10000, '§4 wrong model (d): t = 1 m gives 0.001915 m, 1/100 of the deflection, with the same reaction (the notes and quick check 4): ' + o.join(' | '));
      // other rows of the table against the course solver, values written out here from code/fe_plane_stress.py (Q8 32 × 16)
      bad = [];
      for (const [nu, want] of [[0.1, '0.991'], [0.25, '0.943'], [0.45, '0.806']]) { await set(page, 'mini-n4', { t: '0.01', nu }); o = await outs(page, 'mini-n4'); if (o[0] !== want) bad.push(nu + ': ' + o[0]); }
      ok(!bad.length, '§4: at ν = 0.10, 0.25 and 0.45 the ratio is the course solver’s 0.991, 0.943 and 0.806: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { t: '0.01' });
      bad = []; let prev = 2;
      for (const nu of [0, 0.1, 0.2, 0.3, 0.4]) { await set(page, 'mini-n4', { nu }); o = await outs(page, 'mini-n4'); const q = num(o[0]); if (!near(q, 1 - nu * nu, 0.012) || q >= prev || (nu === 0 && o[0] !== '1.000')) bad.push(nu + ': ' + o[0]); prev = q; }
      ok(!bad.length, '§4: the ratio is 1.000 at ν = 0, falls as ν grows and stays within 0.012 of 1 − ν² up to ν = 0.4: ' + bad.join(' ; '));
      await set(page, 'mini-n4', { nu: 0.33 });
      o = await outs(page, 'mini-n5');
      ok(o.join(' | ') === '14.29 | 2.35 | 33.5 | 1.00' && /inside the gate \(−0\.4%\)/.test(await txt(page, 'mini-n5')), '§5 the plate with a hole: net-section stress 14.29 MPa, K_t = 2.35, estimate 33.5 MPa; the run of 33.4 MPa is −0.4% from it, inside the gate: ' + o.join(' | '));
      await set(page, 'mini-n5', { fe: 70 }); o = await outs(page, 'mini-n5'); ok(o[3] === '2.09' && /outside the gate/.test(await txt(page, 'mini-n5')) && /Do not refine/.test(await all(page, 'mini-n5')), '§5: a run of 70 MPa is 2.09 times the estimate: outside the gate, do not refine: ' + o[3]);
      await set(page, 'mini-n5', { fe: 16 }); o = await outs(page, 'mini-n5'); ok(o[3] === '0.48' && /outside the gate/.test(await txt(page, 'mini-n5')), '§5: a run of 16 MPa is 0.48 of the estimate: outside the gate on the low side: ' + o[3]);
      bad = [];
      for (const r of [0, 0.15, 0.45, 0.6]) { await set(page, 'mini-n5', { r, fe: 40 }); o = (await outs(page, 'mini-n5')).map(num); const kt = 3 - 3.14 * r + 3.667 * r * r - 1.527 * r ** 3, net = 10 / (1 - r); if (!near(o[0], net, 0.0051) || !near(o[1], kt, 0.0051) || !near(o[2], kt * net, 0.051) || !near(o[3], 40 / (kt * net), 0.0051)) bad.push(r + ': ' + o.join(' | ')); if (r === 0 && o[1] !== 3) bad.push('K_t at d/W = 0 is ' + o[1]); }
      ok(!bad.length, '§5: Peterson’s polynomial, the net-section stress and their product, written out here, for four d/W (K_t = 3 at d/W = 0, Kirsch): ' + bad.join(' ; '));
      await set(page, 'mini-n5', { r: 0.3, fe: 33.4 });
      o = await outs(page, 'mini-n7');
      ok(o.join(' | ') === '=9810*(5-y) | 49.05 | 122.6', '§7 the example: =9810*(5-y), 49.05 kPa at the base, a reaction of 122.6 kN per metre of thickness: ' + o.join(' | '));
      await set(page, 'mini-n7', { H: 4 }); o = await outs(page, 'mini-n7'); ok(o.join(' | ') === '=9810*(4-y) | 39.24 | 78.5', '§7 quick check 7b: 4 m of water gives =9810*(4-y), 39.24 kPa and 78.5 kN: ' + o.join(' | '));
      await set(page, 'mini-n7', { y: 6 }); o = await outs(page, 'mini-n7'); ok(o[1] === '−19.62' && /negative: above the water/.test(await txt(page, 'mini-n7')) && /only to the wetted part/.test(await all(page, 'mini-n7')), '§7: above the water the expression is negative (−19.62 kPa at y = 6 m), and the figure says so: ' + o[1]);
      bad = [];
      for (const P of [{ H: 7.5, t: 0.3, y: 2.25 }, { H: 1, t: 1, y: 0.5 }]) {
        await set(page, 'mini-n7', P); o = await outs(page, 'mini-n7'); let R = 0; const n = 2000;
        for (let i = 0; i < n; i++) R += 9.81 * (P.H - (i + 0.5) * P.H / n) * P.t * P.H / n;      // ∫ γ (H − y) t dy by the midpoint rule, kN
        if (!near(num(o[2]), R, 0.051) || !near(num(o[1]), 9.81 * (P.H - P.y), 0.0051) || o[0] !== '=9810*(' + P.H + '-y)') bad.push(JSON.stringify(P) + ': ' + o.join(' | ') + ' R=' + R.toFixed(2));
      }
      ok(!bad.length, '§7: the reaction equals ∫ γ (H − y) t dy integrated numerically here, and the pressure at y is γ (H − y), for two walls: ' + bad.join(' ; '));
      await set(page, 'mini-n7', { H: 5, t: 1, y: 0 });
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
    for (const [id, kv] of D.phone || []) await pg.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);   // the state with the most controls shown
    for (const id of ids) {
      const r = await pg.evaluate(id => { const m = document.getElementById(id), cs = [...m.querySelectorAll('.mctl input[type=range], .mctl .mseg')].filter(e => e.getBoundingClientRect().height > 0), last = cs[cs.length - 1];
        scrollTo(0, last.getBoundingClientRect().bottom + scrollY - innerHeight + 30); const f = m.querySelector('.mfig').getBoundingClientRect(), o = m.querySelector('.mout').getBoundingClientRect(), l = last.getBoundingClientRect(), nav = document.querySelector('.navwrap').getBoundingClientRect(), s = m.querySelector('svg').getBoundingClientRect();
        return { view: f.top >= nav.bottom - 1 && o.bottom <= l.top + 1 && l.bottom <= innerHeight, texts: [...m.querySelectorAll('svg text')].filter(t => { const b = t.getBoundingClientRect(); return b.left < s.left - 1 || b.right > s.right + 1 || b.top < s.top - 1 || b.bottom > s.bottom + 1; }).map(t => t.textContent),
          small: [...m.querySelectorAll('input[type=range], .mseg button')].filter(e => e.getBoundingClientRect().height > 0 && e.getBoundingClientRect().height < 35.5).length }; }, id);
      ok(r.view, `${id}: the drawing and the numbers are in view above the last control`); ok(!r.texts.length, `${id}: no label leaves the drawing: ${r.texts.join(' / ')}`); ok(!r.small, `${id}: controls at least 36 px high`);
    }
    ok(!pe.length, 'no errors: ' + pe.join(' | ')); await pc.close();
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
