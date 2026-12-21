#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 3 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/03-frame-analysis-1/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (the table of §2, Example 1, case 1 of Example 4, the
   column moments of §6, the quick checks) and against the Frame Lab (FRM.contBeam, FRM.spanStat, FRM.colSub and
   the cases FA3 and FA1 in labs/frame.html), which md(), stat() and colSub() of web/src/mini.js follow.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/03-frame-analysis-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/frame.html';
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
    ok(where.join(' ') === 'mini-n2:u3-arr:true mini-n3:u3-beta:true mini-n4:u3-md:true mini-n5:u3-span:true mini-n6:u3-col:true', 'one figure in §2 to §6, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof FRM === 'object' && typeof frameOf === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id), svg = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text')].map(t => t.textContent).join(' | '), id), all = id => page.evaluate(id => document.getElementById(id).textContent, id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, two = (o, sep) => o.split(sep || ' · ').map(num);
    const PAT = { '13': [true, false, true], '12': [true, true, false], '23': [false, true, true], '2': [false, true, false], all: [true, true, true] };
    let o = await outs(page, 'mini-n2'); ok(o[0] === '217.6' && o[1] === '137.0' && /the largest of the five/.test(await txt('mini-n2')), '§2 AB + BC at w_max: M_B = 217.6 kN m, the largest hogging at B: ' + o.join(' '));
    await set(page, 'mini-n2', { pat: '13' }); o = await outs(page, 'mini-n2'); ok(o[2] === '−25.0' && o[3] === '186.8 · 186.8' && /hogging along the whole span/.test(await txt('mini-n2')), '§2 AB + CD: sagging 186.8 kN m in AB and CD, BC hogs along its length (−25.0): ' + o.join(' '));
    await set(page, 'mini-n2', { pat: '2' }); o = await outs(page, 'mini-n2'); ok(o[2] === '91.7', '§2 BC alone: the largest sagging in BC, 91.7 kN m: ' + o.join(' '));
    await set(page, 'mini-n2', { pat: 'all' }); o = await outs(page, 'mini-n2'); ok(o[0] === '201.5' && /not the worst case for any section/.test(await all('mini-n2')) && /7 % less/.test(await all('mini-n2')), '§2 all spans loaded: M_B = 201.5 kN m, 7 % less, the worst case for no section: ' + o.join(' '));
    await set(page, 'mini-n2', { fr: 'w' }); o = await outs(page, 'mini-n2'); const o2 = (await set(page, 'mini-n2', { pat: '12' }), await outs(page, 'mini-n2')); ok(o[0] === '129.5' && o2[0] === '164.9', '§2 the workbook frame (6, 5, 8 m): M_B = 129.5 with all spans loaded against 164.9 with AB + BC: ' + o[0] + ' ' + o2[0]);
    let bad = [];
    for (const fr of ['n', 'w']) for (const pk of Object.keys(PAT)) {
      await set(page, 'mini-n2', { fr, pat: pk }); o = await outs(page, 'mini-n2');
      const R = await lab.evaluate(([k, p]) => { const r = FRM.contBeam(frameOf(k), p, 0, 'q'); return { B: r.final[1], C: r.final[3], s: r.spans.map(x => x.Mmax) }; }, [fr === 'n' ? 'fa3' : 'fa1', PAT[pk]]), v = two(o[3]);
      if (!near(num(o[0]), R.B, 0.051) || !near(num(o[1]), R.C, 0.051) || !near(num(o[2]), R.s[1], 0.051) || !near(v[0], R.s[0], 0.051) || !near(v[1], R.s[2], 0.051)) bad.push(fr + pk + ': ' + o.join(' '));
    }
    ok(!bad.length, '§2: the support and span moments are the Lab\'s (FRM.contBeam, converged) for five arrangements on two frames: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '22.71 17.91 57.53 30.66' && /β = 0\.47/.test(await svg('mini-n3')) && /β = 0\.42/.test(await svg('mini-n3')) && /9\.40 \+ 10\.50 \+ 2\.81/.test(await txt('mini-n3')), '§3 Example 1, span AB: β 0.47 and 0.42, G_k 22.71, Q_k 17.91, w_max 57.53, w_min 30.66 kN/m: ' + o.join(' '));
    await set(page, 'mini-n3', { cs: 1 }); o = await outs(page, 'mini-n3'); ok(o.join(' ') === '21.56 16.88 54.42 29.11' && /β = 0\.45/.test(await svg('mini-n3')) && /β = 0\.39/.test(await svg('mini-n3')), '§3 the middle span (case 1): β 0.45 and 0.39, w_max 54.42 and w_min 29.11 kN/m: ' + o.join(' '));
    const LC = await lab.evaluate(() => ({ G: FR_CASES.fa1.Gk, Q: FR_CASES.fa1.Qk, G3: FR_CASES.fa3.Gk, Q3: FR_CASES.fa3.Qk }));
    await set(page, 'mini-n3', { cs: 1, L: 5, a: 4, b: 5 }); o = await outs(page, 'mini-n3'); let okb = o[2] === '47.67' && near(num(o[0]), LC.G[1], 0.0051) && near(num(o[1]), LC.Q[1], 0.0051) && /β = 0\.40/.test(await svg('mini-n3')) && /β = 0\.33/.test(await svg('mini-n3'));
    await set(page, 'mini-n3', { cs: 2, L: 8, a: 4, b: 5 }); const o3 = await outs(page, 'mini-n3'); okb = okb && o3[2] === '64.41' && near(num(o3[0]), LC.G[2], 0.0051) && near(num(o3[1]), LC.Q[2], 0.0051) && /β = 0\.52/.test(await svg('mini-n3')) && /β = 0\.48/.test(await svg('mini-n3'));
    ok(okb, '§3 the workbook frame read from the table: BC 0.40 and 0.33, w_max 47.67; CD 0.52 and 0.48, w_max 64.41 kN/m (G_k and Q_k as in the Lab\'s case FA1): ' + o.join(' ') + ' / ' + o3.join(' '));
    await set(page, 'mini-n3', { cs: 2, L: 6, a: 4, b: 5 }); o = await outs(page, 'mini-n3'); ok(near(num(o[0]), LC.G3[0], 0.0051) && near(num(o[1]), LC.Q3[0], 0.0051), '§3 G_k and Q_k of span AB are those of the Lab\'s case FA3: ' + o.join(' '));
    await set(page, 'mini-n3', { cs: 1, L: 8, a: 5, b: 5 }); const q1 = /β = 0\.46/.test(await svg('mini-n3')); await set(page, 'mini-n3', { cs: 1, L: 5, a: 6, b: 6 }); ok(q1 && /β = 0\.33 \(βvy\)/.test(await svg('mini-n3')) && /short side/.test(await all('mini-n3')), '§3 the quick checks: β_vx = 0.46 at l_y/l_x = 1.6 (case 1); a panel wider than the span puts the beam on its short side, β_vy = 0.33');
    o = await outs(page, 'mini-n4'); ok(o[0] === '217.87' && o[1] === '137.24' && o[3] === '217.63 · 137.03' && num(o[2]) < 0.3 && /FBA = 0\.43, FBC = 0\.57/.test(await txt('mini-n4')), '§4 case 1 after five cycles: M_B 217.87 and M_C 137.24 kN m; converged 217.63 and 137.03; F_BA 0.43, F_BC 0.57: ' + o.join(' '));
    bad = [];
    for (const pk of ['12', '23', '13', '2']) for (const n of [1, 2, 5, 8, 10]) {
      await set(page, 'mini-n4', { pat: pk, n }); o = await outs(page, 'mini-n4');
      const R = await lab.evaluate(([p, n]) => { const f = frameOf('fa3'), r = FRM.contBeam(f, p, n, 'q'), c = FRM.contBeam(f, p, 0, 'q'); return [r.final[1], r.final[3], c.final[1], c.final[3]]; }, [PAT[pk], n]), v = two(o[3]);
      if (!near(num(o[0]), R[0], 0.0051) || !near(num(o[1]), R[1], 0.0051) || !near(v[0], R[2], 0.0051) || !near(v[1], R[3], 0.0051)) bad.push(pk + '/' + n + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: M_B and M_C after 1, 2, 5, 8 and 10 cycles and at convergence are the Lab\'s (FRM.contBeam) for the four cases of Load Set 1: ' + bad.join(' | '));
    await set(page, 'mini-n4', { pat: '12', n: 1 }); ok(/leaves a real error/.test(await all('mini-n4')), '§4 one cycle is not enough, and the figure says so');
    const jump = t => page.evaluate(t => { [...document.querySelectorAll('#mini-n5 .mseg button')].find(b => b.textContent.trim() === t).click(); }, t);
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '136.27 208.89 2.37 161.39', '§5 case 1, span AB: 136.27 and 208.89 kN, x0 2.37 m, 161.39 kN m: ' + o.join(' '));
    await jump('Span BC'); o = await outs(page, 'mini-n5'); const oc = (await jump('Span CD'), await outs(page, 'mini-n5')); ok(o[0] === '176.70' && o[1] === '149.83' && o[3] === '69.00' && oc[0] === '114.86' && oc[1] === '69.11' && oc[3] === '77.89', '§5 spans BC and CD of case 1: 176.70, 149.83, 69.00 and 114.86, 69.11, 77.89: ' + o.join(' ') + ' / ' + oc.join(' '));
    await set(page, 'mini-n5', { w: 50, L: 6, ML: 120, MR: 180 }); o = await outs(page, 'mini-n5'); ok(o[0] === '140.00' && o[1] === '160.00', '§5 the quick check: V_L = 140 and V_R = 160 kN: ' + o.join(' '));
    await set(page, 'mini-n5', { w: 30, L: 6, ML: 220, MR: 140 }); o = await outs(page, 'mini-n5'); ok(num(o[3]) < 0 && /hogging along the whole span/.test(await txt('mini-n5')), '§5 a light span between large end moments hogs along its whole length: ' + o.join(' '));
    bad = [];
    for (const P of [{ w: 57.5, L: 6, ML: 0, MR: 215 }, { w: 30, L: 6, ML: 220, MR: 140 }, { w: 70, L: 8, ML: 260, MR: 0 }, { w: 20, L: 4, ML: 0, MR: 0 }, { w: 45.5, L: 5.5, ML: 95, MR: 180 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const R = await lab.evaluate(P => { const r = FRM.spanStat(P.w, P.L, -P.ML, P.MR); return { VL: r.VL, VR: r.VR, x0: r.x0, M: r.Mmax }; }, P);
      if (!near(num(o[0]), R.VL, 0.0051) || !near(num(o[1]), R.VR, 0.0051) || !near(num(o[2]), R.x0, 0.0051) || !near(num(o[3]), R.M, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§5: V_L, V_R, x0 and the span moment are the Lab\'s (FRM.spanStat) for five spans: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '172.58 12.32 64.03 56.03' && /64\.03 \+ 56\.03 = 120\.06/.test(await all('mini-n6')), '§6 joint A: ΔFEM 172.58, ΣK 12.32, 64.03 and 56.03 kN m; the beam end carries 120.06: ' + o.join(' '));
    await set(page, 'mini-n6', { joint: 'B' }); o = await outs(page, 'mini-n6'); ok(o.join(' ') === '85.25 16.07 24.25 21.22' && /172\.58 − 87\.33/.test(await txt('mini-n6')), '§6 joint B: ΔFEM 172.58 − 87.33 = 85.25, ΣK 16.07, 24.25 and 21.22 kN m: ' + o.join(' '));
    bad = [];
    for (const P of [{ joint: 'A', hc: 400, hl: 4 }, { joint: 'B', hc: 400, hl: 4 }, { joint: 'A', hc: 600, hl: 3 }, { joint: 'B', hc: 300, hl: 5 }, { joint: 'B', hc: 525, hl: 3.75 }]) {
      await set(page, 'mini-n6', P); o = await outs(page, 'mini-n6');
      const R = await lab.evaluate(P => FRM.colSub(Object.assign(frameOf('fa3'), { Ic: 300 * Math.pow(P.hc, 3) / 12 / 1e9, hl: P.hl }), P.joint === 'A' ? 0 : 1), P);
      if (!near(num(o[0]), R.dfem, 0.0051) || !near(num(o[1]), R.s, 0.0051) || !near(num(o[2]), R.Mcu, 0.0051) || !near(num(o[3]), R.Mcl, 0.0051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§6: ΔFEM, ΣK and the two column moments are the Lab\'s (FRM.colSub) for five joints: ' + bad.join(' | '));
    await set(page, 'mini-n2', { fr: 'n', pat: '13' });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 4 && N.calc.every(Boolean), 'the worked calculations of §3 to §6 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /hogging di sepanjang span/.test(document.querySelector('#mini-n2 .mout').textContent)), 'the BM button turns the figures to Malay');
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
