#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the Calculator view of the Unit 7 page (shared/calc.js, shared/calc_column.js, shared/calc.css).

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_calc.cjs http://localhost:8765 [folder for screenshots] [Unit folder]
   The Calculator tab is the same in every Unit that has it (shared/calc_tab.py), so the same test runs on each:
   give the Unit folder as the third argument (07-columns-1 by default, 08-columns-2, 09-columns-3). On Unit 7 it
   also checks that a value typed there is in the calculator of Units 8 and 9.
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks:
   - the numbers of calculator 1 (Slenderness), three ways, none of which uses the calculator's own code:
       1. the two starting cases against the calc sheets of Examples 1 and 2 on the same page (worked out at
          build time by shared/calcsheet.py): every row of the closing table;
       2. the two starting cases and 600 random ones against the Column Lab's own function (axisCalc, read
          from labs/column.html): l, K_c, k_1, k_2, l_0, i, λ, n, r_m, C, λ_lim and the verdict, about both
          axes, at full precision;
       3. every number the sheet prints for a result against the value it carries, in its printed rounding;
   - the numbers of calculators 2 to 5, none of them with the calculator's own code:
       2 Load on column: the three floors of the lecturer's Example 2 against the values of the lecture slides,
         and 200 random floors against the formulas written out again here;
       3 Short column design: Worked Example 8.1 and Faded Example 8.2 against the values printed in Unit 8, and
         they and 300 random columns against the Column Lab's designCalc, asReq8 and mrd8;
       4 Slender column design: Worked Example 9.1 (A) against the values printed in Unit 9, and the starting
         cases and 300 random columns against the Column Lab's sixCalc (with its K_r iteration) and phiAnnexB9;
       5 Biaxial design: Worked Example 9.1 (B) and Faded Example 9.2 against the values printed in Unit 9, and
         they, the Lab's own four cases and 300 random columns against the Column Lab's colRun;
   - the page: the tab, the row of five buttons without All, five calculators at work, the routes;
   - the working: eight parts, every equation typeset by KaTeX from the course's own folder, which is not
     fetched before the tab is opened; with KaTeX out of reach the working still shows, as its source;
   - the boxes: a typed value changes the result; a value out of range is marked and the working withdrawn;
     the buttons; a mechanism stops the sheet with its reason; the values survive a reload;
   - Bahasa Melayu, dark theme, phone width at 100% and 130% text size without sideways scroll; no page errors. */
const { chromium } = require('playwright');
const path = require('path');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '', UNIT = process.argv[4] || '07-columns-1';
const PAGE = BASE + '/SEAA4333-RCD2/' + UNIT + '/index.html';
/* the calculator a reader of each Unit meets first (shared/calc_tab.py, start=) */
const START = { '07-columns-1': ['cal1', '1 Slenderness'], '08-columns-2': ['cal3', '3 Short column design'], '09-columns-3': ['cal4', '4 Slender column design'] }[UNIT];
if (!START) { console.error('no Calculator tab is expected in ' + UNIT); process.exit(2); }
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const group = name => console.log('· ' + name);

