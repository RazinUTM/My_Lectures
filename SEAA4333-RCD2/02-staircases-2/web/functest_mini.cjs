#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 2 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/02-staircases-2/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (the plan of §2, the course notes' Examples 3 and 4,
   case ST7R, Worked Example 1.1 built into walls, the quick checks) and against the Staircase Lab (design2 in
   labs/staircase.html), which openWell(), flex(), defl() and the wall rule of web/src/mini.js follow.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/02-staircases-2/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/staircase.html';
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
    ok(where.join(' ') === 'mini-n2:u2-count:true mini-n3:u2-span:true mini-n4:u2-land:true mini-n5:u2-quarter:true mini-n6:u2-walls:true', 'one figure in §2 to §6, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof design2 === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id), svg = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text')].map(t => t.textContent).join(' | '), id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, two = (o, sep) => o.split(sep || ' · ').map(num);
    let o = await outs(page, 'mini-n2'); ok(o.join(' ') === '170.0 9 2340 600' && /9 @ 260 = 2340/.test(await svg('mini-n2')) && /legal and comfortable/.test(await txt('mini-n2')), '§2 the plan of the notes: 10 risers of 170 mm, 9 @ 260 = 2340 mm, 2R + G = 600: ' + o.join(' '));
    await set(page, 'mini-n2', { top: 'flight' }); o = await outs(page, 'mini-n2'); ok(o[1] === '10' && o[2] === '2600', '§2 the top going drawn in the flight (Example 3): 10 @ 260 = 2600 mm: ' + o.join(' '));
    await set(page, 'mini-n2', { top: 'land', Hf: 1530, nR: 10, G: 250 }); o = await outs(page, 'mini-n2'); ok(o.slice(0, 3).join(' ') === '153.0 9 2250' && /going under 255/.test(await txt('mini-n2')), '§2 the quick check: 1.53 m in 10 risers, R = 153 mm, 9 @ 250 = 2250 (and a 250 mm going is not legal): ' + o.join(' '));
    await set(page, 'mini-n2', { Hf: 1700, nR: 9, G: 260 }); o = await outs(page, 'mini-n2'); ok(o[0] === '188.9' && /not legal: rise over 180 mm/.test(await txt('mini-n2')), '§2 nine risers for 1.70 m: R = 188.9 mm, not legal: ' + o.join(' '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '3.450 48.99 16.90 18.46 · 30.52' && /flight 40.60 \+ landing 8.39/.test(await txt('mini-n3')), '§3 Example 3: L 3.450 m, F 48.99 kN (40.60 + 8.39), M 16.90 kN m, 18.46 and 30.52 kN/m: ' + o.join(' '));
    await set(page, 'mini-n3', { strip: 'no' }); o = await outs(page, 'mini-n3'); ok(o[1] === '40.60' && o[2] === '14.01' && /17 % of the load/.test(await page.evaluate(() => document.getElementById('mini-n3').textContent)), '§3 the landing strip left out, as in the course notes: F 40.60 kN, M 14.01 kN m, 17 % missing: ' + o.join(' '));
    await set(page, 'mini-n3', { strip: 'yes', La: 2400, Lb1: 250, Lb2: 2000 }); o = await outs(page, 'mini-n3'); ok(o[0] === '3.425' && /counts as 1.8 m/.test(await txt('mini-n3')), '§3 the quick check: a 2 m landing counts as 1.8 m, L = 3.425 m: ' + o.join(' '));
    let bad = [];
    const E3 = { stype: 'land', R: 170, G: 260, nR: 10, h: 150, hL: 150, bF: 1500, phi: 10, p_m: 10, s_m: 250, p_t: 10, s_t: 250, gk: 1.2, qk: 3, fck: 25, contB: 'cont', well: 200, tw: 200, p_L: 10, n_L: 17 };
    for (const P of [{ La: 2600, Lb1: 200, Lb2: 1500 }, { La: 2080, Lb1: 300, Lb2: 1000 }, { La: 3120, Lb1: 150, Lb2: 1800 }, { La: 3640 - 520, Lb1: 400, Lb2: 2500 }, { La: 1820, Lb1: 250, Lb2: 2100 }]) {
      await set(page, 'mini-n3', Object.assign({ strip: 'yes' }, P)); o = await outs(page, 'mini-n3');
      const R = await lab.evaluate(([E, P]) => design2(Object.assign({}, E, { nG: P.La / 260, tB: P.Lb1, LLw: P.Lb2 })), [E3, P]), v = two(o[3]);
      if (!near(num(o[0]), R.L, 0.00051) || !near(num(o[1]), R.F, 0.0051) || !near(num(o[2]), R.M, 0.0051) || !near(v[0], R.VA, 0.0051) || !near(v[1], R.VB, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§3: L, F, M and the two reactions are the Lab\'s (design2, open-well stair) for five flights: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '35.24 50.92 1197 30.9 > 18.0' && /17H10 = 1335 at 90 mm/.test(await txt('mini-n4')) && /Eq\. 7\.16b: 16\.17 × 1\.115/.test(await txt('mini-n4')) && /16\.77 \+ 18\.46/.test(await txt('mini-n4')), '§4 Example 3: w_L 35.24 kN/m, M_L 50.92 kN m, A_s 1197 against 1335 mm², deflection 30.9 > 18.0 fails: ' + o.join(' '));
    await set(page, 'mini-n4', { layer: 'outer' }); o = await outs(page, 'mini-n4'); ok(o[3] === '28.3 > 21.5', '§4 the outer layer still fails: 28.3 > 21.5: ' + o.join(' '));
    await set(page, 'mini-n4', { layer: 'inner', n: 24 }); o = await outs(page, 'mini-n4'); ok(o[3] === '30.9 > 24.3' && /counts up to 1\.5 only/.test(await page.evaluate(() => document.getElementById('mini-n4').textContent)), '§4 more bars stop helping at A_s,prov/A_s,req = 1.5: the limit is 24.3, still under 30.9: ' + o.join(' '));
    await set(page, 'mini-n4', { hL: 200, n: 12 }); o = await outs(page, 'mini-n4'); ok(o.join(' ') === '38.77 56.02 851 21.3 ≤ 28.5' && /12H10 = 942 at 131 mm/.test(await txt('mini-n4')) && /7\.16a: 25\.77 × 1\.107/.test(await txt('mini-n4')), '§4 the 200 mm landing (case ST7R): w_L 38.77, M_L 56.02, A_s 851 against 942 mm², deflection 21.3 ≤ 28.5 passes: ' + o.join(' '));
    bad = [];
    for (const P of [{ hL: 150, n: 17, layer: 'inner' }, { hL: 150, n: 17, layer: 'outer' }, { hL: 200, n: 12, layer: 'inner' }, { hL: 180, n: 14, layer: 'inner' }, { hL: 250, n: 9, layer: 'outer' }, { hL: 170, n: 24, layer: 'inner' }, { hL: 220, n: 7, layer: 'inner' }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4');
      const R = await lab.evaluate(([E, P]) => design2(Object.assign({}, E, { nG: 10, tB: 200, LLw: 1500, hL: P.hL, n_L: P.n, llay: P.layer })), [E3, P]), dd = two(o[3], /\s[≤>]\s/), t = await txt('mini-n4');
      if (!near(num(o[0]), R.wL, 0.0051) || !near(num(o[1]), R.ML, 0.0051) || !near(num(o[2]), R.As_L, 0.51) || !near(dd[0], R.ldact_L, 0.051) || !near(dd[1], R.ldall_L, 0.051) || / ≤ /.test(o[3]) !== R.checks.defl_L || !new RegExp('at ' + R.sL.toFixed(0) + ' mm').test(t)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: w_L, M_L, A_s, the bar spacing and the two span/depth ratios are the Lab\'s (design2) for seven landings: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '47.96 20.38 412 35.4 ≤ 38.0' && /33\.44/.test(await svg('mini-n5')) && /14\.52/.test(await svg('mini-n5')) && /H10-175 gives 449/.test(await txt('mini-n5')), '§5 Example 4: F 47.96 kN, M 20.38 kN m, reactions 33.44 and 14.52, A_s 412 against 449, deflection 35.4 ≤ 38.0: ' + o.join(' '));
    await set(page, 'mini-n5', { share: 'full' }); o = await outs(page, 'mini-n5'); ok(o.join(' ') === '56.69 24.09 493 35.4 > 25.8', '§5 without the halving: F 56.69 kN, M 24.09 kN m, A_s 493 > 449 and deflection 35.4 > 25.8: ' + o.join(' '));
    bad = [];
    for (const P of [{ share: 'half', land: 1500, h: 150 }, { share: 'full', land: 1500, h: 150 }, { share: 'half', land: 2000, h: 175 }, { share: 'full', land: 1000, h: 125 }, { share: 'half', land: 1200, h: 200 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5');
      const R = await lab.evaluate(P => design2({ stype: 'flight', R: 170, G: 255, nR: 10, nG: 10, h: P.h, hL: P.h, bF: 1200, phi: 10, p_m: 10, s_m: 175, p_t: 10, s_t: 175, gk: 1.0, qk: 3, fck: 25, tA: 200, contA: 'cont', lanA: 'no', tB: 200, contB: 'simple', lanB: 'yes', LLB: P.land, shB: P.share === 'half' ? 0.5 : 1, nw: 0, wrule: 'full' }), P), dd = two(o[3], /\s[≤>]\s/), s = await svg('mini-n5');
      if (!near(num(o[0]), R.F, 0.0051) || !near(num(o[1]), R.M, 0.0051) || !near(num(o[2]), R.As_m, 0.51) || !near(dd[0], R.ldact_m, 0.051) || !near(dd[1], R.ldall_m, 0.051) || / ≤ /.test(o[3]) !== R.checks.defl_m || s.indexOf(R.VA.toFixed(2)) < 0 || s.indexOf(R.VB.toFixed(2)) < 0) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§5: F, M, the reactions, A_s and the span/depth ratios are the Lab\'s (design2, shared landing) for five stairs: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '900 · 1350 0.667 8.48 H8-225' && /As = 214; 223 mm²\/m/.test(await txt('mini-n6')) && /10\.44/.test(await txt('mini-n6')), '§6 Worked Example 1.1 in two walls: 900 and 1350 mm, κ_w 0.667, n′_f 10.44, M 8.48 kN m, A_s 214, H8-225 (223): ' + o.join(' '));
    await set(page, 'mini-n6', { nw: 1, bar: 10 }); o = await outs(page, 'mini-n6'); ok(o.join(' ') === '1050 · 1275 0.824 10.47 H10-250' && /As = 267/.test(await txt('mini-n6')), '§6 one wall: κ_w 0.824, A_s 267, H10-250: ' + o.join(' '));
    await set(page, 'mini-n6', { nw: 0, bar: 10 }); o = await outs(page, 'mini-n6'); ok(o.join(' ') === '1200 · 1200 1.000 12.72 H10-225' && /As = 325/.test(await txt('mini-n6')), '§6 clear of walls, as in Unit 1: M 12.72 kN m, A_s 325, H10-225: ' + o.join(' '));
    bad = [];
    for (const P of [{ nw: 2, bF: 1200, bar: 8 }, { nw: 1, bF: 1200, bar: 10 }, { nw: 2, bF: 900, bar: 8 }, { nw: 1, bF: 1800, bar: 8 }, { nw: 2, bF: 1500, bar: 10 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6');
      const R = await lab.evaluate(P => design2({ stype: 'flight', R: 175, G: 260, nR: 10, nG: 10, h: 125, bF: P.bF, phi: P.bar, p_m: P.bar, s_m: 225, p_t: P.bar, s_t: 225, gk: 1.2, qk: 4, fck: 25, tA: 250, contA: 'cont', lanA: 'no', tB: 250, contB: 'cont', lanB: 'no', nw: P.nw, wrule: 'bs' }), P), b = two(o[0]), t = await txt('mini-n6');
      if (b[0] !== R.bld || b[1] !== R.bef || !near(num(o[1]), R.kw, 0.00051) || !near(num(o[2]), R.M, 0.0051) || t.indexOf('As = ' + R.As_m.toFixed(0)) < 0 || t.indexOf(R.nfw.toFixed(2)) < 0) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§6: b_ld, b_eff, κ_w, n′_f, M and A_s are the Lab\'s (design2, BS 8110 wall rule) for five flights: ' + bad.join(' | '));
    await set(page, 'mini-n2', { top: 'land', Hf: 1700, nR: 9, G: 260 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 5 && N.calc.every(Boolean), 'the worked calculations of §3 to §6 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /tidak sah/.test(document.querySelector('#mini-n2 .mout').textContent)), 'the BM button turns the figures to Malay');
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
