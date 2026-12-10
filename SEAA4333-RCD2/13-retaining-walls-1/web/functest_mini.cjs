#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 13 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/13-retaining-walls-1/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 13.1, the quick checks, the window of §6)
   and against the Wall Lab (rwCalc in labs/retaining-wall.html), of which the wall() of web/src/mini.js is a copy.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/13-retaining-walls-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/retaining-wall.html';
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
    ok(where.join(' ') === 'n1:u13-dims:true n2:u13-press:true n3:u13-table:true n4:u13-stab:true n5:u13-bear:true n6:u13-size:true', 'one figure in each section, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof rwCalc === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    const rw = P => lab.evaluate(P => { const o = rwCalc(Object.assign({ h3: 4.5, h: 0.4, t: 0.4, tc: 0.24, a1: 0.8, a2: 2.0, gs: 19, phi: 35, w: 10, mu: 0.5, qa: 200 }, P)); const q = {}; for (const k in o) if (typeof o[k] === 'number' || typeof o[k] === 'boolean') q[k] = Number.isFinite(o[k]) || typeof o[k] === 'boolean' ? o[k] : 1e9; return q; }, P);
    const near = (a, b, tol) => Math.abs(a - b) <= tol;
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '400 · 240 400 mm · 0.80 m 2.94 … 3.43' && /try 3.2 m/.test(await txt('mini-n1')), '§1 the notes\' wall: stem 400 to 240 mm, base 400 mm, toe 0.80 m, B 2.94 to 3.43 m, try 3.2 m: ' + o.join(' '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '0.271 61.8 13.3', '§2 Worked Example 13.1: K_a 0.271, P_s 61.8 kN/m, P_q 13.3 kN/m: ' + o.join(' '));
    await set(page, 'mini-n2', { H: 4.5 }); o = await outs(page, 'mini-n2'); ok(o[1] === '52.1', '§2 stopping at the top of the base (4.5 m) loses 16 %: 52.1 kN/m: ' + o.join(' '));
    let bad = [];
    for (const P of [{ phi: 35, H: 4.9, w: 10, gs: 19 }, { phi: 25, H: 8, w: 30, gs: 22 }, { phi: 40, H: 2, w: 0, gs: 16 }, { phi: 33, H: 4.4, w: 10, gs: 18 }]) {
      await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const R = await rw({ phi: P.phi, h3: P.H - 0.4, w: P.w, gs: P.gs });
      if (!near(num(o[0]), R.Ka, 0.00051) || !near(num(o[1]), R.Ps, 0.051) || !near(num(o[2]), R.Pq, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.Ka + ' ' + R.Ps + ' ' + R.Pq);
    }
    ok(!bad.length, '§2: K_a and the two thrusts are the Lab\'s (rwCalc) for four soils: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '239.0 464.7 61.8 + 13.3 101.0 + 32.5' && /171.0 kN: 72 %/.test(await txt('mini-n3')), '§3 the four sums of the table: 239.0 kN, 464.7 kN m, 61.8 + 13.3 kN, 101.0 + 32.5 kN m; soil on the heel 171 kN: ' + o.join(' '));
    bad = [];
    for (const P of [{ a2: 2.2, a1: 0.8, h3: 4.5, w: 10 }, { a2: 3.5, a1: 1.6, h3: 6, w: 0 }, { a2: 1, a1: 0.2, h3: 3, w: 30 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const R = await rw(P);
      if (!near(num(o[0]), R.VG, 0.051) || !near(num(o[1]), R.MrG, 0.051) || o[2] !== R.HG.toFixed(1) + ' + ' + R.HQ.toFixed(1) || o[3] !== R.MoG.toFixed(1) + ' + ' + R.MoQ.toFixed(1)) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.VG + ' ' + R.MrG);
    }
    ok(!bad.length, '§3: the four sums are the Lab\'s (rwCalc) for three walls: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '0.38 0.86 1.05 Not stable' && /159.9 \/ 418.2/.test(await txt('mini-n4')) && /103.4 \/ 119.5/.test(await txt('mini-n4')) && /100.2 \/ 95.6/.test(await txt('mini-n4')) && /Combination 2 fails by 5 %/.test(await txt('mini-n4')),
      '§4 Worked Example 13.1: 159.9/418.2, 103.4/119.5, 100.2/95.6; slides in Combination 2 by 5 %: ' + o.join(' '));
    await set(page, 'mini-n4', { a2: 2.2 }); o = await outs(page, 'mini-n4'); ok(o[3] === 'Stable' && /100.2 \/ 103.2/.test(await txt('mini-n4')), '§4 the heel at 2.2 m: friction 103.2 kN, stable: ' + o.join(' '));
    bad = [];
    for (const P of [{ a2: 2, mu: 0.5, phi: 35, a1: 0.8 }, { a2: 1, mu: 0.3, phi: 25, a1: 0.2 }, { a2: 3.5, mu: 0.7, phi: 40, a1: 1.6 }, { a2: 2.6, mu: 0.45, phi: 30, a1: 0.5 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const R = await rw(P);
      if (!near(num(o[0]), R.Mod / R.Mrd, 0.0051) || !near(num(o[1]), R.Hd / R.Rd, 0.0051) || !near(num(o[2]), R.Hd2 / R.Rd2, 0.0051) || (o[3] === 'Stable') !== (R.okOt && R.okS1 && R.okS2)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: the three ratios and the verdict are the Lab\'s (rwCalc) for four walls: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '1.449 0.151 58.0 103.9 kN/m²' && /≤ B\/6 = 0.533 m/.test(await txt('mini-n5')), '§5 Worked Example 13.1: x̄ 1.449 m, e 0.151 m ≤ 0.533 m, 103.9 and 58.0 kN/m²: ' + o.join(' '));
    bad = [];
    for (const P of [{ a1: 0.8, a2: 2, w: 10, qa: 200 }, { a1: 0, a2: 2, w: 40, qa: 200 }, { a1: 1.6, a2: 3.5, w: 0, qa: 80 }, { a1: 0.3, a2: 1.6, w: 20, qa: 120 }, { a1: 0, a2: 1, w: 40, qa: 300 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const R = await rw(P), t = await txt('mini-n5');
      if (!near(num(o[0]), R.xk, 0.00051) || !near(num(o[1]), R.ek, 0.00051) || (R.qtoe < 1e8 ? !near(num(o[3]), R.qtoe, 0.051) : o[3] !== '∞ kN/m²') || /inside the middle third/.test(t) !== R.okQ) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.xk + ' ' + R.ek + ' ' + R.qtoe + ' ' + R.okQ);
    }
    ok(!bad.length, '§5: x̄, e, the toe pressure and the verdict are the Lab\'s (rwCalc) for five walls, lifting heel included: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '2.00 1.05 146.5 Fail', '§6 the notes\' wall on its 3.2 m base: heel 2.00 m, sliding C2 1.05, toe pressure 146.5 kN/m² at the ultimate limit state, fails: ' + o.join(' '));
    const win = await txt('mini-n6'), m = win.match(/toe may be ([\d.]+) to ([\d.]+) m/);
    ok(m && Math.abs(m[1] - 0.32) <= 0.021 && Math.abs(m[2] - 0.66) <= 0.021, '§6 the window of the notes on a 3.2 m base: toe between 0.32 and 0.66 m: ' + (m ? m[1] + ' to ' + m[2] : win));
    await set(page, 'mini-n6', { a1: 0.6 }); o = await outs(page, 'mini-n6'); const R6 = await rw({ a1: 0.6, a2: 2.2 }); ok(o[0] === '2.20' && o[3] === 'Pass' && R6.okAll && R6.okUls, '§6 a 0.6 m toe with a 2.2 m heel passes every check, in the Lab too: ' + o.join(' '));
    bad = [];
    for (const [B, a1] of [[3.2, 0.8], [3.2, 0.3], [3.2, 0.5], [2.6, 0.2], [4, 1.6], [3.6, 0.66]]) { await set(page, 'mini-n6', { B, a1 }); o = await outs(page, 'mini-n6'); const R = await rw({ a1, a2: B - 0.4 - a1 }); if ((o[3] === 'Pass') !== (R.okAll && R.okUls) || !near(num(o[1]), R.Hd2 / R.Rd2, 0.0051) || !near(num(o[2]), R.quls, 0.051)) bad.push(B + '/' + a1 + ': ' + o.join(' ') + ' / ' + R.okAll); }
    ok(!bad.length, '§6: the verdict, the sliding ratio and the toe pressure at the ultimate limit state are the Lab\'s (rwCalc) for six positions of the stem: ' + bad.join(' | '));
    await set(page, 'mini-n4', { a2: 2, mu: 0.5, phi: 35, a1: 0.8 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 3 && N.calc.every(Boolean), 'the worked calculations of §2, §4 and §5 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /Tidak stabil/.test(document.querySelector('#mini-n4 .mout').textContent)), 'the BM button turns the figures to Malay');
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