async function open(browser, hash, opt = {}){
  const phone = (opt.vp || {}).width < 700;
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, isMobile: phone, hasTouch: phone });
  await ctx.addInitScript(p => { try { if (!localStorage.getItem('seaa4333-prefs')) localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs || { lang: 'en', theme: 'light', font: 1 });
  const page = await ctx.newPage(), errs = [], reqs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  page.on('request', r => reqs.push(r.url()));
  if (opt.block) await page.route(opt.block, r => r.abort());
  await page.goto(PAGE + (hash ? '#' + hash : '')); await page.waitForFunction(() => window.RZCalc && window.RZSubtabs && window.RZ); await page.waitForTimeout(opt.wait || 900);
  return { ctx, page, errs, reqs };
}
const shot = (page, name) => SHOTS ? page.screenshot({ path: path.join(SHOTS, name + '.png') }) : null;
/* what the sheet of calculator 1 shows */
const sheet = page => page.evaluate(() => {
  const sec = document.getElementById('cal1'), S = window.RZCalc.sheet('cal1');
  const tbl = t => t ? [...t.querySelectorAll('tr')].map(r => { const lang = c => { const e = c.cloneNode(true); e.querySelectorAll('.ms').forEach(x => x.remove()); return e.textContent.replace(/\s+/g, ' ').trim(); };
    return [lang(r.querySelector('.s')), lang(r.querySelector('.v'))]; }) : null;
  return { parts: [...sec.querySelectorAll('.cs-sec > h4')].map(h => h.innerText.replace(/\s+/g, ' ').trim()), rows: sec.querySelectorAll('.cs-row').length,
    eq: sec.querySelectorAll('.cs-kx').length, typeset: sec.querySelectorAll('.cs-kx .katex').length, raw: sec.querySelectorAll('.cs-kx.raw').length, kerr: sec.querySelectorAll('.katex-error').length,
    result: tbl(sec.querySelector('.calc-res table')), summary: tbl(sec.querySelector('.cs-sec .cs-sum')), stop: (sec.querySelector('.calc-msg.stop') || {}).innerText || null,
    bad: [...sec.querySelectorAll('.calc-g.bad')].map(r => r.getAttribute('data-k')), badMsg: !sec.querySelector('.calc-msg.bad').hidden, x: S ? JSON.parse(JSON.stringify(S.x, (k, v) => v === Infinity ? 'INF' : v)) : null,
    flags: S ? S.flags : null, halt: S ? S.halt : null };
});

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });

  // ------------------------------------------------------------------ the page
  let { ctx, page, errs, reqs } = await open(browser, 'start');
  group('the tab, and what is fetched when');
  ok(!reqs.some(u => /katex/i.test(u)), 'KaTeX is not fetched while the Calculator tab is closed');
  ok(await page.evaluate(() => [...document.querySelectorAll('.tabs .tab')].map(t => t.getAttribute('data-view')).join()) === 'start,notes,slides,examples,exercises,lab,calc,glossary', 'eight tabs, Calculator between Explorer and Glossary');
  const before = await page.evaluate(() => document.querySelector('[role="progressbar"]').getAttribute('aria-valuenow') + '|' + document.querySelectorAll('[data-bd]').length);
  await page.click('#t-calc'); await page.waitForTimeout(1200);
  let s = await sheet(page);
  const k = reqs.filter(u => /katex/i.test(u));
  ok(k.length >= 3 && k.every(u => u.startsWith(BASE + '/SEAA4333-RCD2/shared/vendor/katex-0.19.1/')), 'KaTeX comes from the course folder when the tab opens (' + k.length + ' files), from nowhere else');
  ok(!reqs.some(u => /cdn|unpkg|jsdelivr|cloudflare/i.test(u)), 'no library is fetched from a CDN');
  ok(await page.evaluate(() => location.hash) === '#calc' && await page.evaluate(() => window.RZ.current()) === 'calc', 'the tab opens the view #calc');
  const row = await page.evaluate(() => { const bar = document.querySelector('#v-calc > .subnav'); return { chips: [...bar.querySelectorAll('.sc')].map(c => c.getAttribute('data-id')).join(), cur: bar.querySelector('.sc[aria-current="true"]').innerText.replace(/\s+/g, ' ').trim(),
    shown: [...document.querySelectorAll('#v-calc section.csec')].filter(e => e.offsetHeight > 0).map(e => e.id).join() }; });
  ok(row.chips === 'cal1,cal2,cal3,cal4,cal5' && row.cur === START[1] && row.shown === START[0], 'a row of five buttons, no All, the calculator of this Unit on screen (' + row.chips + ' · ' + row.cur + ')');
  ok(s.parts.length === 8 && s.rows >= 35 && s.eq > 60 && s.typeset === s.eq && s.raw === 0 && s.kerr === 0, 'eight parts, ' + s.rows + ' steps, ' + s.eq + ' equations, all typeset by KaTeX without an error');
  ok(before === await page.evaluate(() => document.querySelector('[role="progressbar"]').getAttribute('aria-valuenow') + '|' + document.querySelectorAll('[data-bd]').length), 'the calculators are not counted toward progress');
  for (const id of ['cal2', 'cal3', 'cal4', 'cal5']){
    await page.click('#v-calc > .subnav .sc[data-id="' + id + '"]'); await page.waitForTimeout(500);
    const c = await page.evaluate(i => { const sec = document.getElementById(i); return { shown: [...document.querySelectorAll('#v-calc section.csec')].filter(e => e.offsetHeight > 0).map(e => e.id).join(), hash: location.hash,
      eq: sec.querySelectorAll('.cs-kx').length, typeset: sec.querySelectorAll('.cs-kx .katex').length, kerr: sec.querySelectorAll('.katex-error').length, rows: sec.querySelectorAll('.cs-row').length, res: sec.querySelectorAll('.calc-res tr').length,
      stop: !!sec.querySelector('.calc-msg.stop'), plan: document.querySelectorAll('.calc-plan').length, wide: [...sec.querySelectorAll('.cs-row')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).length }; }, id);
    ok(c.shown === id && c.hash === '#calc-' + id && c.rows >= 25 && c.eq >= 25 && c.typeset === c.eq && c.kerr === 0 && c.res >= 3 && !c.stop && c.plan === 0 && c.wide === 0,
      id + ' is at work: ' + c.rows + ' steps, ' + c.eq + ' equations all typeset, a result table of ' + c.res + ' rows; the address follows');
  }
  await page.click('#v-calc .subpn button:first-child'); await page.waitForTimeout(350);
  ok(await page.evaluate(() => location.hash) === '#calc-cal4' && /PREVIOUS CALCULATOR/i.test(await page.evaluate(() => document.querySelector('#v-calc .subpn').innerText)), 'Previous goes to calculator 4, and the two buttons say calculator');
  await shot(page, 'calc-desktop-plan');
  await ctx.close();
  ({ ctx, page, errs } = await open(browser, 'calc-cal1'));
  ok((await sheet(page)).typeset > 60, 'a deep link #calc-cal1 on a fresh load opens the calculator, typeset');

  // ------------------------------------------------------------------ the numbers
  if (UNIT === '07-columns-1'){
  group('numbers: the two starting cases against the calc sheets of Examples 1 and 2');
  const exTable = id => page.evaluate(i => [...document.querySelectorAll('#' + i + ' .cs-sum tr')].map(r => { const lang = c => { const e = c.cloneNode(true); e.querySelectorAll('.ms').forEach(x => x.remove()); return e.textContent.replace(/\s+/g, ' ').trim(); };
    return [lang(r.querySelector('.s')), lang(r.querySelector('.v'))]; }), id);
  for (const [n, id] of [[0, 'x1'], [1, 'x2']]){
    await page.click('#cal1 [data-preset="' + n + '"]'); await page.waitForTimeout(200);
    s = await sheet(page); const ex = await exTable(id);
    ok(ex.length >= 7 && JSON.stringify(s.summary) === JSON.stringify(ex), 'starting case ' + (n + 1) + ': the closing table equals that of ' + id + ' (' + ex.map(r => r[1]).join(' · ') + ')' + (JSON.stringify(s.summary) === JSON.stringify(ex) ? '' : ' ≠ ' + JSON.stringify(s.summary)));
    ok(JSON.stringify(s.result) === JSON.stringify(s.summary), 'the result above the working is the same table');
  }
  }

  group('numbers: against the Column Lab function axisCalc, at full precision');
  const cmp = await page.evaluate(async () => {
    const src = await (await fetch('../labs/column.html')).text(), a = src.indexOf('// ==MATH-BEGIN=='), b = src.indexOf('// ==MATH-END==');
    if (a < 0 || b < a) return { err: 'the MATH block of labs/column.html was not found' };
    const axisCalc = new Function(src.slice(a, b) + '\nreturn axisCalc;')();
    let seed = 20261214; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296, pick = a => a[Math.floor(rnd() * a.length)], step = (lo, hi, st) => lo + st * Math.floor(rnd() * ((hi - lo) / st + 1));
    const presets = [{ brace: 'braced', b: 250, h: 300, H: 6000, fck: 30, bbz: 250, hbz: 600, L1z: 6000, L2z: 0, bby: 250, hby: 600, L1y: 4500, L2y: 4500, base: 'same', NEd: 1200, Mzt: 60, Mzb: 35, cz: 'double', Myt: 1, Myb: 0, cy: 'single' },
      { brace: 'unbraced', b: 300, h: 400, H: 3500, fck: 30, bbz: 250, hbz: 500, L1z: 6000, L2z: 6000, bby: 250, hby: 450, L1y: 5000, L2y: 5000, base: 'fixed', NEd: 1600, Mzt: 85, Mzb: 70, cz: 'double', Myt: 30, Myb: 25, cy: 'double' }];
    const cases = presets.slice();
    for (let i = 0; i < 600; i++){ const span = () => rnd() < 0.25 ? 0 : step(3000, 9000, 250), mom = () => rnd() < 0.2 ? 0 : Math.round(rnd() * 3000) / 10;
      cases.push({ brace: pick(['braced', 'unbraced']), b: step(200, 800, 25), h: step(200, 800, 25), H: step(2500, 8000, 100), fck: pick([20, 25, 30, 35, 40, 45, 50]),
        bbz: step(200, 400, 25), hbz: step(300, 900, 50), L1z: span(), L2z: span(), bby: step(200, 400, 25), hby: step(300, 900, 50), L1y: span(), L2y: span(), base: pick(['same', 'fixed', 'pinned']),
        NEd: step(100, 6000, 50), Mzt: mom(), Mzb: mom(), cz: pick(['single', 'double']), Myt: mom(), Myb: mom(), cy: pick(['single', 'double']) }); }
    const bad = [], seen = { braced: 0, unbraced: 0, mech: 0, slender: 0, short: 0, floor: 0, pinTop: 0, rmGov: 0, rmImp: 0, fixed: 0, pinned: 0, same: 0 }, close = (p, q) => p === q || (isFinite(p) && isFinite(q) && Math.abs(p - q) <= 1e-12 * Math.max(1, Math.abs(p), Math.abs(q)));
    let compared = 0;
    cases.forEach((v, n) => {
      window.RZCalc.set('cal1', v); const S = window.RZCalc.sheet('cal1');
      const inp = { b: v.b, h: v.h, H: v.H, fck: v.fck, N: v.NEd, base: v.base, brace: v.brace, zb: v.bbz, zh: v.hbz, zL1: v.L1z / 1000, zL2: v.L2z / 1000, yb: v.bby, yh: v.hby, yL1: v.L1y / 1000, yL2: v.L2y / 1000,
        Mzt: v.Mzt, Mzb: v.Mzb, cz: v.cz, Myt: v.Myt, Myb: v.Myb, cy: v.cy };
      const L = { z: axisCalc(inp, 'z'), y: axisCalc(inp, 'y') }, mech = !isFinite(L.z.l0) || !isFinite(L.y.l0);
      seen[v.brace]++; seen[v.base]++;
      if (mech){ seen.mech++; if (!S || !S.halt) bad.push(n + ': the Lab finds a mechanism, the calculator did not stop'); return; }
      if (!S || S.halt){ bad.push(n + ': the calculator stopped: ' + (S && S.halt)); return; }
      ['z', 'y'].forEach(a => { const r = L[a], x = S.x;
        [['l', x['l' + a], r.l], ['Kc', x['Kc' + a], r.Kc], ['k1', x['k1' + a], r.k1], ['k2', x['k2' + a], r.k2], ['l0', x['l0' + a], r.l0], ['i', x['i' + a], r.i], ['lam', x['lam' + a], r.lam], ['n', x.n, r.n],
          ['rm', x['rm' + a], r.rm], ['C', x['C' + a], r.C], ['lim', x['lim' + a], r.lim]].forEach(t => { compared++; if (!close(t[1], t[2])) bad.push(n + ' ' + t[0] + a + ': ' + t[1] + ' ≠ Lab ' + t[2]); });
        compared++; if (!!S.flags['slender' + a] !== !!r.slender) bad.push(n + ' verdict ' + a);
        seen[r.slender ? 'slender' : 'short']++; if (r.k2 === 0.1) seen.floor++; if (r.k2 === Infinity) seen.pinTop++; if (r.braced) seen[r.why === 'single' || r.why === 'double' ? 'rmGov' : 'rmImp']++; });
    });
    return { n: cases.length, compared, bad: bad.slice(0, 8), nbad: bad.length, seen };
  });
  ok(!cmp.err, cmp.err || 'the Lab function was read from labs/column.html');
  ok(cmp.nbad === 0, cmp.n + ' cases, ' + cmp.compared + ' values compared with the Lab: ' + (cmp.nbad ? cmp.nbad + ' differ, e.g. ' + cmp.bad.join(' | ') : 'none differs'));
  const sn = cmp.seen || {};
  ok(sn.braced > 100 && sn.unbraced > 100 && sn.mech > 5 && sn.slender > 100 && sn.short > 100 && sn.floor > 50 && sn.pinTop > 20 && sn.rmGov > 50 && sn.rmImp > 50 && sn.fixed > 100 && sn.pinned > 100 && sn.same > 100,
    'the random cases cover every branch: ' + JSON.stringify(sn));
  console.log('   (' + cmp.n + ' cases, ' + cmp.compared + ' values; branches met: ' + Object.keys(sn).map(k => k + ' ' + sn[k]).join(', ') + ')');

  group('numbers: what the sheet prints against what it carries');
  for (const [id, n] of [['cal1', 0], ['cal1', 1], ['cal2', 1], ['cal3', 0], ['cal3', 1], ['cal4', 0], ['cal4', 2], ['cal5', 0], ['cal5', 1], ['cal5', 2]]){
    const pr = await page.evaluate(([i, k]) => { document.querySelector('#' + i + ' [data-preset="' + k + '"]').click(); const S = window.RZCalc.sheet(i), out = [], num = t => { const e = /^(-?[\d.\\, ]+?)(?: \\times 10\^\{(-?\d+)\})?$/.exec(t.trim()); return e ? [e[1].replace(/\\,| /g, ''), e[2] ? +e[2] : 0] : null; };
      Object.keys(S.v).forEach(key => { const a = S.v[key]; if (a.src[0] !== 'step' || !isFinite(a.val)) return; const p = num(a.f.tex(a.val)); if (!p) { out.push(key + ': not a number: ' + a.f.tex(a.val)); return; }
        const dec = (p[0].split('.')[1] || '').length, shown = +p[0] * Math.pow(10, p[1]), tol = 0.5000001 * Math.pow(10, p[1] - dec); if (Math.abs(shown - a.val) > tol) out.push(key + ': prints ' + shown + ', carries ' + a.val); });
      return { n: Object.keys(S.v).filter(key => S.v[key].src[0] === 'step').length, out, halt: S.halt }; }, [id, n]);
    ok(!pr.halt && pr.out.length === 0 && pr.n > 15, id + ', starting case ' + (n + 1) + ': ' + pr.n + ' results, each printed within half a unit of its last figure' + (pr.out.length ? ': ' + pr.out.join(' | ') : ''));
  }

  // ------------------------------------------------------------------ calculators 2 to 5: the numbers
  await ctx.close();
  ({ ctx, page, errs } = await open(browser, 'start'));   // the Calculator tab stays closed: nothing is typeset, so a thousand cases run fast
  const LABSRC = `async function labFns(){
    const src = await (await fetch('../labs/column.html')).text();
    const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if (i < 0 || j < 0) throw new Error('not found in the Lab: ' + a); return src.slice(i, j + b.length); };
    const fn = name => { const i = src.indexOf('function ' + name + '('); if (i < 0) throw new Error('no function ' + name + ' in the Lab'); let k = src.indexOf('{', src.indexOf(')', i)), d = 0; for (let p = k; p < src.length; p++){ if (src[p] === '{') d++; else if (src[p] === '}'){ d--; if (!d) return src.slice(i, p + 1); } } };
    const code = cut('// ==MATH-BEGIN==', '// ==MATH-END==') + '\\n' + cut('const ES8 = ', 'const barA8 = d => Math.PI * d * d / 4;') + '\\nlet din = {};\\n' + fn('designCalc') + '\\nconst FCD9 = fck => 0.85 * fck / 1.5;\\n' + fn('phiAnnexB9') + '\\n' + fn('aExp9') + '\\n' + fn('sixCalc') + '\\n' + fn('colRun') +
      '\\nreturn {asReq8, mrd8, phiAnnexB9, sixCalc, colRun, designCalc: v => { din = v; return designCalc(); }};';
    const L = new Function(code)(), m = /const BXCASES = (\\{[\\s\\S]*?\\n\\});/.exec(src); L.BX = m ? new Function('return ' + m[1])() : {};
    return L;
  }
  function rnd0(seed){ let s = seed; const r = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296; r.pick = a => a[Math.floor(r() * a.length)]; r.step = (lo, hi, st) => lo + st * Math.floor(r() * ((hi - lo) / st + 1)); r.mom = (hi, z) => r() < z ? 0 : Math.round(r() * hi * 10) / 10; return r; }
  function tally(){ const bad = [], T = { n: 0, compared: 0, bad, eq(what, mine, lab, tol){ T.compared++; const t = tol || 1e-5; if (!(mine === lab || (typeof mine === 'number' && typeof lab === 'number' && isFinite(mine) && isFinite(lab) && Math.abs(mine - lab) <= t * Math.max(1, Math.abs(mine), Math.abs(lab))))) bad.push(what + ': ' + mine + ' ≠ ' + lab); },
    is(what, cond){ T.compared++; if (!cond) bad.push(what); } }; return T; }`;
  const report = (name, r, min) => { ok(!r.err, r.err || name + ': the reference was read'); if (r.err) return; ok(r.nbad === 0, name + ': ' + r.n + ' cases, ' + r.compared + ' values: ' + (r.nbad ? r.nbad + ' differ, e.g. ' + r.bad.join(' | ') : 'none differs'));
    ok(Object.keys(min).every(k => (r.seen[k] || 0) >= min[k]), name + ': every branch is met (' + Object.keys(r.seen).map(k => k + ' ' + r.seen[k]).join(', ') + ')'); console.log('   (' + r.n + ' cases, ' + r.compared + ' values; ' + Object.keys(r.seen).map(k => k + ' ' + r.seen[k]).join(', ') + ')'); };
  const printed = async (id, n, want, what) => { const r = await page.evaluate(([i, k, w]) => { document.querySelector('#' + i + ' [data-preset="' + k + '"]').click(); const S = window.RZCalc.sheet(i), out = [];
      Object.keys(w).forEach(key => { if (typeof w[key] === 'string'){ if (!document.querySelector('#' + i + ' .calc-res').textContent.includes(w[key])) out.push(key + ': no "' + w[key] + '" in the result'); return; }
        const dec = (String(w[key]).split('.')[1] || '').length, v = S.x[key]; if (!(typeof v === 'number' && Math.abs(v - w[key]) <= 0.5000001 * Math.pow(10, -dec))) out.push(key + ': ' + v + ', printed ' + w[key]); });
      return { out, halt: S.halt }; }, [id, n, want]);
    ok(!r.halt && r.out.length === 0, what + ': ' + Object.keys(want).length + ' printed values agree' + (r.out.length ? ', but ' + r.out.join(' | ') : '')); };

  group('numbers, calculator 2 (Load on column)');
  await printed('cal2', 0, { NEd: 326.2, dMz: 111, dMy: 6.0, Mlz: 43.6, Mly: 1.9 }, 'Example 2, roof, against the lecture slides');
  await printed('cal2', 1, { NEd: 846.6, dMz: 181, dMy: 14, Muz: 54.1, Mlz: 43.3, Muy: 3.5, Mly: 2.8 }, 'Example 2, 1st level, against the lecture slides');
  await printed('cal2', 2, { NEd: 967.3, dMz: 24.6, dMy: 0, Muz: 3.9, Mlz: 13.1, Muy: 0, Mly: 0 }, 'Example 2, ground, against the lecture slides');
  report('200 random floors against the formulas written again', await page.evaluate(LAB => { const { rnd0, tally } = new Function(LAB + '; return {rnd0, tally};')(), r = rnd0(20261402), T = tally(), seen = { roof: 0, upper: 0, edge: 0, noBeam: 0, equalSpans: 0 };
    for (let i = 0; i < 200; i++){ const span = () => r() < 0.2 ? 0 : r.step(3000, 9000, 500);
      const v = { b: r.step(250, 600, 25), h: r.step(250, 700, 25), Hu: r() < 0.25 ? 0 : r.step(2500, 6000, 250), Hl: r.step(1500, 6000, 250), Nab: r.step(0, 3000, 50), bbz: r.step(200, 400, 50), hbz: r.step(300, 800, 50), L1z: span(), L2z: span(), gkz: r.step(5, 40, 0.5), qkz: r.step(0, 20, 0.5),
        bby: r.step(200, 400, 50), hby: r.step(300, 800, 50), L1y: span(), L2y: r() < 0.3 ? null : span(), gky: r.step(5, 40, 0.5), qky: r.step(0, 20, 0.5) }; if (v.L2y === null) v.L2y = v.L1y;
      window.RZCalc.set('cal2', v); const S = window.RZCalc.sheet('cal2'), x = S.x; T.n++; if (S.halt){ T.bad.push(i + ': stopped: ' + S.halt[0]); continue; }
      let N = v.Nab + 1.35 * 25 * v.b * v.h * v.Hl / 1e9; seen[v.Hu > 0 ? 'upper' : 'roof']++;
      ['z', 'y'].forEach(a => { const sp = [v['L1' + a], v['L2' + a]].filter(L => L > 0), wmax = 1.35 * v['gk' + a] + 1.5 * v['qk' + a], wmin = 1.35 * v['gk' + a];
        if (!sp.length){ seen.noBeam++; T.eq(i + ' Ml' + a, x['Ml' + a], 0); return; } if (sp.length === 1) seen.edge++; else if (sp[0] === sp[1]) seen.equalSpans++;
        N += wmax * sp.reduce((p, q) => p + q, 0) / 2000;
        const Ic = a === 'z' ? v.b * Math.pow(v.h, 3) / 12 : v.h * Math.pow(v.b, 3) / 12, Kcu = v.Hu > 0 ? Ic / v.Hu : 0, Kcl = Ic / v.Hl, Ib = v['bb' + a] * Math.pow(v['hb' + a], 3) / 12, SK = Kcu + Kcl + sp.reduce((p, L) => p + 0.5 * Ib / L, 0);
        const dM = sp.length === 2 ? (wmax * Math.pow(Math.max(...sp), 2) - wmin * Math.pow(Math.min(...sp), 2)) / 12e6 : wmax * sp[0] * sp[0] / 12e6;
        T.eq(i + ' dM' + a, x['dM' + a], dM, 1e-9); T.eq(i + ' SK' + a, x['SK' + a], SK, 1e-9); T.eq(i + ' Ml' + a, x['Ml' + a], dM * Kcl / SK, 1e-9); if (v.Hu > 0) T.eq(i + ' Mu' + a, x['Mu' + a], dM * Kcu / SK, 1e-9); else T.is(i + ' no Mu' + a, x['Mu' + a] === undefined); });
      T.eq(i + ' NEd', x.NEd, N, 1e-9); }
    return { n: T.n, compared: T.compared, nbad: T.bad.length, bad: T.bad.slice(0, 6), seen }; }, LABSRC), { roof: 20, upper: 100, edge: 30, noBeam: 5, equalSpans: 20 });

  group('numbers, calculator 3 (Short column design)');
  await printed('cal3', 0, { lam: 15.6, lim: 38.8, MEd: 100.8, d2: 44, nu: 0.50, mu: 0.0525, Asx: 694, Asmin: 552, Asmax: 6400, Asp: 804, xna: 402.8, MRd: 107.5, scl: 320, links: 'H6-300; H6-175' }, 'Worked Example 8.1 against Unit 8');
  await printed('cal3', 1, { lam: 30.0, lim: 70.8, MEd: 92.3, d2: 46, nu: 0.130, mu: 0.114, Asmin: 180, Asmax: 3600, Asp: 1257, xna: 96.4, MRd: 96.2, scl: 300, links: 'H6-300; H6-175' }, 'Faded Example 8.2 against Unit 8');
  report('the two examples and 300 random columns against the Lab', await page.evaluate(async LAB => { const { labFns, rnd0, tally } = new Function(LAB + '; return {labFns, rnd0, tally};')(); let L; try { L = await labFns(); } catch (e) { return { err: String(e) }; }
    const r = rnd0(20261403), T = tally(), seen = { short: 0, slenderSentOn: 0, xOverH: 0, xInside: 0, chart10: 0, chart15: 0, chart20: 0, noChart: 0, passes: 0, fails: 0, stopped: 0, minGoverns: 0 };
    const cases = [{ b: 400, h: 400, fck: 30, brace: 'braced', l0: 1806, NEd: 2400, Mt: 90, Mb: 60, c: 'double', cnom: 30, plink: 6, nb: 4, phi: 16 }, { b: 300, h: 300, fck: 30, brace: 'braced', l0: 2600, NEd: 350, Mt: 90, Mb: 45, c: 'double', cnom: 30, plink: 6, nb: 4, phi: 20 }];
    for (let i = 0; i < 300; i++) cases.push({ b: r.step(250, 600, 50), h: r.step(250, 700, 50), fck: r.pick([25, 30, 35, 40, 50]), brace: r.pick(['braced', 'braced', 'unbraced']), l0: r.step(1200, 3600, 100), NEd: r.step(100, 5000, 50), Mt: r.mom(300, 0.1), Mb: r.mom(300, 0.2), c: r.pick(['single', 'double']),
      cnom: r.pick([25, 30, 35, 40, 50]), plink: r.pick([6, 8, 10]), nb: r.pick([4, 4, 6, 8]), phi: r.pick([12, 16, 20, 25, 32, 40]) });
    cases.forEach((v, i) => { window.RZCalc.set('cal3', v); const S = window.RZCalc.sheet('cal3'), x = S.x, d2 = v.cnom + v.plink + v.phi / 2; T.n++;
      const six = L.sixCalc({ b: v.b, h: v.h, d: v.h - d2, fck: v.fck, l0: v.l0, N: v.NEd, Mt: v.Mt, Mb: v.Mb, dbl: v.c === 'double', brc: v.brace !== 'unbraced', phief: 0, Kr: 1, iter: false });
      T.eq(i + ' lam', x.lam, six.lam); T.eq(i + ' lim', x.lim, six.laml); T.eq(i + ' rm', x.rm, six.rm); T.is(i + ' slender', !!S.flags.slender === six.slender);
      if (six.slender){ seen.slenderSentOn++; T.is(i + ' a slender column is sent to calculator 4', S.halt && /calculator 4/.test(S.halt[0])); return; }
      const D = L.designCalc({ b: v.b, h: v.h, fck: v.fck, l0: v.l0, N: v.NEd, Mt: v.Mt, Mb: v.Mb, cn: v.cnom, lk: v.plink, nb: v.nb, phi: v.phi });
      if (!isFinite(D.AsX) || !D.R){ seen.stopped++; T.is(i + ' stops where the Lab has no answer', !!S.halt); return; } if (S.halt){ T.bad.push(i + ': stopped: ' + S.halt[0]); return; } seen.short++;
      [['ei', D.ei], ['M02', D.M02], ['e0', D.e0], ['Mmin', D.Me0], ['MEd', D.MEd], ['d2', D.d2], ['nu', D.nu], ['mu', D.mu], ['Asx', D.AsX], ['Asmin', D.mn], ['Asmax', D.mx], ['Asp', D.Ap], ['xna', D.R.x], ['MRd', D.MRd]].forEach(t => T.eq(i + ' ' + t[0], x[t[0]], t[1]));
      if (D.chart && isFinite(D.AsC)){ T.eq(i + ' omega', x.omc, D.om); T.eq(i + ' As chart', x.Asxc, D.AsC); seen['chart' + Math.round(D.chart * 100)]++; } else if (!D.chart){ seen.noChart++; T.is(i + ' no chart value', x.omc === undefined); }
      seen[D.R.x > v.h ? 'xOverH' : 'xInside']++; if (D.AsX < D.mn) seen.minGoverns++;
      const pass = !!D.pass && v.plink >= Math.max(6, v.phi / 4); seen[pass ? 'passes' : 'fails']++; T.is(i + ' verdict ' + S.flags.ok + ' against ' + pass, S.flags.ok === pass); });
    return { n: T.n, compared: T.compared, nbad: T.bad.length, bad: T.bad.slice(0, 6), seen }; }, LABSRC), { short: 120, slenderSentOn: 20, xOverH: 5, xInside: 80, chart10: 10, chart15: 40, chart20: 10, passes: 40, fails: 30, minGoverns: 10 });

  group('numbers, calculator 4 (Slender column design)');
  await printed('cal4', 0, { lam: 57.7, lim: 13.3, M02: 52.5, M0e: 52.5, Mmin: 20.0, h0: 150, phi0: 1.71, phief: 1.143, beta: 0.115, Kphi: 1.132, m2: 53.8, Kr: 0.724, M2: 39.0, MEd: 91.5, nu: 0.370, mu: 0.113, Asx: 1123, Asp: 1257, omp: 0.357, Krp: 0.735, MEdp: 92.1, MRd: 96.5 }, 'Worked Example 9.1 (A) against Unit 9');
  report('the starting cases and 300 random columns against the Lab', await page.evaluate(async LAB => { const { labFns, rnd0, tally } = new Function(LAB + '; return {labFns, rnd0, tally};')(); let L; try { L = await labFns(); } catch (e) { return { err: String(e) }; }
    const r = rnd0(20261404), T = tally(), seen = { slender: 0, short: 0, braced: 0, unbraced: 0, creepZero: 0, KphiFloor: 0, 'gov M02': 0, 'gov M0eM2': 0, 'gov M01M2': 0, 'gov M02M2': 0, 'gov Mmin': 0, M0eFloor: 0, KrIs1: 0, passes: 0, fails: 0, stopped: 0 };
    const cases = [{ b: 300, h: 300, fck: 30, brace: 'braced', l0: 5000, NEd: 1000, Mt: 40, Mb: 40, c: 'single', cnom: 30, plink: 6, nb: 4, phi: 20 }, { b: 300, h: 250, fck: 25, brace: 'braced', l0: 4130, NEd: 1200, Mt: 35, Mb: 25, c: 'double', cnom: 30, plink: 6, nb: 6, phi: 20 },
      { b: 300, h: 250, fck: 25, brace: 'unbraced', l0: 4130, NEd: 1200, Mt: 35, Mb: 25, c: 'double', cnom: 30, plink: 8, nb: 6, phi: 25 }, { b: 250, h: 300, fck: 25, brace: 'braced', l0: 4200, NEd: 1200, Mt: 35, Mb: 25, c: 'double', cnom: 30, plink: 6, nb: 4, phi: 20 }];
    for (let i = 0; i < 300; i++) cases.push({ b: r.step(250, 600, 50), h: r.step(250, 600, 50), fck: r.pick([25, 30, 35, 40, 50]), brace: r.pick(['braced', 'braced', 'unbraced']), l0: r.step(2000, 12000, 250), NEd: r.step(100, 3500, 50), Mt: r.mom(r.pick([60, 250, 900]), 0.1), Mb: r.mom(200, 0.2), c: r.pick(['single', 'double']),
      cnom: r.pick([25, 30, 35, 40]), plink: r.pick([6, 8, 10]), nb: r.pick([4, 6, 8, 10]), phi: r.pick([16, 20, 25, 32, 40]) });
    cases.forEach((v, i) => { window.RZCalc.set('cal4', v); const S = window.RZCalc.sheet('cal4'), x = S.x, d2 = v.cnom + v.plink + v.phi / 2, brc = v.brace !== 'unbraced', Ac = v.b * v.h, fcd = 0.85 * v.fck / 1.5; T.n++;
      const inp = { b: v.b, h: v.h, d: v.h - d2, fck: v.fck, l0: v.l0, N: v.NEd, Mt: v.Mt, Mb: v.Mb, dbl: v.c === 'double', brc }, s0 = L.sixCalc(Object.assign({ phief: 0, Kr: 1, iter: false }, inp));
      const phi = L.phiAnnexB9(v.b, v.h, v.fck), zero = phi <= 2 && s0.lam <= 75 && s0.M02 * 1e3 / v.NEd >= v.h, phief = zero ? 0 : phi * 0.67, six = L.sixCalc(Object.assign({ phief, iter: true }, inp));
      T.eq(i + ' lam', x.lam, six.lam); T.eq(i + ' lim', x.lim, six.laml); T.is(i + ' slender', !!S.flags.slender === six.slender); T.eq(i + ' M02', x.M02, six.M02); T.eq(i + ' Mmin', x.Mmin, six.Mmin); seen[brc ? 'braced' : 'unbraced']++;
      if (six.slender){ seen.slender++; T.eq(i + ' phi', x.phi0, phi); T.eq(i + ' phief', x.phief, phief); if (zero) seen.creepZero++; T.eq(i + ' M01', x.M01, six.M01); if (brc){ T.eq(i + ' M0e', x.M0e, six.M0e); if (six.M0e === 0.4 * six.M02) seen.M0eFloor++; }
        T.eq(i + ' beta', x.beta, six.beta); T.eq(i + ' Kphi', x.Kphi, six.Kphi); if (six.Kphi === 1 && phief > 0) seen.KphiFloor++; T.eq(i + ' r0', x.r0, six.r0); } else seen.short++;
      const As = L.asReq8(v.NEd, six.MEd, v.h, v.b, d2, v.fck);
      if (six.slender && isFinite(As)){ T.eq(i + ' Kr', x.Kr, six.Kr); T.eq(i + ' M2', x.M2, six.M2); if (six.Kr === 1) seen.KrIs1++; }
      if (!isFinite(As)){ seen.stopped++; T.is(i + ' stops where no steel is enough', !!S.halt); return; }
      T.eq(i + ' MEd', x.MEd, six.MEd); seen['gov ' + six.gov]++; T.eq(i + ' As', x.Asx, As); const Asp = v.nb * Math.PI * v.phi * v.phi / 4, w = Asp * 435 / (Ac * fcd), Krp = Math.min(1, (1 + w - six.n) / (0.6 + w)); T.eq(i + ' Asp', x.Asp, Asp);
      let Mf = six.MEd; if (six.slender){ Mf = L.sixCalc(Object.assign({ phief, iter: false, Kr: Krp }, inp)).MEd; T.eq(i + ' Krp', x.Krp, Krp); T.eq(i + ' MEdp', x.MEdp, Mf); }
      const R = L.mrd8(v.NEd, v.h, v.b, [[d2, Asp / 2], [v.h - d2, Asp / 2]], v.fck); if (!R){ seen.stopped++; T.is(i + ' stops where N is beyond the section', !!S.halt); return; } if (S.halt){ T.bad.push(i + ': stopped: ' + S.halt[0]); return; }
      T.eq(i + ' x', x.xna, R.x); T.eq(i + ' MRd', x.MRd, R.M); const mn = Math.max(0.1 * v.NEd * 1e3 / 435, 0.002 * Ac), pass = R.M >= Mf - 1e-9 && Asp >= Math.max(As, mn) - 1e-6 && Asp <= 0.04 * Ac + 1e-6 && v.plink >= Math.max(6, v.phi / 4);
      seen[pass ? 'passes' : 'fails']++; T.is(i + ' verdict ' + S.flags.ok + ' against ' + pass, S.flags.ok === pass); });
    return { n: T.n, compared: T.compared, nbad: T.bad.length, bad: T.bad.slice(0, 6), seen }; }, LABSRC), { slender: 150, short: 20, braced: 150, unbraced: 60, creepZero: 3, 'gov M02': 3, 'gov M0eM2': 30, 'gov M01M2': 3, 'gov M02M2': 30, passes: 30, fails: 30 });

  group('numbers, calculator 5 (Biaxial design)');
  await printed('cal5', 0, { lamz: 57.7, limz: 13.3, lamy: 57.7, limy: 13.3, Kr: 0.788, MEdz: 94.9, MEdy: 54.9, er: 1.73, bet: 0.630, Mp: 129.5, nu: 0.370, mu: 0.160, Asx: 2093, Asp: 2513, Krp: 0.807, MEdpz: 95.9, MEdpy: 55.9, MRdz: 125.7, MRdy: 125.7, NRd: 2624, rN: 0.381, aexp: 1.234, u1: 0.99, u2: 0.97, far: 104 }, 'Worked Example 9.1 (B), 8H20, against Unit 9');
  await printed('cal5', 1, { lamy: 15.6, limy: 11.5, Kr: 0.38, MEdz: 100.8, MEdy: 48.0, er: 2.10, bet: 0.50, Mp: 124.8, mu: 0.065, Asp: 1257, MRdz: 133.5, MRdy: 133.5, NRd: 3268, rN: 0.734, aexp: 1.557, MNz: 90.0, MNy: 6.1, u1: 0.65, u2: 0.74, links: 'H6-400; H6-225' }, 'Faded Example 9.2, 4H20, against Unit 9');
  report('the examples, the four cases of the Lab and 300 random columns against the Lab', await page.evaluate(async LAB => { const { labFns, rnd0, tally } = new Function(LAB + '; return {labFns, rnd0, tally};')(); let L; try { L = await labFns(); } catch (e) { return { err: String(e) }; }
    const r = rnd0(20261405), T = tally(), seen = { labCases: 0, needed: 0, notNeeded: 0, noneSlender: 0, oneSlender: 0, bothSlender: 0, govZ: 0, govY: 0, betaFloor: 0, creepZero: 0, midBars: 0, twoSizes: 0, unbraced: 0, passes: 0, fails: 0, stopped: 0 };
    const mine = i => ({ b: i.b, h: i.h, fck: i.fck, brace: i.brc === false ? 'unbraced' : 'braced', l0z: i.l0z, l0y: i.l0y, NEd: i.N, Mzt: i.Mzt, Mzb: i.Mzb, cz: i.curvz, Myt: i.Myt, Myb: i.Myb, cy: i.curvy, cnom: i.cnom, plink: i.pl, pc: i.pc, nbf: i.nbf, nhf: i.nhf, pi: i.pi });
    const cases = Object.keys(L.BX).map(k => L.BX[k].v); seen.labCases = cases.length;
    cases.push({ b: 300, h: 300, l0z: 5000, l0y: 5000, N: 1000, Mzt: 40, Mzb: 40, curvz: 'single', Myt: 0, Myb: 0, curvy: 'single', fck: 30, cnom: 30, pl: 6, pc: 20, pi: 20, nbf: 1, nhf: 1, brc: true }, { b: 400, h: 400, l0z: 1806, l0y: 1806, N: 2400, Mzt: 90, Mzb: 60, curvz: 'double', Myt: 0, Myb: 0, curvy: 'single', fck: 30, cnom: 30, pl: 6, pc: 20, pi: 20, nbf: 0, nhf: 0, brc: true });
    for (let i = 0; i < 300; i++) cases.push({ b: r.step(250, 600, 50), h: r.step(250, 600, 50), l0z: r.step(1500, 8000, 250), l0y: r.step(1500, 8000, 250), N: r.step(150, 3500, 50), Mzt: r.mom(r.pick([40, 250]), 0.15), Mzb: r.mom(150, 0.2), curvz: r.pick(['single', 'double']), Myt: r.mom(r.pick([20, 120]), 0.3), Myb: r.mom(80, 0.3), curvy: r.pick(['single', 'double']),
      fck: r.pick([25, 30, 35, 40, 50]), cnom: r.pick([25, 30, 35, 40]), pl: r.pick([6, 8, 10]), pc: r.pick([16, 20, 25, 32]), pi: r.pick([12, 16, 20, 25]), nbf: r.pick([0, 0, 1, 2, 3]), nhf: r.pick([0, 0, 1, 2]), brc: r() < 0.8 });
    cases.forEach((c, i) => { const v = mine(c); window.RZCalc.set('cal5', v); const S = window.RZCalc.sheet('cal5'), x = S.x, Q = L.colRun(c), nI = 2 * c.nbf + 2 * c.nhf; T.n++;
      ['z', 'y'].forEach(a => { const A = Q.A[a]; T.eq(i + ' lam' + a, x['lam' + a], A.lam); T.eq(i + ' lim' + a, x['lim' + a], A.laml); T.eq(i + ' rm' + a, x['rm' + a], A.rm); T.is(i + ' slender ' + a, !!S.flags['slender' + a] === A.slender); T.eq(i + ' M02' + a, x['M02' + a], A.M02); T.eq(i + ' Mmin' + a, x['Mmin' + a], A.Mmin);
        if (A.slender){ T.eq(i + ' M01' + a, x['M01' + a], A.M01); T.eq(i + ' Kphi' + a, x['Kphi' + a], A.Kphi); T.eq(i + ' r0' + a, x['r0' + a], A.r0); } });
      seen[['noneSlender', 'oneSlender', 'bothSlender'][Q.sl.length]]++; if (c.brc === false) seen.unbraced++; if (nI) seen.midBars++; if (nI && c.pi !== c.pc) seen.twoSizes++;
      if (Q.sl.length){ T.eq(i + ' phi', x.phi0, Q.phi); T.eq(i + ' phief', x.phief, Q.phief); if (Q.zero) seen.creepZero++; }
      if (!isFinite(Q.As_req) || !Q.MR.z || !Q.MR.y){ seen.stopped++; T.is(i + ' stops where the Lab has no answer', !!S.halt); return; } if (S.halt){ T.bad.push(i + ': stopped: ' + S.halt[0]); return; }
      if (Q.sl.length){ T.eq(i + ' Kr', x.Kr, Q.Kr); T.eq(i + ' Krp', x.Krp, Q.Krp); }
      T.eq(i + ' MEdz', x.MEdz, Q.MEd.z); T.eq(i + ' MEdy', x.MEdy, Q.MEd.y); T.eq(i + ' lr', x.lr, Q.bx.lr1); T.eq(i + ' er', x.er, Q.bx.er1); T.is(i + ' needed', !!S.flags.need === Q.bx.needed); seen[Q.bx.needed ? 'needed' : 'notNeeded']++;
      if (Q.bx.needed){ T.eq(i + ' beta', x.bet, Q.bx.bet); T.eq(i + ' Mp', x.Mp, Q.bx.Mp); seen[Q.bx.gov === 'z' ? 'govZ' : 'govY']++; if (Q.bx.bet === 0.3) seen.betaFloor++; }
      T.eq(i + ' As', x.Asx, Q.As_req); T.eq(i + ' Asp', x.Asp, Q.Asp); T.eq(i + ' Asmin', x.Asmin, Q.As_min); T.eq(i + ' Asmax', x.Asmax, Q.As_max); if (nI) T.eq(i + ' far', x.far, Q.far);
      ['z', 'y'].forEach(a => { T.eq(i + ' final M' + a, x[Q.A[a].slender ? 'MEdp' + a : 'MEd' + a], Q.MEdp[a]); T.eq(i + ' MRd' + a, x['MRd' + a], Q.MR[a].M); T.eq(i + ' x' + a, x['xna' + a], Q.MR[a].x); });
      if (Q.ix){ T.eq(i + ' NRd', x.NRd, Q.ix.NRd); T.eq(i + ' a', x.aexp, Q.ix.a); T.eq(i + ' sum z', x.u1, Q.ix.cases[0].s); T.eq(i + ' sum y', x.u2, Q.ix.cases[1].s); T.eq(i + ' MNy', x.MNy, Q.ix.cases[0].my); T.eq(i + ' MNz', x.MNz, Q.ix.cases[1].mz); }
      const pass = !!Q.pass && c.pl >= Math.max(6, Math.max(c.pc, nI ? c.pi : c.pc) / 4); seen[pass ? 'passes' : 'fails']++; T.is(i + ' verdict ' + S.flags.ok + ' against ' + pass, S.flags.ok === pass); });
    return { n: T.n, compared: T.compared, nbad: T.bad.length, bad: T.bad.slice(0, 6), seen }; }, LABSRC), { labCases: 4, needed: 100, notNeeded: 10, noneSlender: 20, oneSlender: 40, bothSlender: 60, govZ: 40, govY: 30, midBars: 100, twoSizes: 60, unbraced: 30, passes: 30, fails: 30 });
  ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
  await ctx.close();
  ({ ctx, page, errs } = await open(browser, 'calc-cal1'));

  // ------------------------------------------------------------------ the boxes
  group('boxes and buttons');
  await page.click('#cal1 [data-preset="0"]'); await page.waitForTimeout(200);
  const n0 = (await sheet(page)).x.n;
  await page.fill('#cal1-NEd', '600'); await page.waitForTimeout(400);
  s = await sheet(page);
  ok(Math.abs(s.x.n - n0 / 2) < 1e-12 && s.result.some(r => r[1] === 'Non-slender'), 'typing N_Ed = 600 halves n (' + s.x.n.toFixed(4) + ') and changes a verdict, without pressing anything');
  ok(await page.evaluate(() => window.RZ.current()) === 'calc', 'typing in a box does not trigger a shortcut of the page');
  await page.fill('#cal1-b', '10'); await page.waitForTimeout(400);
  s = await sheet(page);
  ok(s.bad.join() === 'b' && s.badMsg && s.rows === 0 && s.result === null && await page.getAttribute('#cal1-b', 'aria-invalid') === 'true', 'b = 10 mm is out of range: the box is marked, a message says so, and no working is shown for a wrong value');
  await page.fill('#cal1-b', ''); await page.waitForTimeout(400);
  ok((await sheet(page)).bad.join() === 'b', 'an empty box is marked too');
  await page.fill('#cal1-b', '262.5'); await page.waitForTimeout(400);
  s = await sheet(page);
  ok(s.bad.length === 0 && !s.badMsg && s.rows >= 35 && s.x.b === 262.5 && s.x.Ac === 262.5 * 300, 'a decimal value is taken as typed (b = 262.5 mm, A_c = ' + s.x.Ac + ')');
  await page.click('#cal1 .calc-g[data-k="brace"] button[data-v="unbraced"]'); await page.waitForTimeout(200);
  s = await sheet(page);
  ok(/UNBRACED/i.test(s.parts[3]) && s.parts.length === 7 && s.summary.filter(r => /lim/.test(r[0])).length === 1 && s.x.rmz === 1, 'Unbraced: Eq. 5.16, r_m = 1 and one limit for both axes (' + s.parts.length + ' parts)');
  await page.click('#cal1 .calc-g[data-k="base"] button[data-v="pinned"]'); await page.fill('#cal1-L1z', '0'); await page.waitForTimeout(400);
  s = await sheet(page);
  ok(s.stop && /mechanism/.test(s.stop) && s.result === null && s.parts.length === 4, 'unbraced, pinned base and no beam about z: the sheet stops at the effective length and says that it is a mechanism');
  await page.click('#cal1 .calc-g[data-k="brace"] button[data-v="braced"]'); await page.waitForTimeout(200);
  s = await sheet(page);
  ok(!s.stop && s.x.k2z === 'INF' && s.x.k1z === 'INF' && Math.abs(s.x.l0z - s.x.lz) < 1e-9 && s.x.lz === 6000 && s.kerr === 0, 'braced with both ends pinned about z: l_0 = l = H (' + s.x.l0z + ' mm), shown without an error');
  await page.fill('#cal1-L1z', '500'); await page.waitForTimeout(400);
  ok(/1000 mm/.test((await sheet(page)).stop || ''), 'a beam span of 500 mm is refused with its reason');
  await page.fill('#cal1-L1z', '5500'); await page.fill('#cal1-Mzt', '75.5'); await page.waitForTimeout(400);
  const kept = await page.evaluate(() => window.RZCalc.values('cal1'));
  await page.reload(); await page.waitForFunction(() => window.RZCalc && window.RZ); await page.waitForTimeout(900);
  const back = await page.evaluate(() => ({ v: window.RZCalc.values('cal1'), box: document.getElementById('cal1-Mzt').value, seg: document.querySelector('#cal1 .calc-g[data-k="base"] button[aria-pressed="true"]').getAttribute('data-v') }));
  ok(JSON.stringify(back.v) === JSON.stringify(kept) && back.box === '75.5' && back.seg === 'pinned', 'the values typed are there again after a reload');
  await page.click('#cal1 [data-preset="1"]'); await page.waitForTimeout(200);
  ok((await page.inputValue('#cal1-H')) === '3500' && (await sheet(page)).x.NEd === 1600, 'a starting case fills every box');
  await shot(page, 'calc-desktop');
  ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
  await ctx.close();

  // ------------------------------------------------------------------ KaTeX out of reach
  group('KaTeX out of reach');
  ({ ctx, page, errs } = await open(browser, 'calc-cal1', { block: '**/katex.min.js', wait: 1500 }));
  s = await sheet(page);
  const rawTxt = await page.evaluate(() => document.querySelector('#cal1 .cs-row .cs-kx').textContent);
  ok(s.typeset === 0 && s.raw === s.eq && s.eq > 60 && /\\boxed\{5400\}/.test(rawTxt) && s.result.length === 8, 'the working shows as its source, with every number, and the result table is whole');
  ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
  await ctx.close();

  // ------------------------------------------------------------------ phone, Bahasa Melayu, dark
  for (const [label, prefs] of [['phone 390 px, English, light, 100%', { lang: 'en', theme: 'light', font: 1 }], ['phone 390 px, Bahasa Melayu, dark, 130%', { lang: 'ms', theme: 'dark', font: 1.3 }]]){
    group(label);
    ({ ctx, page, errs } = await open(browser, 'calc-cal1', { vp: { width: 390, height: 844 }, prefs, wait: 1300 }));
    await page.evaluate(() => window.RZCalc.set('cal1', { brace: 'unbraced', base: 'fixed' })); await page.waitForTimeout(300);
    const ph = await page.evaluate(() => { const sec = document.getElementById('cal1'), bar = document.querySelector('#v-calc > .subnav'), de = document.documentElement, vis = e => getComputedStyle(e).display !== 'none';
      const wide = [...sec.querySelectorAll('.cs-kx')].filter(e => e.scrollWidth > e.clientWidth + 1).length, out = [...sec.querySelectorAll('.cs-row, .cs-given, .calc-top')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).length;
      return { sw: de.scrollWidth, cw: de.clientWidth, chips: [...bar.querySelectorAll('.sc')].every(c => { const r = c.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth; }), cur: bar.querySelector('.sc[aria-current="true"]').innerText.replace(/\s+/g, ' ').trim(),
        wide, out, boxes: [...sec.querySelectorAll('.calc-g input')].every(i => { const r = i.getBoundingClientRect(); return r.width >= 80 && r.height >= 30 && r.right <= innerWidth; }),
        en: [...sec.querySelectorAll('.en')].filter(vis).length, ms: [...sec.querySelectorAll('.ms')].filter(vis).length, h4: [...sec.querySelectorAll('.cs-given h4, .cs-sec h4')].map(h => h.innerText.replace(/\s+/g, ' ').trim()).slice(0, 3).join(' | '),
        ink: getComputedStyle(sec.querySelector('.katex')).color === getComputedStyle(sec.querySelector('.cs')).color, bg: getComputedStyle(sec.querySelector('.calc-g input')).backgroundColor }; });
    ok(ph.sw <= ph.cw && ph.out === 0, 'no sideways scroll of the page; every row stays inside the screen (' + ph.sw + ' ≤ ' + ph.cw + ')');
    ok(ph.chips && /^1 Slenderness$/.test(ph.cur), 'the five buttons fit the row, the one on screen with its name (' + ph.cur + ')');
    ok(ph.boxes, 'every box is at least 80 × 30 px and inside the screen');
    ok(ph.ink, 'the equations take the colour of the text of the theme');
    if (prefs.lang === 'ms') ok(ph.en === 0 && ph.ms > 100 && /DATA YANG DIBERI/.test(ph.h4) && /HASIL/.test(ph.h4), 'Malay throughout (' + ph.ms + ' Malay strings, no English one shown): ' + ph.h4);
    else ok(ph.ms === 0 && /GIVEN DATA/.test(ph.h4) && /RESULT/.test(ph.h4), 'English throughout: ' + ph.h4);
    console.log('   (' + ph.wide + ' equation' + (ph.wide === 1 ? '' : 's') + ' wider than the phone scroll inside their own line)');
    await shot(page, 'calc-phone-' + prefs.lang);
    for (const id of ['cal2', 'cal3', 'cal4', 'cal5']){
      await page.click('#v-calc > .subnav .sc[data-id="' + id + '"]'); await page.waitForTimeout(450);
      const q = await page.evaluate(i => { const sec = document.getElementById(i), de = document.documentElement, vis = e => getComputedStyle(e).display !== 'none';
        return { sw: de.scrollWidth, cw: de.clientWidth, out: [...sec.querySelectorAll('.cs-row, .cs-given, .calc-top')].filter(e => e.getBoundingClientRect().right > innerWidth + 1).length, typeset: sec.querySelectorAll('.cs-kx .katex').length, eq: sec.querySelectorAll('.cs-kx').length,
          en: [...sec.querySelectorAll('.en')].filter(vis).length, ms: [...sec.querySelectorAll('.ms')].filter(vis).length, tbl: [...sec.querySelectorAll('.tbl')].filter(t => t.scrollWidth > t.clientWidth + 1).length, grids: sec.querySelectorAll('.cs-grid').length,
          cur: (r => r.left >= 0 && r.right <= innerWidth + 1)(document.querySelector('#v-calc > .subnav .sc[aria-current="true"]').getBoundingClientRect()) }; }, id);
      ok(q.sw <= q.cw && q.out === 0 && q.eq > 20 && q.typeset === q.eq && q.cur && (prefs.lang === 'ms' ? q.en === 0 && q.ms > 60 : q.ms === 0),
        id + ': no sideways scroll, ' + q.eq + ' equations typeset, the button of the calculator in sight, ' + (prefs.lang === 'ms' ? 'Malay throughout (' + q.ms + ' strings)' : 'English throughout') + '; ' + q.tbl + ' of ' + q.grids + ' tables scroll inside their own box');
      if (id === 'cal4' || id === 'cal5') await shot(page, 'calc-phone-' + id + '-' + prefs.lang);
    }
    ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
    await ctx.close();
  }
  // ------------------------------------------------------------------ one calculator for every Unit
  if (UNIT === '07-columns-1'){
    group('the same calculator from Units 7, 8 and 9');
    ({ ctx, page, errs } = await open(browser, 'calc-cal1'));
    await page.fill('#cal1-NEd', '777'); await page.evaluate(() => document.querySelector('#cal3 [data-preset="1"]').click()); await page.waitForTimeout(400);
    for (const [unit, first] of [['08-columns-2', 'cal3'], ['09-columns-3', 'cal4']]){
      await page.goto(BASE + '/SEAA4333-RCD2/' + unit + '/index.html#calc'); await page.waitForFunction(() => window.RZCalc && window.RZSubtabs && window.RZ); await page.waitForTimeout(1200);
      const o = await page.evaluate(() => ({ N: window.RZCalc.values('cal1').NEd, box: document.getElementById('cal1-NEd').value, h3: window.RZCalc.values('cal3').h, shown: [...document.querySelectorAll('#v-calc section.csec')].filter(e => e.offsetHeight > 0).map(e => e.id).join(),
        five: [...document.querySelectorAll('#v-calc section.csec[data-calc]')].map(e => e.id).join(), typeset: document.querySelectorAll('#v-calc .cs-kx .katex').length, eq: document.querySelectorAll('#v-calc .cs-kx').length, ver: window.RZCalc.version }));
      ok(o.five === 'cal1,cal2,cal3,cal4,cal5' && o.shown === first && o.typeset === o.eq && o.eq > 300, unit + ': the same five calculators, opening on ' + first + ', ' + o.eq + ' equations typeset');
      ok(o.N === 777 && o.box === '777' && o.h3 === 300, unit + ': the values typed in Unit 7 are there (N_Ed = ' + o.N + ' kN in calculator 1, Faded Example 8.2 in calculator 3)');
    }
    await page.fill('#cal4-l0', '6100'); await page.waitForTimeout(400);
    await page.goto(PAGE + '#calc-cal4'); await page.waitForFunction(() => window.RZCalc && window.RZ); await page.waitForTimeout(900);
    ok(await page.evaluate(() => window.RZCalc.values('cal4').l0) === 6100, 'and a value typed in Unit 9 is there in Unit 7');
    const prog = await page.evaluate(() => JSON.stringify(Object.keys(localStorage).sort()));
    ok(/seaa4333-calc-v1/.test(prog), 'they are kept under one key of the course: ' + prog);
    ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
    await ctx.close();
  }
  await browser.close();

  console.log((fails ? 'FAILED: ' + fails + ' of ' : 'passed: ') + total + ' checks');
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
