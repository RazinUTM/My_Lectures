#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 1 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/01-staircases-1/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Concept check 1, Worked Example 1.1, Faded Example 1.2,
   the quick checks) and against the Staircase Lab (loadsOf and analyse in labs/staircase.html).
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/01-staircases-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/staircase.html';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c){ fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace('−', '-'));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: four figures and their numbers');
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400);
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.id + ':' + e.getAttribute('data-mini') + ':' + (e.querySelectorAll('svg *').length > 5)));
    ok(where.join(' ') === 'mini-n2:u1-geo:true mini-n3:u1-load:true mini-n4:u1-beam:true mini-n5:u1-waist:true', 'one figure in §2 to §5, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof loadsOf === 'function' && typeof analyse === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, two = o => o.split(' · ').map(num);
    let o = await outs(page, 'mini-n2'); ok(o.join(' ') === '175.0 610 2 × 10 Legal' && /n ≥ H\/180 = 20/.test(await txt('mini-n2')), '§2 Concept check 1: 3.5 m needs 20 risers, R = 175 mm, two flights of 10, legal: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 19 }); o = await outs(page, 'mini-n2'); ok(o[3] === 'Not legal' && /rise over 180 mm/.test(await txt('mini-n2')), '§2 19 risers: R = 184.2 mm, not legal: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 20, G: 250, H: 3500 }); o = await outs(page, 'mini-n2'); ok(o[1] === '600' && o[3] === 'Not legal' && /although it is comfortable/.test(await txt('mini-n2')), '§2 stair C of the figure: comfortable (600 mm) but its 250 mm going is not legal: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 16, G: 260, H: 2720 }); o = await outs(page, 'mini-n2'); ok(o.join(' ') === '170.0 600 1 × 16 Legal', '§2 sixteen risers still make one flight: ' + o.join(' '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '150.7 238.2 7.15 15.66 · 11.84' && /ratio 1.32/.test(await txt('mini-n3')), '§3 Worked Example 1.1: y 150.7, t 238.2 mm, g_k 7.15, n_d 15.66 against 11.84 kN/m², ratio 1.32: ' + o.join(' '));
    await set(page, 'mini-n3', { h: 150, R: 175, G: 250 }); o = await outs(page, 'mini-n3'); ok(o[0] === '183.1' && o[1] === '270.6', '§3 the new quick check: y 183.1, t 270.6 mm: ' + o.join(' '));
    await set(page, 'mini-n3', { h: 150, R: 180, G: 260 }); o = await outs(page, 'mini-n3'); ok(o[1] === '272.4', '§3 Activity 1B at R = 180: t = 272.4 mm: ' + o.join(' '));
    let bad = [];
    for (const P of [{ h: 125, R: 175, G: 260, qk: 4 }, { h: 175, R: 175, G: 260, qk: 4 }, { h: 110, R: 175, G: 255, qk: 4 }, { h: 250, R: 190, G: 240, qk: 2.5 }, { h: 100, R: 150, G: 320, qk: 5 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const R = await lab.evaluate(P => loadsOf(Object.assign({ fin: 1.2, same: true, hL: P.h }, P)), P), n = two(o[3]);
      if (!near(num(o[0]), R.y, 0.051) || !near(num(o[1]), R.t, 0.051) || !near(num(o[2]), R.gkf, 0.0051) || !near(n[0], R.ndf, 0.0051) || !near(n[1], R.ndL, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§3: y, t, g_k and the two design loads are the Lab\'s (loadsOf) for five flights: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '4.325 69.85 30.21 44.0 · 25.8' && /K = 1.3/.test(await txt('mini-n4')), '§4 Faded Example 1.2: L 4.325 m, F 69.85 kN, M 30.21 kN m, 44.0 and 25.8 kN, K 1.3: ' + o.join(' '));
    bad = [];
    for (const P of [{ ends: 'A', flight: 2600, landing: 1500 }, { ends: 'none', flight: 2600, landing: 1500 }, { ends: 'both', flight: 3200, landing: 0 }, { ends: 'both', flight: 1800, landing: 2500 }, { ends: 'none', flight: 4000, landing: 0 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4');
      const R = await lab.evaluate(P => analyse({ type: P.landing > 0 ? 'landTop' : 'straight', flight: P.flight, landing: P.landing, bA: 250, bB: 200, contA: P.ends !== 'none', contB: P.ends === 'both' }, loadsOf({ R: 175, G: 260, h: 175, hL: 175, same: true, fin: 1.2, qk: 4 })), P), v = two(o[3]);
      if (!near(num(o[0]), R.L, 0.00051) || !near(num(o[1]), R.F, 0.0051) || !near(num(o[2]), R.M, 0.0051) || !near(v[0], R.VA, 0.051) || !near(v[1], R.VB, 0.051) || !new RegExp('K = ' + R.K.toFixed(1)).test(await txt('mini-n4'))) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: L, F, M, the reactions and K are the Lab\'s (analyse) for five stairs: ' + bad.join(' | '));
    await set(page, 'mini-n4', { ends: 'none', flight: 2600, landing: 1500 }); ok(/M = FL\/8/.test(await page.evaluate(() => document.querySelector('#mini-n4 .mout').textContent)), '§4 both ends simple: FL/8');
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '145 0.057 506 H10-150' && /z = 0.946d/.test(await txt('mini-n5')) && /As,min = 193/.test(await txt('mini-n5')) && /524 mm²\/m; spacing ≤ 250 mm/.test(await txt('mini-n5')), '§5 Faded Example 1.2: d 145 mm, K 0.057, z 0.946d, A_s 506 (minimum 193), H10-150 (524), spacing ≤ 250 mm: ' + o.join(' '));
    await set(page, 'mini-n5', { M: 12, h: 250 }); o = await outs(page, 'mini-n5'); ok(/the cap/.test(await txt('mini-n5')) && /H10-250/.test(o[3]), '§5 a light moment: z at the cap 0.95d, the minimum steel governs and the spacing limit of 250 mm sets the bars: ' + o.join(' '));
    await set(page, 'mini-n5', { M: 90, h: 100 }); o = await outs(page, 'mini-n5'); ok(/too thin/.test(await txt('mini-n5')), '§5 K over 0.167 is refused: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 19, G: 260, H: 3500 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 1 && N.calc.every(Boolean), 'the worked calculation of §3 (Worked Example 1.1) is folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /Tidak sah/.test(document.querySelector('#mini-n2 .mout').textContent)), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ['mini-n2', 'mini-n3', 'mini-n4', 'mini-n5']) {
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
