#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 4 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/04-frame-analysis-2/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Examples 2 and 3, the tables of §3 and §5) and
   against the Frame Lab (FRM.mdist, FRM4.sub1, FRM4.sub2beam and FRM4.compare in labs/frame.html), which mdist(),
   sub1(), sub2run() and compare() of web/src/mini.js follow.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/04-frame-analysis-2/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/frame.html';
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
    ok(where.join(' ') === 'mini-n2:u4-df:true mini-n3:u4-one:true mini-n4:u4-two:true mini-n5:u4-cmp:true', 'one figure in §2 to §5, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof FRM4 === 'object' && typeof frameOf === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id), svg = id => page.evaluate(id => [...document.querySelectorAll('#' + id + ' svg text')].map(t => t.textContent).join(' | '), id), all = id => page.evaluate(id => document.getElementById(id).textContent, id);
    const near = (a, b, tol) => Math.abs(a - b) <= tol, two = (o, sep) => o.split(sep || ' · ').map(num);
    let o = await outs(page, 'mini-n2'); ok(o.join(' ') === '16.07 0.467 0.284 0.249', '§2 joint A of Example 2: ΣK 16.07, F_AB 0.467, F_c,u 0.284, F_c,l 0.249: ' + o.join(' '));
    await set(page, 'mini-n2', { joint: 'B' }); o = await outs(page, 'mini-n2'); ok(o.join(' ') === '23.57 0.318 0.194 0.170', '§2 joint B: ΣK 23.57, F_BA = F_BC 0.318, F_c,u 0.194, F_c,l 0.170: ' + o.join(' '));
    let bad = [];
    for (const P of [{ joint: 'A', hc: 400, L: 6 }, { joint: 'B', hc: 400, L: 6 }, { joint: 'A', hc: 600, L: 4 }, { joint: 'B', hc: 300, L: 8 }, { joint: 'B', hc: 475, L: 5.5 }]) {
      await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2');
      const R = await lab.evaluate(P => { const f = Object.assign(frameOf('fa3'), { L: [P.L, P.L, P.L], Ic: 300 * Math.pow(P.hc, 3) / 12 / 1e9 }), r = FRM.mdist({ n: 3, L: f.L, w: [10, 10, 10], kb: f.L.map(l => 10 * f.Ib / l), kcu: new Array(4).fill(10 * f.Ic / f.hu), kcl: new Array(4).fill(10 * f.Ic / f.hl), ncyc: 1 }), j = P.joint === 'A' ? 0 : 1; return { S: r.sumK[j], Fb: r.df[2 * j], Fu: r.dfu[j], Fl: r.dfl[j] }; }, P);
      if (!near(num(o[0]), R.S, 0.0051) || !near(num(o[1]), R.Fb, 0.00051) || !near(num(o[2]), R.Fu, 0.00051) || !near(num(o[3]), R.Fl, 0.00051) || !near(num(o[1]) * (P.joint === 'A' ? 1 : 2) + num(o[2]) + num(o[3]), 1, 0.0021)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§2: ΣK and the factors are the Lab\'s (FRM.mdist) for five joints, and add up to 1: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '95.63 200.39 184.52 51.00 · 44.63' && /113\.51/.test(await svg('mini-n3')) && /81\.96/.test(await svg('mini-n3')) && /55\.41/.test(await svg('mini-n3')), '§3 case 1 after four cycles: 95.63 at A, 200.39 and 184.52 at B, columns 51.00 and 44.63 at A, spans 113.51, 81.96, 55.41 kN m: ' + o.join(' '));
    await set(page, 'mini-n3', { c: 2 }); o = await outs(page, 'mini-n3'); ok(o[0] === '104.84' && /converged 105\.29/.test(await txt('mini-n3')) && /123\.04/.test(await svg('mini-n3')), '§3 case 3: the largest hogging at A, 104.84 kN m (converged 105.29), and 123.04 in AB: ' + o.join(' '));
    bad = [];
    for (const c of [0, 1, 2, 3]) for (const n of [1, 2, 4, 8]) {
      await set(page, 'mini-n3', { c, n }); o = await outs(page, 'mini-n3'); const s = await svg('mini-n3');
      const R = await lab.evaluate(([c, n]) => { const r = FRM4.sub1(frameOf('fa3'), n).cases[c]; return { f: r.r.final, cu: r.r.Mcu, cl: r.r.Mcl, sp: [0, 1, 2].map(q => r.st[q].Mmax) }; }, [c, n]), v = two(o[3]);
      if (!near(num(o[0]), -R.f[0], 0.0051) || !near(num(o[1]), R.f[1], 0.0051) || !near(num(o[2]), -R.f[2], 0.0051) || !near(v[0], R.cu[0], 0.0051) || !near(v[1], R.cl[0], 0.0051) || R.sp.some(x => s.indexOf(x.toFixed(2).replace('-', '−')) < 0)) bad.push(c + '/' + n + ': ' + o.join(' '));
    }
    ok(!bad.length, '§3: beam, column and span moments are the Lab\'s (FRM4.sub1) for the four cases after 1, 2, 4 and 8 cycles: ' + bad.join(' | '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '0.378 97.09 195.45 114.94' && /ΣK = 19\.82/.test(await txt('mini-n4')), '§4 beam AB, AB and BC loaded: F_BA 0.378 (ΣK 19.82), M_AB 97.09 and M_BA 195.45 kN m: ' + o.join(' '));
    await set(page, 'mini-n4', { c: 2 }); o = await outs(page, 'mini-n4'); ok(o[1] === '105.09' && o[2] === '168.80' && o[3] === '122.91', '§4 beam AB with BC light: 105.09, 168.80 and a span moment of 122.91 kN m: ' + o.join(' '));
    await set(page, 'mini-n4', { b: 1, c: 0 }); o = await outs(page, 'mini-n4'); const o4 = (await set(page, 'mini-n4', { c: 3 }), await outs(page, 'mini-n4')); ok(o[1] === '175.27' && o4[1] === '146.56' && o4[2] === '146.56' && o4[3] === '98.33', '§4 beam BC: 175.27 kN m at B with AB and BC loaded; 146.56 at each end and 98.33 in the span with BC alone: ' + o.join(' ') + ' / ' + o4.join(' '));
    await set(page, 'mini-n4', { b: 0, c: 1 }); o = await outs(page, 'mini-n4'); const o5 = (await set(page, 'mini-n4', { c: 3 }), await outs(page, 'mini-n4')); ok(o.join(' ') === o5.join(' ') && /cases 2 and 4 are the same loading/.test(await all('mini-n4')), '§4 for beam AB cases 2 and 4 are one loading: CD is outside its sub-frame');
    bad = [];
    for (const b of [0, 1]) for (const c of [0, 1, 2, 3]) {
      await set(page, 'mini-n4', { b, c }); o = await outs(page, 'mini-n4');
      const R = await lab.evaluate(([b, c]) => { const S = FRM4.sub2beam(frameOf('fa3'), b, 4), p = FRM4.ls1(3)[c], l = S.sIdx.map(i => p[i]), k = S.cases.find(x => x.pat.every((v, i) => v === l[i])), m = S.main; return { hL: -k.r.final[2 * m], hR: k.r.final[2 * m + 1], M: k.st[m].Mmax, F: k.r.df[b === 0 ? 1 : 2] }; }, [b, c]);
      if (!near(num(o[0]), R.F, 0.00051) || !near(num(o[1]), R.hL, 0.0051) || !near(num(o[2]), R.hR, 0.0051) || !near(num(o[3]), R.M, 0.0051)) bad.push(b + '/' + c + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: the factor at B, the end moments and the span moment are the Lab\'s (FRM4.sub2beam, four cycles) for both beams and four cases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '104.84 123.04 200.39 30.00' && /186\.58 \(\+52 %\)/.test(await txt('mini-n5')) && /217\.87 \(\+9 %\)/.test(await txt('mini-n5')) && /24\.25 \(−19 %\)/.test(await txt('mini-n5')) && /columns 120\.06/.test(await txt('mini-n5')), '§5 the notes\' table: one-level 104.84, 123.04, 200.39 and 30.00 kN m; the continuous beam +52 % and +9 %, the one-free-joint column −19 %, 120.06 from the columns at A: ' + o.join(' '));
    bad = [];
    for (const P of [{ fr: 'n', hc: 400 }, { fr: 'w', hc: 400 }, { fr: 'n', hc: 200 }, { fr: 'w', hc: 600 }, { fr: 'n', hc: 525 }]) {
      await set(page, 'mini-n5', P); o = await outs(page, 'mini-n5'); const t = await txt('mini-n5'), s = await svg('mini-n5');
      const R = await lab.evaluate(P => { const c = FRM4.compare(Object.assign(frameOf(P.fr === 'n' ? 'fa3' : 'fa1'), { Ic: 300 * Math.pow(P.hc, 3) / 12 / 1e9 })), by = {}; c.forEach(e => { by[e.id] = e; }); return by; }, P);
      if (!near(num(o[0]), R.hA.v[2], 0.0051) || !near(num(o[1]), R.sAB.v[2], 0.0051) || !near(num(o[2]), R.hBab.v[2], 0.0051) || !near(num(o[3]), R.cB.v[2], 0.0051) || t.indexOf(R.sAB.v[0].toFixed(2)) < 0 || t.indexOf(R.hBab.v[0].toFixed(2)) < 0 || t.indexOf(R.cB.v[0].toFixed(2)) < 0 || t.indexOf(R.hA.endA.toFixed(2)) < 0 || ['hA', 'hBab', 'hBbc', 'sAB', 'sBC', 'cA', 'cB'].some(k => s.indexOf(R[k].v[2].toFixed(0)) < 0)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§5: the effects by the three methods are the Lab\'s (FRM4.compare) for two frames and four column depths: ' + bad.join(' | '));
    await set(page, 'mini-n2', { joint: 'B', hc: 400, L: 6 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 3 && N.calc.every(Boolean), 'the worked calculations of §2, §3 and §4 are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /setiap beam/.test(document.querySelector('#mini-n2 .mout').textContent)), 'the BM button turns the figures to Malay');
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
