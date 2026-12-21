#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 12 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/12-foundations-3/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (app cases F10 to F13, Worked Example 12.1, Faded
   Example 12.2, the quick checks) and against the Foundation Lab (cCalc in labs/foundation.html: plan, T and A_s, face
   moments, the shear section with beta, the column face, the anchorage of the bent-up bars).
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/12-foundations-3/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/foundation.html';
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
    ok(where.join(' ') === 'n1:u12-plan:true n2:u12-truss:true n3:u12-beam:true n4:u12-beta:true n5:u12-face:true n6:u12-anch:true', 'one figure in each section, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof cCalc === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    const cap = P => lab.evaluate(P => { const R = cCalc(Object.assign({ G: 1000, Q: 0, M: 0, ph: 500, shape: 'circ', k: 3, Fp: 1800, c: 500, h: 1100, phi: 25, nb: 16, nb2: 16, rq: null }, P)), S = R.sx || {};
      return { L: R.L, B: R.B, hg: R.hg, T: R.T, As: R.As, Mx: R.Mx, My: R.My, Fu: R.Fu, av: S.av, beta: S.anch ? S.beta : 1, VE: S.VE, VRc: S.VRc, ok: S.ok, lanc: S.lanc, lbd: S.lbd, anch: S.anch, vE0: R.vE0, bt0: R.bt0 }; }, P);
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '1500 2300 × 2300 1100', '§1 four 500 mm piles: s 1500 mm, 2300 × 2300 mm, first depth 1100 mm: ' + o.join(' '));
    await set(page, 'mini-n1', { ph: 450 }); o = await outs(page, 'mini-n1'); ok(o.join(' ') === '1350 2100 × 2100 1000', '§1 the quick check of the section: four 450 mm piles, 2100 × 2100 mm, h = 1000 mm: ' + o.join(' '));
    let bad = [];
    for (const [n, ph] of [[2, 450], [4, 300], [4, 600], [6, 300], [6, 550]]) { await set(page, 'mini-n1', { n, ph }); o = await outs(page, 'mini-n1'); const R = await cap({ lay: String(n), ph }); if (o[1] !== R.L + ' × ' + R.B || num(o[2]) !== R.hg) bad.push(n + '/' + ph + ': ' + o.join(' ') + ' / ' + R.L + ' × ' + R.B + ' ' + R.hg); }
    ok(!bad.length, '§1: the plan and the depth guide are the Lab\'s (cCalc) for five caps: ' + bad.join(' | '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '569.9 1310 54', '§2 app case F10: T = 569.9 kN, A_s = 1310 mm²: ' + o.join(' '));
    await page.click('#mini-n2 button:has-text("F11")'); o = await outs(page, 'mini-n2'); ok(o[0] === '385.7' && o[1] === '887', '§2 app case F11, three piles: T = 385.7 kN, A_s = 887 mm² each band: ' + o.join(' '));
    await page.click('#mini-n2 button:has-text("F12")'); o = await outs(page, 'mini-n2'); ok(o[0] === '1609.2' && o[1] === '7399', '§2 app case F12, four piles: T = 1609.2 kN per truss, 2T gives 7399 mm² each way: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 4, N: 6000, s: 1200, d: 800 }); o = await outs(page, 'mini-n2'); ok(o[0] === '1125.0' && o[1] === '5172', '§2 the quick check of the section: 1125 kN per truss, 5172 mm²: ' + o.join(' '));
    await set(page, 'mini-n2', { n: 2, N: 2000, s: 1200, d: 800 }); o = await outs(page, 'mini-n2'); ok(o[0] === '750.0', '§2 the new quick check: two piles, T = 750 kN: ' + o.join(' '));
    bad = [];
    for (const P of [{ lay: '2', G: 1545 / 1.35, ph: 450, h: 1000, phi: 20, c: 400 }, { lay: '4', G: 8475 / 1.35, ph: 500, h: 1100, phi: 25 }, { lay: '4', G: 5000 / 1.35, ph: 400, h: 1500, phi: 20 }]) {
      const R = await cap(P), d = P.h - 75 - (P.lay === '2' ? 0.5 : 1.5) * P.phi; await set(page, 'mini-n2', { n: +P.lay, N: Math.round(P.G * 1.35), s: 3 * P.ph, d }); o = await outs(page, 'mini-n2');
      if (Math.abs(num(o[0]) - R.T) > 0.051 || Math.abs(num(o[1]) - R.As) > 0.51) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.T + ' ' + R.As);
    }
    ok(!bad.length, '§2: T and A_s are the Lab\'s (cCalc) for three truss caps: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '720.8 1009.2 525.0', '§3 app case F13: F_max 720.8 kN, M_xx 1009.2 kN m, M_yy 525.0 kN m: ' + o.join(' '));
    bad = [];
    for (const P of [{ M: 75, s: 0.9, c: 0.4, N: 4200 }, { M: 600, s: 1.8, c: 0.8, N: 8000 }, { M: 0, s: 1.2, c: 0.5, N: 3000 }, { M: 250, s: 1.5, c: 0.3, N: 6000 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const R = await cap({ lay: '6', G: P.N / 1.35, M: P.M, ph: P.s * 1000 / 3, shape: 'sq', c: P.c * 1000, phi: 16, nb: 12, nb2: 18 });
      if (Math.abs(num(o[0]) - R.Fu) > 0.051 || Math.abs(num(o[1]) - R.Mx) > 0.051 || Math.abs(num(o[2]) - R.My) > 0.051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.Fu + ' ' + R.Mx + ' ' + R.My);
    }
    ok(!bad.length, '§3: F_max and the two face moments are the Lab\'s (cCalc) for four caps: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '350 0.250 760.3 1059.4 kN' && /deepen the cap/.test(await txt('mini-n4')), '§4 the course notes\' cap: a_v 350 mm, β 0.25 (floor), 1059.4 > 760.3 kN, fails: ' + o.join(' '));
    await set(page, 'mini-n4', { h: 1600 }); const o16 = await outs(page, 'mini-n4'); await set(page, 'mini-n4', { h: 1650 }); o = await outs(page, 'mini-n4');
    ok(o16[3] === '1059.4 kN' && o[3] === '1059.4 kN' && num(o16[2]) < 1059.4 && num(o[2]) >= 1059.4 && /depth is enough/.test(await txt('mini-n4')), '§4 1650 mm is the shallowest depth that passes (1600 mm does not), βV_Ed unchanged inside the floor: ' + o16.join(' ') + ' | ' + o.join(' '));
    bad = [];
    for (const P of [{ h: 1100, s: 1500, c: 500, N: 8475 }, { h: 1700, s: 1500, c: 500, N: 8475 }, { h: 700, s: 1500, c: 400, N: 3000 }, { h: 900, s: 2500, c: 400, N: 6000 }, { h: 2200, s: 2000, c: 800, N: 12000 }, { h: 1000, s: 2200, c: 600, N: 5000 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const R = await cap({ lay: '4', G: P.N / 1.35, k: P.s / 500, c: P.c, h: P.h });
      if (Math.abs(num(o[0]) - R.av) > 0.51 || Math.abs(num(o[1]) - R.beta) > 0.00051 || Math.abs(num(o[2]) - R.VRc) > 0.051 || Math.abs(num(o[3]) - R.VE) > 0.051 || /≤ VRd,c/.test(await txt('mini-n4')) !== R.ok) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + JSON.stringify(R));
    }
    ok(!bad.length, '§4: a_v, β, V_Rd,c, βV_Ed and the verdict are the Lab\'s (cCalc, shearSec) for six caps: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '2000 1.000 4.24 N/mm²' && /> 4.22 N\/mm²/.test(await txt('mini-n5')), '§5 the course notes\' cap: 4.24 N/mm² against 4.22, fails by 0.3 %: ' + o.join(' '));
    await set(page, 'mini-n5', { lim: 0.5 }); ok(/≤ 5.28 N\/mm²/.test(await txt('mini-n5')), '§5 with the 2004 limit 0.5νf_cd = 5.28 N/mm² the same cap passes');
    await set(page, 'mini-n5', { lim: 0.4, N: 4200, c: 400, h: 1100, M: 75 }); o = await outs(page, 'mini-n5'); ok(o[1] === '1.071', '§5 Faded Example 12.2: β = 1.071: ' + o.join(' '));
    await set(page, 'mini-n5', { N: 6000, c: 500, h: 1100, M: 0 }); o = await outs(page, 'mini-n5'); ok(o[2] === '3.00 N/mm²', '§5 the new quick check: 3.00 N/mm²: ' + o.join(' '));
    bad = [];
    for (const P of [{ N: 8475, c: 500, h: 1100, M: 0 }, { N: 4200, c: 400, h: 1100, M: 75 }, { N: 12000, c: 800, h: 2200, M: 600 }, { N: 2000, c: 300, h: 700, M: 300 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const R = await cap({ lay: P.M > 0 ? '6' : '4', G: P.N / 1.35, M: P.M, c: P.c, h: P.h, phi: 25, ph: 300, nb: 12, nb2: 18 });
      if (Math.abs(num(o[2]) - R.vE0) > 0.0051 || Math.abs(num(o[1]) - R.bt0) > 0.00051) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.vE0 + ' ' + R.bt0);
    }
    ok(!bad.length, '§5: β and v_Ed,0 are the Lab\'s (cCalc) for four caps: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '894 1237.5 mm' && /β is valid/.test(await txt('mini-n6')), '§6 the course notes\' cap: l_bd 894 mm, 1237.5 mm available, β valid: ' + o.join(' '));
    await set(page, 'mini-n6', { bar: 20 }); o = await outs(page, 'mini-n6'); ok(o[0] === '715', '§6 the new quick check: H20, l_bd = 715 mm: ' + o.join(' '));
    bad = [];
    for (const P of [{ bar: 25, h: 1100, ph: 500 }, { bar: 32, h: 600, ph: 300 }, { bar: 16, h: 1100, ph: 300 }, { bar: 20, h: 1000, ph: 450 }, { bar: 32, h: 1700, ph: 600 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6'); const R = await cap({ lay: '4', ph: P.ph, h: P.h, phi: P.bar, c: 300 });
      if (Math.abs(num(o[0]) - R.lbd) > 0.51 || Math.abs(num(o[1]) - R.lanc) > 0.051 || /β is valid/.test(await txt('mini-n6')) !== R.anch) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.lbd + ' ' + R.lanc + ' ' + R.anch);
    }
    ok(!bad.length, '§6: l_bd, the length available and the verdict are the Lab\'s (cCalc, shearSec) for five caps: ' + bad.join(' | '));
    await set(page, 'mini-n6', { bar: 32, h: 600, ph: 300 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 2 && N.calc.every(Boolean), 'the worked calculations of §4 and §6 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /tiada β dalam semakan shear/.test(document.querySelector('#mini-n6 .mout').textContent)), 'the BM button turns the figures to Malay');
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
