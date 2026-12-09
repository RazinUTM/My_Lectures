#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 8 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/08-columns-2/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the Column Lab's own strain compatibility (nmAt, mrd8, asReq8 in labs/column.html) and
   against the worked numbers of the notes (Worked Example 8.1 and the quick checks). Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/08-columns-2/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/column.html';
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
    ok(where.join(' ') === 'n1:u8-med:true n2:u8-nm1:true n3:u8-nm:true n4:u8-chart:true n5:u8-bars:true n6:u8-links:true', 'one figure in each section, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof nmAt === 'function');
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '4.5 100.8 48.0 100.8 kN m', '§1 Worked Example 8.1: ' + o.join(' '));
    await set(page, 'mini-n1', { N: 1500, M: 40, l0: 3200, h: 300 }); o = await outs(page, 'mini-n1'); ok(o[1] === '52.0' && o[2] === '30.0' && o[3] === '52.0 kN m', '§1 the quick check of the section (52.0 kN m): ' + o.join(' '));
    await set(page, 'mini-n1', { M: 15, l0: 3000 }); o = await outs(page, 'mini-n1'); ok(o[1] === '26.3' && o[3] === '30.0 kN m' && await page.evaluate(() => /minimum governs/.test(document.querySelector('#mini-n1 .mnote').textContent)), '§1 the interior column of the notes: the minimum governs: ' + o.join(' '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '1195.1 174.9 174.9 1195 188.6', '§2 the balance point of the notes: ' + o.join(' '));
    let bad = [], n = 0;
    for (const phi of [16, 25, 32]) for (const x of [30, 120, 219.6, 300, 400, 520, 800]) { await set(page, 'mini-n2', { phi, x }); o = (await outs(page, 'mini-n2')).map(num);
      const r = await lab.evaluate(([phi, x]) => { const A = 2 * barA8(phi), q = nmAt(x, 400, 400, [[44, A], [356, A]], 30); return [q.Fc, q.N, q.M]; }, [phi, x]); n++;
      if (Math.abs(o[0] - r[0]) > 0.051 || Math.abs(o[3] - r[1]) > 0.51 || Math.abs(o[4] - r[2]) > 0.051) bad.push(`phi ${phi} x ${x}: ${o} / ${r}`); }
    ok(!bad.length, `§2: ${n} states give the Lab's F_c, N and M: ${bad.slice(0, 2).join(' | ')}`);
    o = await outs(page, 'mini-n3'); ok(o[0] === '107.5' && o[1] === '1195' && o[2] === 'Safe', '§3 Worked Example 8.1: M_Rd = 107.5 at 2400 kN, safe: ' + o.join(' '));
    await set(page, 'mini-n3', { N: 600, M: 140 }); o = await outs(page, 'mini-n3'); const at600 = o[0]; await set(page, 'mini-n3', { N: 900 }); o = await outs(page, 'mini-n3');
    ok(at600 === '147.9' && o[0] === '175.1' && o[2] === 'Safe', '§3 the quick check of the section: M_Rd rises from 147.9 to 175.1 kN m between 600 and 900 kN: ' + at600 + ' ' + o[0]);
    await set(page, 'mini-n3', { N: 300 }); ok((await outs(page, 'mini-n3'))[2] === 'Not safe', '§3 below balance a smaller N is the worse case: 140 kN m is not safe at 300 kN');
    bad = []; n = 0;
    for (const phi of [16, 20, 32]) for (const N of [0, 500, 1200, 2000, 2800]) { await set(page, 'mini-n3', { phi, N }); o = (await outs(page, 'mini-n3')).map(num);
      const r = await lab.evaluate(([phi, N]) => { const A = 2 * barA8(phi), q = mrd8(N, 400, 400, [[44, A], [356, A]], 30); return q ? q.M : 0; }, [phi, N]); n++; if (Math.abs(o[0] - r) > 0.051) bad.push(`phi ${phi} N ${N}: ${o[0]} / ${r}`); }
    ok(!bad.length, `§3: ${n} states give the Lab's M_Rd: ${bad.slice(0, 2).join(' | ')}`);
    o = await outs(page, 'mini-n4'); ok(o[0] === '0.50' && o[1] === '0.0525' && o[2] === '0.08', '§4 Worked Example 8.1: ν = 0.50, μ = 0.0525, ω = 0.08: ' + o.join(' '));
    bad = []; n = 0;
    for (const d2h of [0.1, 0.15, 0.2]) for (const [N, M, h] of [[2400, 100.8, 400], [1500, 200, 350], [800, 150, 300], [3500, 60, 450], [4000, 400, 400]]) { await set(page, 'mini-n4', { d2h, N, M, h }); o = await outs(page, 'mini-n4');
      const r = await lab.evaluate(([N, M, h, d2h]) => asReq8(N, M, h, h, d2h * h, 30), [N, M, h, d2h]); n++; if (isFinite(r) ? Math.abs(num(o[3]) - r) > 0.51 : o[3] !== '–') bad.push(`${d2h} ${N} ${M} ${h}: ${o[3]} / ${r}`); }
    ok(!bad.length, `§4: ${n} states give the Lab's A_s: ${bad.slice(0, 2).join(' | ')}`);
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '552 6400 4H16', '§5 Worked Example 8.1: ' + o.join(' '));
    await set(page, 'mini-n5', { N: 1800, h: 300, req: 380 }); o = await outs(page, 'mini-n5'); ok(o[0] === '414' && o[2] === '4H12', '§5 the quick check of the section (414 mm²): ' + o.join(' '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === 'H6 320 192 H6-300' && await page.evaluate(() => /H6-175/.test(document.querySelector('#mini-n6 .mout').textContent)), '§6 Worked Example 8.1: H6-300, closer zones H6-175: ' + o.join(' '));
    await set(page, 'mini-n6', { pmax: 25 }); o = await outs(page, 'mini-n6'); ok(o[0] === 'H8' && o[1] === '320', '§6 the quick check (4H25 + 4H16, 400): 320 mm, H8: ' + o.join(' '));
    await set(page, 'mini-n6', { pmax: 32, pmin: 32, b: 300 }); o = await outs(page, 'mini-n6'); ok(o[0] === 'H8' && o[1] === '300', '§6 4H32 in 300 × 300: H8 at 300 (b governs): ' + o.join(' '));
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 5 && N.calc.every(Boolean), 'five worked calculations, folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent)), 'the BM button turns the figures to Malay');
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
