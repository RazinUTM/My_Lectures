#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 5 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/05-frame-analysis-3/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 5.1, the table of §5, Faded Example
   5.2, the quick checks) and against the Wind Lab (WM.wind in labs/wind.html), of which the wind() of
   web/src/mini.js is a copy; the imperfection figure is checked against EC2 Eq. 5.1 written out in the test.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/05-frame-analysis-3/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/wind.html';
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
    ok(where.join(' ') === 'mini-n3:u5-speed:true mini-n4:u5-press:true mini-n5:u5-force:true mini-n6:u5-low:true mini-n6-2:u5-imp:true', 'one figure in §3, §4 and §5 and two in §6, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof WM === 'object' && typeof WM.wind === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id), svg = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text')].map(t => t.textContent).join(' | '), id), all = id => page.evaluate(id => document.getElementById(id).textContent, id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, two = (o, sep) => o.split(sep || ' · ').map(num);
    const BASE = { proc: 'anal', Vs: 33.5, icat: 3, tcat: 3, n: 7, hg: 4.0, ht: 3.5, bw: 51, dw: 18, na: 0.2, Lw1: 4, Lw2: 5 };
    let o = await outs(page, 'mini-n3'); ok(o.join(' ') === '0.970 32.49 37.37 28.89' && /Mz,cat = 0\.750/.test(await txt('mini-n3')), '§3 the course building: M_z,cat 0.970, V_sit 32.49, V_des 37.37 m/s, and 28.89 m/s at level 1 (0.750): ' + o.join(' '));
    await set(page, 'mini-n3', { z: 7.5 }); ok(/Mz,cat = 0\.790/.test(await txt('mini-n3')), '§3 Quick check 3.1: M_z,cat = 0.79 at 7.5 m in terrain category 3');
    await set(page, 'mini-n3', { ic: 2 }); o = await outs(page, 'mini-n3'); ok(o[2] === '32.49' && /I = 1\.00/.test(await txt('mini-n3')), '§3 importance category II: I = 1.00, V_des = V_sit = 32.49 m/s: ' + o.join(' '));
    let bad = [];
    for (const P of [{ tc: 3, ic: 3, vs: 33.5, z: 4 }, { tc: 1, ic: 1, vs: 32.5, z: 25 }, { tc: 2, ic: 2, vs: 33.5, z: 11 }, { tc: 4, ic: 3, vs: 32.5, z: 21.5 }, { tc: 3, ic: 2, vs: 32.5, z: 14.5 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3');
      const R = await lab.evaluate(([B, P]) => { const r = WM.wind(Object.assign({}, B, { Vs: P.vs, icat: P.ic, tcat: P.tc, na: 2 })); return { Mzh: r.Mzh, Vsit: r.Vsit, Vdes: r.Vdes, vz: r.levels.find(l => l.z === P.z).vz }; }, [BASE, P]);
      if (!near(num(o[0]), R.Mzh, 0.00051) || !near(num(o[1]), R.Vsit, 0.0051) || !near(num(o[2]), R.Vdes, 0.0051) || !near(num(o[3]), R.vz, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§3: M_z,cat, V_sit, V_des and the speed at a level are the Lab\'s (WM.wind) for five sites: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '−0.50 1.327 −0.568 1.477 · 1.111' && /d\/b = 0\.35/.test(await txt('mini-n4')) && /at the roof 0\.909/.test(await txt('mini-n4')), '§4 the course building: d/b 0.35, C_p,e −0.5, C_dyn 1.327, p_W 0.909 and p_L −0.568 kN/m², net 1.477 at the roof and 1.111 at level 1: ' + o.join(' '));
    await set(page, 'mini-n4', { na: 1.8 }); o = await outs(page, 'mini-n4'); ok(o[1] === '1.000' && /not wind-sensitive/.test(await txt('mini-n4')), '§4 Quick check 4.2: n_a = 1.8 Hz gives C_dyn = 1.0: ' + o.join(' '));
    await set(page, 'mini-n4', { na: 0.2, face: 18 }); o = await outs(page, 'mini-n4'); ok(/d\/b = 2\.83/.test(await txt('mini-n4')) && /longitudinal frames/.test(await all('mini-n4')), '§4 wind on the 18 m face: d/b = 2.83, a weaker leeward suction, and the figure says which frames carry it: ' + o.join(' '));
    bad = [];
    for (const P of [{ face: 51, na: 0.2, tc: 3 }, { face: 18, na: 0.2, tc: 3 }, { face: 51, na: 0.6, tc: 2 }, { face: 51, na: 1.0, tc: 4 }, { face: 18, na: 1.5, tc: 1 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const t = await txt('mini-n4');
      const R = await lab.evaluate(([B, P]) => { const r = WM.wind(Object.assign({}, B, { bw: P.face, dw: P.face === 51 ? 18 : 51, na: P.na, tcat: P.tc })); return { cpl: r.cpl, C: r.Cdyn, pL: r.pL, top: r.levels[0].pt, bot: r.levels[6].pt, pw: r.levels[0].pw }; }, [BASE, P]), v = two(o[3]);
      if (!near(num(o[0]), R.cpl, 0.0051) || !near(num(o[1]), R.C, 0.00051) || !near(num(o[2]), R.pL, 0.00051) || !near(v[0], R.top, 0.00051) || !near(v[1], R.bot, 0.00051) || t.indexOf(R.pw.toFixed(3)) < 0) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: C_p,e, C_dyn and the pressures are the Lab\'s (WM.wind) for five cases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); const s5 = await svg('mini-n5'); ok(o.join(' ') === '11.63 18.75 133.85 1.279' && ['22.65', '21.82', '20.83', '19.73', '18.44'].every(v => s5.indexOf(v) >= 0) && /does not govern/.test(await txt('mini-n5')), '§5 the table of the notes: 11.63, 22.65, 21.82, 20.83, 19.73, 18.44, 18.75 kN, total 133.85 kN, p_avg 1.279 kN/m²: ' + o.join(' '));
    bad = [];
    for (const P of [{ Bw: 4.5, na: 0.2, ic: 3 }, { Bw: 8, na: 0.2, ic: 3 }, { Bw: 3, na: 1.4, ic: 1 }, { Bw: 6, na: 0.7, ic: 2 }, { Bw: 5.5, na: 2, ic: 1 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const s = await svg('mini-n5');
      const R = await lab.evaluate(([B, P]) => { const r = WM.wind(Object.assign({}, B, { Lw1: P.Bw, Lw2: P.Bw, na: P.na, icat: P.ic })); return { W: r.levels.map(l => l.Wk), tot: r.Wtot, pavg: r.pavg, k: r.kmin }; }, [BASE, P]);
      if (!near(num(o[0]), R.W[0], 0.0051) || !near(num(o[1]), R.W[6], 0.0051) || !near(num(o[2]), R.tot, 0.0051) || !near(num(o[3]), R.pavg, 0.00051) || R.W.some(w => s.indexOf(w.toFixed(2)) < 0)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§5: the seven forces, their sum and p_avg are the Lab\'s (WM.wind) for five cases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.slice(0, 3).join(' ') === '0.634 0.577 1.126' && /0\.634, 0\.587, 0\.553/.test(await all('mini-n6')) && /the minimum governs/.test(await txt('mini-n6')), '§6 Faded Example 5.2: net 0.634, 0.587, 0.553 kN/m², p_avg 0.577 < 0.65, every force × 1.126: ' + o.join(' '));
    bad = [];
    for (const P of [{ tc: 3, n: 3, vs: 33.5 }, { tc: 1, n: 4, vs: 33.5 }, { tc: 4, n: 2, vs: 32.5 }, { tc: 2, n: 3, vs: 32.5 }, { tc: 2, n: 4, vs: 33.5 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const s = await svg('mini-n6');
      const R = await lab.evaluate(P => { const r = WM.wind({ proc: 'simp', Vs: P.vs, icat: 2, tcat: P.tc, n: P.n, hg: 4.0, ht: 3.5, bw: 51, dw: 18, na: 2, Lw1: 4, Lw2: 5 }); return { top: r.levels[0].pt, pavg: r.pavg, k: r.kmin, tot: r.Wtot, W: r.levels.map(l => l.Wk) }; }, P);
      if (!near(num(o[0]), R.top, 0.00051) || !near(num(o[1]), R.pavg, 0.00051) || !near(num(o[2]), R.k, 0.00051) || !near(num(o[3]), R.tot, 0.0051) || R.W.some(w => s.indexOf(w.toFixed(2)) < 0)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§6: the net pressure, p_avg, the factor and the forces by Appendix A are the Lab\'s (WM.wind, simplified) for five buildings: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6-2'); ok(o.join(' ') === '0.667 0.791 1/379 3.56' && /raised to 2\/3/.test(await txt('mini-n6-2')), '§6 the course frame: α_h raised to 2/3, α_m 0.791, θ_i = 1/379, H_i = 3.56 kN for 1350 kN: ' + o.join(' '));
    bad = [];
    for (const P of [{ l: 25, m: 4, N: 1350 }, { l: 4, m: 1, N: 3000 }, { l: 6, m: 3, N: 800 }, { l: 60, m: 10, N: 2500 }, { l: 3, m: 2, N: 500 }]) {
      await set(page, 'mini-n6-2', P); o = await outs(page, 'mini-n6-2'); const ah = Math.min(1, Math.max(2 / 3, 2 / Math.sqrt(P.l))), am = Math.sqrt(0.5 * (1 + 1 / P.m)), th = ah * am / 200;
      if (!near(num(o[0]), ah, 0.00051) || !near(num(o[1]), am, 0.00051) || o[2] !== '1/' + (1 / th).toFixed(0) || !near(num(o[3]), th * P.N, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§6: α_h (between 2/3 and 1), α_m, θ_i and H_i follow EC2 Eq. 5.1 for five frames: ' + bad.join(' | '));
    await set(page, 'mini-n6', { tc: 3, n: 3, vs: 33.5 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 4 && N.calc.every(Boolean), 'the worked calculations of §3 to §6 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /minimum menguasai/.test(document.querySelector('#mini-n6 .mout').textContent)), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ['mini-n3', 'mini-n4', 'mini-n5', 'mini-n6', 'mini-n6-2']) {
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
