#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the section shape of Lab S2: the mini-Explorers inside the Notes (web/src/mini_s2.js on
   web/src/mini.js), two or three quick checks in every section, and their options in a new order on each visit.
     cd My_Lectures && python3 -m http.server 8765 &
     NODE_PATH=$(npm root -g) node SEAA3012-CE-Lab-II/S2-influence-lines/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes and against formulas written out here, at other inputs
   too. Phone: 390 px, no label leaves a drawing, no sideways scroll, the drawing and the numbers stay in view above
   the last control, controls at least 36 px high. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), PAGE = BASE + '/SEAA3012-CE-Lab-II/S2-influence-lines/index.html';
let total = 0, fails = 0;
const ok = (c, what) => { total++; if (!c) { fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace(/−/g, '-').replace(/[±+]/g, ''));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
const txt = (page, id) => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
const all = (page, id) => page.evaluate(id => document.getElementById(id).textContent, id);
const near = (a, b, tol) => Math.abs(a - b) <= tol;
const WHERE = 'mini-n3:s2-arm mini-n5:s2-udl mini-n6:s2-reduce mini-n7:s2-error', IDS = WHERE.split(' ').map(w => w.split(':')[0]);
// the influence lines of the model from its statics, written out here (moments about a support, the lever rule on CD)
const etaA = x => x <= 440 ? (250 - x) / 250 : x <= 690 ? -0.76 * (690 - x) / 250 : 0, etaB = x => x <= 440 ? x / 250 : x <= 690 ? 1.76 * (690 - x) / 250 : 0, etaE = x => x >= 690 ? (1130 - x) / 250 : x >= 440 ? 1.76 * (x - 440) / 250 : 0;
const integ = (f, a, b) => { let s = 0; const n = 20000; for (let i = 0; i < n; i++) s += f(a + (i + 0.5) * (b - a) / n) * (b - a) / n; return s; };      // midpoint rule
const open = async (browser, opt) => { const ctx = await browser.newContext(opt), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.route(u => !u.href.startsWith(BASE), r => r.abort());      // fonts, MathJax and the tutor Worker are not part of this test
  await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400); return { ctx, page, errs }; };

