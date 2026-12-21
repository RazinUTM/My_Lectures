#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 6 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/06-frame-analysis-4/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 6.1 and its table, the notes' Example
   6, Faded Example 6.2, Activity 6B, the quick checks) and against the Wind Lab (WF.cantilever, WF.portal,
   WF.combine and the cases of WFDATA in labs/wind.html), which web/src/mini.js follows; the EN 1990 figure is
   checked against the factors written out in the test.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/06-frame-analysis-4/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/wind.html';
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
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.id + ':' + e.getAttribute('data-mini') + ':' + (e.querySelectorAll('svg *').length > 5)));
    ok(where.join(' ') === 'mini-n2:u6-cent:true mini-n3:u6-storey:true mini-n4:u6-portal:true mini-n5:u6-comb:true mini-n6:u6-en:true', 'one figure in §2 to §6, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof WF === 'object' && typeof WFDATA === 'object');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id), svg = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text')].map(t => t.textContent).join(' | '), id), all = id => page.evaluate(id => document.getElementById(id).textContent, id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, list = o => o.split(' · ').map(num);
    let o = await outs(page, 'mini-n2'); ok(o.join(' ') === '24.42 60.00 0.407 1.22 · 0.41 · 0.41 · 1.22' && /3 : 1 : 1 : 3/.test(await txt('mini-n2')) && /centroid at 9\.00 m/.test(await txt('mini-n2')), '§2 storey 1 of frame ABCD: M_o 24.42 kN m, Σ|r||d| 60 m, ratios 3 : 1 : 1 : 3, P 0.407 kN, 1.22 kN in A and D (Quick check 2.2): ' + o.join(' '));
    let bad = [];
    for (const P of [{ L1: 6, L2: 6, L3: 6, s: 1 }, { L1: 6, L2: 6, L3: 6, s: 7 }, { L1: 6, L2: 5, L3: 8, s: 3 }, { L1: 4, L2: 8, L3: 4, s: 5 }, { L1: 7.5, L2: 4.5, L3: 6, s: 7 }]) {
      await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2');
      const R = await lab.evaluate(P => { const c = WF.cantilever(WF.frameX([P.L1, P.L2, P.L3]), WFDATA.lat.we61.levels), st = c.storeys[P.s - 1]; return { Mo: st.Mo, S: c.sumRd, P: st.P, N: st.N.map(Math.abs), neg: st.N[0] < 0 }; }, P), N = list(o[3]);
      if (!near(num(o[0]), R.Mo, 0.0051) || !near(num(o[1]), R.S, 0.0051) || !near(num(o[2]), R.P, 0.00051) || N.some((v, i) => !near(v, R.N[i], 0.0051)) || !R.neg) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§2: M_o, Σ|r||d|, P and the four axial forces are the Lab\'s (WF.cantilever) for five frames and storeys, A in tension: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '24.42 0.407 13.96 3.66 · 8.55' && /HA 2\.09 · HB 4\.88/.test(await txt('mini-n3')) && /AB 3\.66 · BC 4\.88/.test(await txt('mini-n3')), '§3 storey 1 of the table: M_o 24.42, P 0.407, H 2.09 and 4.88 kN, columns 3.66 and 8.55, beams 3.66 and 4.88 kN m: ' + o.join(' '));
    await set(page, 'mini-n3', { s: 7 }); o = await outs(page, 'mini-n3'); ok(o[2] === '160.63' && o[3] === '48.19 · 112.44' && /AB 84\.44 · BC 112\.59/.test(await txt('mini-n3')) && /3P = 98\.11/.test(await txt('mini-n3')), '§3 the ground storey: shear 160.63 kN, 98.1 kN in the outer columns, columns 48.19 and 112.44, beams 84.44 and 112.59 kN m: ' + o.join(' '));
    await set(page, 'mini-n3', { f: 'notes', s: 1 }); const pn = [(await outs(page, 'mini-n3'))[1]]; await set(page, 'mini-n3', { s: 2 }); pn.push((await outs(page, 'mini-n3'))[1]); await set(page, 'mini-n3', { s: 3 }); pn.push((await outs(page, 'mini-n3'))[1]);
    ok(pn.join(' ') === '0.330 1.625 4.162', '§3 with the notes\' own forces: P = 0.330, 1.625 and 4.162 kN in the top three storeys, as the notes print: ' + pn.join(' '));
    bad = [];
    for (const f of ['we', 'notes']) for (const s of [1, 2, 3, 4, 5, 6, 7]) {
      await set(page, 'mini-n3', { f, s }); o = await outs(page, 'mini-n3'); const t = await txt('mini-n3');
      const R = await lab.evaluate(([f, s]) => { const D = WFDATA.lat[f === 'we' ? 'we61' : 'notes'], st = WF.cantilever(WF.frameX(D.spans), D.levels).storeys[s - 1]; return { Mo: st.Mo, P: st.P, V: st.Ftot, H: st.H, Mc: st.Mcol, Mb: st.Mbeam }; }, [f, s]), mc = list(o[3]);
      if (!near(num(o[0]), R.Mo, 0.0051) || !near(num(o[1]), R.P, 0.00051) || !near(num(o[2]), R.V, 0.0051) || !near(mc[0], R.Mc[0], 0.0051) || !near(mc[1], R.Mc[1], 0.0051) || t.indexOf('HA ' + R.H[0].toFixed(2)) < 0 || t.indexOf('HB ' + R.H[1].toFixed(2)) < 0 || t.indexOf('AB ' + R.Mb[0].toFixed(2)) < 0 || t.indexOf('BC ' + R.Mb[1].toFixed(2)) < 0) bad.push(f + s + ': ' + o.join(' '));
    }
    ok(!bad.length, '§3: every storey of the two sets of forces is the Lab\'s (WF.cantilever): ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '53.54 107.08 109.01 93.83 · 93.83 · 93.83' && /cantilever 48\.19/.test(await txt('mini-n4')) && /cantilever 112\.44/.test(await txt('mini-n4')), '§4 the ground storey by the portal method: 53.54 and 107.08 kN m in the columns (cantilever 48.19 and 112.44), 93.83 kN m in every beam of level 1: ' + o.join(' '));
    await set(page, 'mini-n4', { m: 'cant' }); o = await outs(page, 'mini-n4'); ok(o[3] === '84.44 · 112.59 · 84.44' && o[0] === '48.19', '§4 the same storey by the cantilever method: beams 84.44, 112.59, 84.44 kN m: ' + o.join(' '));
    await set(page, 'mini-n4', { m: 'portal', fr: 'fe', s: 1 }); o = await outs(page, 'mini-n4'); ok(/beam shears 0\.62 · 0\.62 · 0\.62 kN/.test(await txt('mini-n4')) && /N in B: 0\.00/.test(await txt('mini-n4')), '§4 the roof of Faded Example 6.2: 0.62 kN in all three beams, no axial force in the interior columns: ' + o.join(' '));
    bad = [];
    for (const P of [{ m: 'portal', fr: 'we', s: 7 }, { m: 'cant', fr: 'we', s: 4 }, { m: 'portal', fr: 'fe', s: 3 }, { m: 'cant', fr: 'fe', s: 2 }, { m: 'portal', fr: 'we', s: 1 }, { m: 'cant', fr: 'fe', s: 7 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const s = await svg('mini-n4');
      const R = await lab.evaluate(P => { const D = WFDATA.lat[P.fr === 'we' ? 'we61' : 'fe62'], x = WF.frameX(D.spans), res = P.m === 'portal' ? WF.portal(x, D.levels) : WF.cantilever(x, D.levels), st = res.storeys[Math.min(P.s, res.storeys.length) - 1]; return { Mc: st.Mcol, N: st.N.map(Math.abs), Mb: st.Mbeam, H: st.H }; }, P), mb = list(o[3]);
      if (!near(num(o[0]), R.Mc[0], 0.0051) || !near(num(o[1]), R.Mc[1], 0.0051) || !near(num(o[2]), R.N[0], 0.0051) || mb.some((v, i) => !near(v, R.Mb[i], 0.0051)) || R.H.some(h => s.indexOf(h.toFixed(2)) < 0)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: column moments, axial force, beam moments and column shears are the Lab\'s (WF.portal, WF.cantilever) for six cases: ' + bad.join(' | '));
    const jump = t => page.evaluate(t => { [...document.querySelectorAll('#mini-n5 .mseg button')].find(b => b.textContent.trim() === t).click(); }, t);
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '166.61 250.05 113.61 2.28' && /at the left end/.test(await txt('mini-n5')) && /alone 97\.46/.test(await txt('mini-n5')), '§5 span AB at level 1: 166.61 and 250.05 kN m at the ends, 113.61 in the span, a reversal of 2.28 kN m at A: ' + o.join(' '));
    await jump('Span BC'); o = await outs(page, 'mini-n5'); ok(o.join(' ') === '259.51 259.51 75.92 0.00' && /none: both ends stay in hogging/.test(await txt('mini-n5')), '§5 span BC: 259.51 kN m at each end, 75.92 in the span, no reversal: ' + o.join(' '));
    await jump('Span AB'); await set(page, 'mini-n5', { hL: 60, mw: 75 }); o = await outs(page, 'mini-n5'); ok(o[0] === '135.00' && o[3] === '15.00', '§5 Quick check 5.1: 60 and 75 kN m give 135 kN m of hogging and 15 kN m of sagging: ' + o.join(' '));
    bad = [];
    for (const P of [{ hL: 82, hR: 166, mw: 84 }, { hL: 20, hR: 40, mw: 160 }, { hL: 200, hR: 0, mw: 0 }, { hL: 120, hR: 120, mw: 119 }, { hL: 0, hR: 200, mw: 55 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5');
      const R = await lab.evaluate(P => { const sp = WFDATA.comb.we61.vert.sp[0], r = WF.combine({ sp: [{ L: sp.L, w: sp.w, hL: P.hL, hR: P.hR }], Mcu: [0, 0], Mcl: [0, 0] }, { storeys: [{ Mbeam: [P.mw], Mcol: [0, 0] }] }, 1).rows[0]; return { cL: r.cL, cR: r.cR, cS: r.cS, rev: Math.max(r.rL, r.rR) }; }, P);
      if (!near(num(o[0]), R.cL, 0.0051) || !near(num(o[1]), R.cR, 0.0051) || !near(num(o[2]), R.cS, 0.0051) || !near(num(o[3]), R.rev, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§5: the combined end moments, the span sagging and the reversal are the Lab\'s (WF.combine) for five cases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '148.8 187.8 67.0 165.6 · 2.4' && /1\.5W: governs/.test(await txt('mini-n6')), '§6 38, 30 and 70 kN m: 148.8 and 187.8 kN m of hogging (wind leading governs), a reversal of 67.0, against 165.6 and 2.4 by the course method: ' + o.join(' '));
    await set(page, 'mini-n6', { G: 40, Q: 30, W: 70 }); o = await outs(page, 'mini-n6'); ok(o[0] === '151.5' && o[1] === '190.5' && o[2] === '65.0', '§6 Quick check 6.2: 151.5 and 190.5 kN m, and 65.0 for the reversal: ' + o.join(' '));
    bad = [];
    for (const P of [{ G: 38, Q: 30, W: 70 }, { G: 150, Q: 100, W: 20 }, { G: 0, Q: 0, W: 150 }, { G: 90, Q: 60, W: 0 }, { G: 55, Q: 12, W: 37 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const c = list(o[3]), t = await txt('mini-n6'), c1 = 1.35 * P.G + 1.5 * P.Q + 0.75 * P.W, c2 = 1.35 * P.G + 1.05 * P.Q + 1.5 * P.W;
      if (!near(num(o[0]), c1, 0.051) || !near(num(o[1]), c2, 0.051) || !near(num(o[2]), Math.max(0, 1.5 * P.W - P.G), 0.051) || !near(c[0], 1.2 * (P.G + P.Q + P.W), 0.051) || !near(c[1], Math.max(0, 1.2 * (P.W - P.G - P.Q)), 0.051) || /0\.75W: governs/.test(t) !== (c1 > c2)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§6: the three EN 1990 combinations and the course method follow their factors for five sets of moments: ' + bad.join(' | '));
    await set(page, 'mini-n6', { G: 38, Q: 30, W: 70 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 3 && N.calc.every(Boolean), 'the worked calculations of §2, §4 and §5 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /menguasai/.test(document.querySelector('#mini-n6 .mout').textContent)), 'the BM button turns the figures to Malay');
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
