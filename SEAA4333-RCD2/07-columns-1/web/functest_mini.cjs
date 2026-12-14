#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 7 (shared/mini.js and web/src/mini.js) and of
   the phone view of the page (the full-screen Explorer, the folded description, the compact tab bar).

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_mini.cjs http://localhost:8765 [folder for screenshots]
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks, and against what:
   - the four figures are in their sections (§3 to §6), in both languages, light and dark, with no page errors;
   - their numbers against the Column Lab's own functions (axisCalc, labs/column.html) for a grid of states,
     and against the notes: the table of §4 (k = 0.1 gives 0.59 l braced and 1.22 l unbraced), Worked Example 7.1
     (n = 0.941, C = 2.28, lambda_lim = 36.2, slender at 36.8), EC2 Figure 5.7 (0.5, 0.7, 1, 2 times l);
   - a change shows the value before it; Reset returns to the start;
   - on a phone (390 px): no sideways scroll, controls at least 36 px high, the drawing and the numbers stay in
     view while the last slider is on screen, the description starts folded, the Explorer opens full screen
     from a "Try it yourself" box on the right tab, and both the bar and the phone's Back lead back. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '';
const PAGE = BASE + '/SEAA4333-RCD2/07-columns-1/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/column.html';
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const group = name => console.log('· ' + name);
async function open(browser, opt = {}){
  const phone = (opt.vp || {}).width < 700;
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, isMobile: phone, hasTouch: phone });
  if (opt.prefs) await ctx.addInitScript(p => { try { localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs);
  const page = await ctx.newPage(), errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  return { ctx, page, errs };
}
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => t === '∞' ? Infinity : parseFloat(t.replace('−', '-'));
const set = (page, id, k, v) => page.evaluate(([id, k, v]) => document.getElementById(id).__mini.set(k, v), [id, k, v]);

(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: the four figures and their numbers');
    const { ctx, page, errs } = await open(browser, { prefs: { lang: 'en', theme: 'light' } });
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => { RZ.show('notes'); if (window.RZSubtabs) RZSubtabs.show('notes', 'all'); }); await page.waitForTimeout(400);   /* every section on screen: the Notes show one at a time (sub-tabs, 14 Dec 2026) */
    const where = await page.evaluate(() => ['mini-n3', 'mini-n4', 'mini-n5', 'mini-n6'].map(id => { const e = document.getElementById(id); return e && e.closest('section.nsec').id + ':' + e.getAttribute('data-mini') + ':' + e.querySelectorAll('svg *').length; }));
    ok(where.join(' ').replace(/:\d+/g, '') === 'n3:u7-ends n4:u7-kl0 n5:u7-lam n6:u7-lim' && where.every(w => +w.split(':')[2] > 5), 'four figures, one in each of §3 to §6, each drawn: ' + where.join(' '));
    // §3
    for (const [c, beta] of [['pp', 1], ['fp', 0.699], ['fx', 0.5], ['fs', 1], ['ff', 2]]) { await set(page, 'mini-n3', 'c', c); const o = await outs(page, 'mini-n3'); ok(Math.abs(num(o[0]) - 4 * beta) < 0.006 && Math.abs(num(o[1]) - 1 / (beta * beta)) < 0.006, `§3 ${c}: l0 = ${o[0]} m, N_cr ratio ${o[1]}`); }
    await set(page, 'mini-n3', 'c', 'pp'); await set(page, 'mini-n3', 'l', 8); ok(num((await outs(page, 'mini-n3'))[1]) === 0.25, '§3: twice the length, a quarter of the buckling load');
    // §4 against the Lab
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof axisCalc === 'function');
    let n = 0, bad = [];
    for (const brace of ['braced', 'unbraced']) for (const nb of [0, 1, 2]) for (const hb of [300, 500, 800]) for (const L of [3, 6, 9.5]) for (const h of [200, 350, 600]) {
      for (const [k, v] of [['brace', brace], ['n', nb], ['hb', hb], ['L', L], ['h', h]]) await set(page, 'mini-n4', k, v);
      const o = (await outs(page, 'mini-n4')).map(num);
      const r = await lab.evaluate(([brace, nb, hb, L, h]) => { const q = axisCalc({ brace, base: 'same', b: 275, h, H: 5000, N: 0, fck: 30, zb: 250, zh: hb, zL1: nb >= 1 ? L : 0, zL2: nb >= 2 ? L : 0, yb: 250, yh: 400, yL1: 4, yL2: 4, Mzt: 0, Mzb: 0, Myt: 0, Myb: 0, cz: 'single', cy: 'single' }, 'z'); return [q.k2, q.l, q.l0]; }, [brace, nb, hb, L, h]);
      n++; const same = (a, b, tol) => (a === b) || Math.abs(a - b) <= tol;
      if (!(same(o[0], r[0], 0.00051) && same(o[1], r[1], 0.51) && same(o[2], r[2], 0.51))) bad.push(`${brace} n=${nb} hb=${hb} L=${L} h=${h}: mini ${o} lab ${r}`);
    }
    ok(!bad.length, `§4: ${n} states give the Lab's k, l and l0: ${bad.slice(0, 3).join(' | ')}`);
    await page.click('#mini-n4 .mreset'); let o = await outs(page, 'mini-n4'); ok(o.join(' ') === '0.126 4500 2741', '§4 Reset: ' + o.join(' '));
    await set(page, 'mini-n4', 'hb', 800); o = await outs(page, 'mini-n4');
    ok(o[0] === '0.100' && Math.abs(num(o[2]) / num(o[1]) - 0.591) < 0.001, '§4: k at its floor of 0.1 gives 0.59 l braced (the table of §4): ' + o.join(' '));
    ok(await page.evaluate(() => /was 0\.126/.test(document.querySelector('#mini-n4 .mout').textContent) && /floor of 0\.1/.test(document.querySelector('#mini-n4 .mnote').textContent)), '§4: the value before the change is shown, and the note names the floor');
    await set(page, 'mini-n4', 'brace', 'unbraced'); o = await outs(page, 'mini-n4'); ok(Math.abs(num(o[2]) / num(o[1]) - 1.225) < 0.001, '§4: k = 0.1 unbraced gives 1.22 l: ' + o.join(' '));
    // §5
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '27.7 35.2', '§5: 2795 mm and 275 × 350 give λ = 27.7 about z and 35.2 about y: ' + o.join(' '));
    await set(page, 'mini-n5', 'l0', 3000); await set(page, 'mini-n5', 'b', 250); await set(page, 'mini-n5', 'h', 500); o = await outs(page, 'mini-n5'); ok(o.join(' ') === '20.8 41.6', '§5: the quick check of the section (250 × 500, 3.0 m): ' + o.join(' '));
    // §6
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '0.941 2.28 36.2 Slender', '§6: Worked Example 7.1 about z: ' + o.join(' '));
    await set(page, 'mini-n6', 'rm', 1); o = await outs(page, 'mini-n6'); ok(o[1] === '0.70' && o[2] === '11.1', '§6: r_m = 1 gives C = 0.7 and the limit 11.1 (the example about y): ' + o.join(' '));
    await set(page, 'mini-n6', 'rm', -0.58); await set(page, 'mini-n6', 'N', 1000); o = await outs(page, 'mini-n6'); ok(o[3] === 'Non-slender' && Math.abs(num(o[2]) - 15.4 * 2.28 / Math.sqrt(1000 / 1275)) < 0.06, '§6: a smaller N_Ed raises the limit and the verdict changes: ' + o.join(' '));
    if (SHOTS) for (const id of ['mini-n3', 'mini-n4', 'mini-n5', 'mini-n6']) await page.locator('#' + id).screenshot({ path: `${SHOTS}/${id}-1440.png` });
    // the shape of a notes section (9 Dec 2026): folded worked calculations in LaTeX, two or three quick checks
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => ({ id: d.id, open: d.open, steps: d.querySelectorAll('ol.csteps li').length, svg: d.querySelectorAll('ol.csteps li .eqwrap svg').length, tex: [...d.querySelectorAll('.eqwrap')].every(w => (w.getAttribute('data-tex') || '').length > 5) })), more: [...document.querySelectorAll('#v-notes details.more')].map(d => d.open) }));
    ok(N.qc.every(n => n >= 2 && n <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section, each with its own id: ' + N.qc.join(' '));
    ok(N.calc.length === 2 && N.calc.every(c => !c.open && c.steps >= 5 && c.svg === c.steps && c.tex), 'the worked calculations of §4 and §6 start folded, every step a rendered equation that keeps its LaTeX: ' + JSON.stringify(N.calc));
    ok(N.more.length === 1 && !N.more[0], 'the side note of §5 starts folded');
    await page.click('#calc-n4 > summary'); await page.waitForTimeout(200);
    ok(await page.evaluate(() => { const d = document.getElementById('calc-n4'); return d.open && [...d.querySelectorAll('.eqwrap svg')].every(v => v.getBoundingClientRect().width > 40) && /2795/.test(d.querySelector('ol').innerHTML + d.textContent); }), 'a click opens the calculation of §4 and its equations are drawn');
    await page.click('#q-n4b .opt[data-k="c"]'); ok(await page.evaluate(() => document.getElementById('q-n4b').getAttribute('data-done') === 'ok' && !document.querySelector('#q-n4b .fb').hidden), 'a new quick check marks the right answer and shows its explanation');
    // language
    await page.click('#btn-lang'); await page.waitForTimeout(200);
    ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n4').textContent) && /Kedalaman beam/.test(document.getElementById('mini-n4').textContent) && !/Try it here/.test(document.getElementById('mini-n4').textContent)), 'the BM button turns the figures to Malay');
    ok((await outs(page, 'mini-n6'))[3] === 'Non-slender', 'the state survives the change of language');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    for (const prefs of [{ lang: 'en', theme: 'light' }, { lang: 'ms', theme: 'dark' }]) {
      group(`phone 390 px, ${prefs.lang}, ${prefs.theme}`);
      const P = await open(browser, { vp: { width: 390, height: 844 }, prefs }), pg = P.page;
      await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => { if (window.RZSubtabs) RZSubtabs.show('notes', 'all'); }); await pg.waitForTimeout(500);
      ok(await pg.evaluate(() => document.documentElement.classList.contains('subfold')), 'the page description starts folded on a phone');
      ok(await pg.evaluate(() => { const r = document.getElementById('snbtn').getBoundingClientRect(), n = document.querySelector('nav.tabs').getBoundingClientRect(); return r.right <= innerWidth + 1 && n.width > 210; }), 'tab bar: Short notes in view and at least 210 px of tabs');
      await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(300);
      ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
      const small = await pg.evaluate(() => [...document.querySelectorAll('.mini input[type=range], .mini .mseg button, .mini .mreset')].filter(e => e.getBoundingClientRect().height < 31.5 || (e.tagName !== 'BUTTON' || !e.classList.contains('mreset')) && e.getBoundingClientRect().height < 35.5).length);
      ok(small === 0, 'every control of a figure is at least 36 px high (Reset 32 px): ' + small + ' too small');
      await pg.evaluate(() => { document.getElementById('calc-n4').open = true; document.getElementById('calc-n6').open = true; }); await pg.waitForTimeout(300);
      ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1 && [...document.querySelectorAll('details.calc .eqwrap')].every(w => w.scrollWidth <= w.clientWidth + 2)), 'the open calculations fit the phone: no equation needs to scroll sideways');
      for (const id of ['mini-n3', 'mini-n4', 'mini-n5', 'mini-n6']) {
        const r = await pg.evaluate(id => { const m = document.getElementById(id), rs = m.querySelectorAll('input[type=range]'), last = rs[rs.length - 1];
          scrollTo(0, last.getBoundingClientRect().top + scrollY - innerHeight + 90); const f = m.querySelector('.mfig').getBoundingClientRect(), o = m.querySelector('.mout').getBoundingClientRect(), l = last.getBoundingClientRect(), nav = document.querySelector('.navwrap').getBoundingClientRect();
          return { fig: f.top >= nav.bottom - 1 && f.bottom < l.top, out: o.bottom <= l.top + 1, last: l.bottom <= innerHeight, texts: [...m.querySelectorAll('svg text')].filter(t => { const b = t.getBoundingClientRect(), s = m.querySelector('svg').getBoundingClientRect(); return b.left < s.left - 1 || b.right > s.right + 1 || b.top < s.top - 1 || b.bottom > s.bottom + 1; }).map(t => t.textContent) }; }, id);
        ok(r.fig && r.out && r.last, `${id}: the drawing and the numbers are in view above the last slider`);
        ok(!r.texts.length, `${id}: no label leaves the drawing: ${r.texts.join(' / ')}`);
        if (SHOTS) await pg.screenshot({ path: `${SHOTS}/${id}-390-${prefs.lang}.png` });
      }
      // the Explorer, full screen
      ok(await pg.evaluate(() => !document.querySelector('#try-n4 details').open && document.querySelector('#try-n3 details').open), 'a "Try it yourself" box with several tasks starts folded, one with a single task open');
      await pg.click('#try-n4 summary'); const btn = pg.locator('#try-n4 button[data-try="kcount"]'); await btn.scrollIntoViewIfNeeded(); await btn.click();
      await pg.waitForFunction(() => { try { return document.getElementById('labframe').contentWindow.location.hash === '#kl'; } catch (e) { return false; } }, null, { timeout: 15000 });
      let s = await pg.evaluate(() => { const f = document.getElementById('labframe').getBoundingClientRect(), b = document.querySelector('.labbar').getBoundingClientRect(); return { full: document.documentElement.classList.contains('labfull'), w: f.width, h: f.height, top: f.top, bar: b.top >= f.bottom - 1 && b.bottom <= innerHeight + 1 }; });
      ok(s.full && s.w === 390 && s.top === 0 && s.h > 700 && s.bar, 'a "Try it yourself" button opens the Explorer over the whole screen, on tab 8, with the bar below it');
      await pg.frameLocator('#labframe').locator('#kzn button[data-v="1"]').click(); await pg.waitForTimeout(300);
      await pg.click('.labbar button'); await pg.waitForTimeout(1800);
      s = await pg.evaluate(() => ({ full: document.documentElement.classList.contains('labfull'), view: RZ.current(), hash: location.hash, box: (() => { const r = document.getElementById('try-n4').getBoundingClientRect(); return r.top > 0 && r.top < innerHeight; })(), done: document.querySelector('#try-n4 li[data-ms=kcount]').classList.contains('done') }));
      ok(!s.full && s.view === 'notes' && s.hash === '#notes-try-n4' && s.box && s.done, 'the bar leads back to the box in Notes §4, and the task is ticked: ' + JSON.stringify(s));
      await pg.evaluate(() => RZ.show('lab')); await pg.waitForTimeout(200); await pg.click('.labopen'); await pg.waitForTimeout(500);
      await pg.goBack(); await pg.waitForTimeout(500);
      s = await pg.evaluate(() => ({ full: document.documentElement.classList.contains('labfull'), view: RZ.current(), url: location.pathname.slice(-25) }));
      ok(!s.full && s.view === 'lab' && /07-columns-1\/index\.html$/.test(s.url), 'the phone\'s Back closes the full-screen Explorer and stays on the page: ' + JSON.stringify(s));
      ok(!P.errs.length, 'no errors: ' + P.errs.join(' | ')); await P.ctx.close();
    }
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