(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: 4 figures and their numbers');
    const { ctx, page, errs } = await open(browser, { viewport: { width: 1440, height: 900 } });
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.id + ':' + e.getAttribute('data-mini') + (e.querySelectorAll('svg *').length > 5 ? '' : ':empty')));
    ok(where.join(' ') === WHERE, 'the figures are in their sections, drawn: ' + where.join(' '));
    let o = await outs(page, 'mini-n3');
    ok(o.join(' | ') === '−0.760 | 1.760 | 0.000 | −0.76 · 1.76', '§3 the model, unit load at the tip C: η_A = −0.76, η_B = 1.76, nothing through the hinge: ' + o.join(' | '));
    await set(page, 'mini-n3', { x: 540 }); o = await outs(page, 'mini-n3'); ok(o[0] === '−0.456' && o[2] === '0.600', '§3 Step 3 at x = 540 mm: η_C = 0.6 and η_A = −0.456 (Worked example 1): ' + o.join(' | '));
    let bad = [];
    for (const x of [0, 100, 300, 440, 500, 600, 690]) { await set(page, 'mini-n3', { c: 190, x }); o = (await outs(page, 'mini-n3')).map(num); if (!near(o[0], etaA(x), 6e-4) || !near(o[1], etaB(x), 6e-4)) bad.push(x + ': ' + o.join(' | ')); }
    ok(!bad.length, '§3 with c = 190 mm: η_A and η_B equal the lines of Steps 1 and 3 written out here, at seven positions: ' + bad.join(' ; '));
    bad = [];
    for (const [c, x] of [[0, 250], [100, 350], [250, 500], [250, 620], [60, 400]]) {
      await set(page, 'mini-n3', { c, x }); o = (await outs(page, 'mini-n3')).map(num); const tc = 250 + c, td = tc + 250;
      // statics of beam ABC, written out: the force on ABC is the unit load itself, or the hinge force at the tip; moments about B, then about A
      const F = x <= tc ? 1 : (td - x) / 250, at = x <= tc ? x : tc, RA = F * (250 - at) / 250, RB = F * at / 250;
      if (!near(o[0], RA, 6e-4) || !near(o[1], RB, 6e-4) || !near(o[0] + o[1], F, 1.2e-3)) bad.push(c + ',' + x + ': ' + o.join(' | '));
    }
    ok(!bad.length, '§3 with other cantilever lengths: moments about B and about A, written out here, give the same η_A and η_B, and they add up to the force on ABC: ' + bad.join(' ; '));
    await set(page, 'mini-n3', { c: 0, x: 250 }); o = await outs(page, 'mini-n3'); ok(o[3] === '0.00 · 1.00' && /nothing pulls A down/.test(await all(page, 'mini-n3')), '§3 with c = 0: no uplift at A, η_B = 1 at the tip: ' + o[3]);
    await set(page, 'mini-n3', { c: 190, x: 440 });

    o = await outs(page, 'mini-n5');
    ok(o.join(' | ') === '125.0 | 1.25', '§5 Worked example 2, AB only: area +125 mm, R_A = 1.25 kgf: ' + o.join(' | '));
    await set(page, 'mini-n5', { a: 250, b: 690 }); o = await outs(page, 'mini-n5'); ok(o.join(' | ') === '−167.2 | −1.67', '§5 BC and CD: area −167.2 mm, R_A = −1.67 kgf: ' + o.join(' | '));
    await set(page, 'mini-n5', { a: 0, b: 1130 }); o = await outs(page, 'mini-n5'); ok(o.join(' | ') === '−42.2 | −0.42' && /positive \+125\.0 · negative −167\.2/.test(await txt(page, 'mini-n5')), '§5 the whole model: area −42.2 mm (+125.0 and −167.2), R_A = −0.42 kgf: ' + o.join(' | '));
    await set(page, 'mini-n5', { a: 250, b: 440 }); o = await outs(page, 'mini-n5'); ok(o[0] === '−72.2', '§5 BC alone: −72.2 mm: ' + o[0]);
    await set(page, 'mini-n5', { key: 'E', a: 0, b: 1130, w: 0.015 }); o = await outs(page, 'mini-n5'); ok(o.join(' | ') === '607.2 | 9.11', '§5 Explorer task 5: the net area under η_E is 607.2 mm, and w = 0.015 kg/mm gives 9.11 kgf: ' + o.join(' | '));
    bad = [];
    for (const [key, f, a, b, w] of [['A', etaA, 130, 610, 0.02], ['B', etaB, 900, 60, 0.005], ['E', etaE, 500, 1000, 0.03], ['A', etaA, 700, 1130, 0.01], ['B', etaB, 300, 300, 0.01]]) {
      await set(page, 'mini-n5', { key, a, b, w }); o = (await outs(page, 'mini-n5')).map(num); const A = integ(f, Math.min(a, b), Math.max(a, b));
      if (!near(o[0], A, 0.06) || !near(o[1], w * A, 0.006)) bad.push(key + ' ' + a + '–' + b + ': ' + o.join(' | ') + ' against ' + A.toFixed(2));
    }
    ok(!bad.length, '§5: the area equals ∫ η dx by the midpoint rule on the lines written out here, and R = w × area, for five loads (ends in either order, zero length too): ' + bad.join(' ; '));
    await set(page, 'mini-n5', { key: 'A', a: 0, b: 250, w: 0.01 });

    o = await outs(page, 'mini-n6');
    ok(o.join(' | ') === '0.22 | 0.200 | +0.020 | +10.0 %' && /small ordinate/.test(await txt(page, 'mini-n6')), '§6 halt 2, gauge A, one division too many: η_test = 0.22 against 0.200, +0.020, which is 10 %: ' + o.join(' | '));
    await set(page, 'mini-n6', { h: 0, div: 51 }); o = await outs(page, 'mini-n6'); ok(o.join(' | ') === '1.02 | 1.000 | +0.020 | +2.0 %', '§6 at A the same division is 2 %: ' + o.join(' | '));
    await set(page, 'mini-n6', { h: 12, div: 1 }); o = await outs(page, 'mini-n6'); ok(o[1] === '0.000' && o[3] === 'undefined' && /theory is zero/.test(await txt(page, 'mini-n6')), '§6 at E the theory for gauge A is zero: no percentage: ' + o.join(' | '));
    await set(page, 'mini-n6', { key: 'B', h: 6, div: 44 }); o = await outs(page, 'mini-n6'); ok(o[0] === '0.88' && o[1] === '1.760', '§6 quick check: 44 divisions give 0.88; at C the theory for gauge B is 1.760: ' + o.join(' | '));
    bad = []; const HX = [0, 100, 200, 250, 300, 400, 440, 500, 600, 690, 700, 800, 880, 900, 1000, 1100, 1130];
    for (const [key, f] of [['A', etaA], ['B', etaB], ['E', etaE]]) for (let h = 0; h < 17; h++) { await set(page, 'mini-n6', { key, h, div: 7 }); o = (await outs(page, 'mini-n6')).map(num); if (!near(o[1], f(HX[h]), 6e-4) || !near(o[0], 7 * 0.05 / 2.5, 1e-9) || !near(o[2], 0.14 - f(HX[h]), 1.1e-3)) bad.push(key + h + ': ' + o.join(' | ')); }
    ok(!bad.length, '§6: the theory at all 17 halts for gauges A, B and E equals the lines written out here; η_test = divisions × 0.05/2.5: ' + bad.join(' ; '));
    await set(page, 'mini-n6', { key: 'A', h: 2, div: 11 });

    o = await outs(page, 'mini-n7');
    ok(o.join(' | ') === '±0.020 | ±0.020 | ±0.03 | 15 %', '§7 the table: ±0.020 from 5 mm on ABC, ±0.020 from one division, ±0.03 together, 15 % of an ordinate of 0.2: ' + o.join(' | '));
    await set(page, 'mini-n7', { eta: 1 }); o = await outs(page, 'mini-n7'); ok(o[3] === '3 %', '§7: the same ±0.03 is 3 % of the ordinate at A: ' + o[3]);
    await set(page, 'mini-n7', { on: 'CD' }); o = await outs(page, 'mini-n7'); ok(o[0] === '±0.015', '§7 on CD: 0.76/250 × 5 = ±0.015 (quick check): ' + o[0]);
    bad = [];
    for (const P of [{ dx: 10, n: 2, on: 'ABC', eta: 0.5 }, { dx: 0, n: 1.5, on: 'CD', eta: 0.3 }, { dx: 8, n: 0, on: 'CD', eta: 0.9 }]) {
      await set(page, 'mini-n7', P); o = (await outs(page, 'mini-n7')).map(num); const e1 = (P.on === 'ABC' ? 1 : 0.76) / 250 * P.dx, e2 = P.n * 0.02, c = Math.round(Math.hypot(e1, e2) * 100) / 100;
      if (!near(o[0], e1, 6e-4) || !near(o[1], e2, 6e-4) || !near(o[2], c, 1e-9) || !near(o[3], 100 * c / P.eta, 0.51)) bad.push(JSON.stringify(P) + ': ' + o.join(' | '));
    }
    ok(!bad.length, '§7: slope × Δx, n × 0.05/2.5, their root sum of squares and the percentage, written out here, for three cases: ' + bad.join(' ; '));
    await set(page, 'mini-n7', { dx: 5, n: 1, on: 'ABC', eta: 0.2 });

    group('quick checks');
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].filter(x => /^n[1-8]$/.test(x.id)).map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('.qc')].map(q => q.getAttribute('data-qc')),
      three: [...document.querySelectorAll('.qc')].every(q => q.querySelectorAll('.opt').length === 3 && q.querySelector('.opt[data-v="' + q.getAttribute('data-ans') + '"]') && q.querySelector('.fb')) }));
    ok(N.qc.length === 8 && N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length && N.ids.length === 16, 'two or three quick checks in each of the eight sections, sixteen in all, every id used once: ' + N.qc.join(' '));
    ok(N.three, 'every quick check has three options, one of them its answer, and a feedback');
    // answer one rightly and one wrongly; the state must hold after a reload although the order is new
    await page.evaluate(() => { const q = id => document.querySelector('.qc[data-qc="' + id + '"]'); q('qc12').querySelector('.opt[data-v="a"]').click(); q('qc14').querySelector('.opt[data-v="c"]').click(); });
    const st = () => page.evaluate(() => ['qc12', 'qc14'].map(id => { const q = document.querySelector('.qc[data-qc="' + id + '"]'); return [...q.querySelectorAll('.opt')].map(o => o.getAttribute('data-v') + ':' + (o.dataset.state || '-')).sort().join(' ') + ' fb:' + !q.querySelector('.fb').hidden; }));
    const s1 = await st(); await page.waitForTimeout(300);
    ok(s1[0] === 'a:right b:- c:- fb:true' && s1[1] === 'a:right b:- c:wrong fb:true', 'a right answer is marked right; a wrong one is marked wrong and the right one shown; the feedback opens: ' + s1.join(' | '));
    const orders = new Set(); let kept = true;
    for (let i = 0; i < 8; i++) { await page.reload(); await page.waitForFunction(() => window.RZ && window.RZMini); orders.add(await page.evaluate(() => [...document.querySelectorAll('.qc')].map(q => [...q.querySelectorAll('.opt')].map(o => o.getAttribute('data-v')).join('')).join(' '))); const s2 = await st(); if (s2.join('|') !== s1.join('|')) kept = false; }
    ok(orders.size >= 7, 'the options come in a new order on each visit: ' + orders.size + ' different orders of the sixteen quick checks in 8 visits');
    ok(kept, 'the answers given stay marked on the same options after each reload');
    await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(300);
    await page.click('#btn-lang'); await page.waitForTimeout(300);
    ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /laporkan yang ini/.test(document.querySelector('#mini-n6 .mout').textContent) && document.documentElement.getAttribute('data-lang') === 'ms'), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const P = await open(browser, { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = P.page;
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of IDS) {
      const r = await pg.evaluate(id => { const m = document.getElementById(id), cs = [...m.querySelectorAll('.mctl input[type=range], .mctl .mseg')].filter(e => e.getBoundingClientRect().height > 0), last = cs[cs.length - 1];
        scrollTo(0, last.getBoundingClientRect().bottom + scrollY - innerHeight + 30); const f = m.querySelector('.mfig').getBoundingClientRect(), o = m.querySelector('.mout').getBoundingClientRect(), l = last.getBoundingClientRect(), nav = document.querySelector('.navwrap').getBoundingClientRect(), s = m.querySelector('svg').getBoundingClientRect();
        return { view: f.top >= nav.bottom - 1 && o.bottom <= l.top + 1 && l.bottom <= innerHeight, at: [Math.round(f.top), Math.round(nav.bottom), Math.round(o.bottom), Math.round(l.top), Math.round(l.bottom), innerHeight].join(' '), texts: [...m.querySelectorAll('svg text')].filter(t => { const b = t.getBoundingClientRect(); return b.left < s.left - 1 || b.right > s.right + 1 || b.top < s.top - 1 || b.bottom > s.bottom + 1; }).map(t => t.textContent),
          small: [...m.querySelectorAll('input[type=range], .mseg button')].filter(e => e.getBoundingClientRect().height > 0 && e.getBoundingClientRect().height < 35.5).length }; }, id);
      ok(r.view, `${id}: the drawing and the numbers are in view above the last control (${r.at})`); ok(!r.texts.length, `${id}: no label leaves the drawing: ${r.texts.join(' / ')}`); ok(!r.small, `${id}: controls at least 36 px high`);
    }
    ok(!P.errs.length, 'no errors: ' + P.errs.join(' | ')); await P.ctx.close();
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
