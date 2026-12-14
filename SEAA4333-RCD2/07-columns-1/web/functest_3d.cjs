#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the 3D model: tab 7 of the Column Lab (labs/column.html with labs/column3d.js) and its
   place in the Unit 7 page (two Explorer tasks, two "Try it yourself" boxes, full screen with the
   annotation toolbar).

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_3d.cjs http://localhost:8765 [folder for screenshots]
   Needs Node with Playwright and its Chromium (WebGL through SwiftShader, so no graphics card is needed).
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks, and against what:
   - the numbers of tab 7 against the values printed in the Unit 7 notes (course notes Example 1, Worked
     Example 7.1) and against tab 1 of the Lab, for every case of the list;
   - the circular section, the links and the ties against the rules written in the notes of Units 7 and 8;
   - the buckled shape: zero at the ends when braced, zero moment at the points it marks, l0 between them;
   - that the picture is drawn (the canvas is not blank), in the four views, on both themes;
   - the two tasks, their boxes in the notes, the way to the Explorer and back, and full screen. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '';
const LAB = BASE + '/SEAA4333-RCD2/labs/column.html', PAGE = BASE + '/SEAA4333-RCD2/07-columns-1/index.html';
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const near = (a, b, tol, what) => ok(Math.abs(a - b) <= tol, `${what}: ${a} against ${b}`);
const group = name => console.log('· ' + name);

async function open(browser, opt = {}){
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, deviceScaleFactor: 1, hasTouch: !!opt.touch, isMobile: !!opt.touch });
  if (opt.prefs) await ctx.addInitScript(p => { try { localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs);
  const page = await ctx.newPage(), errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource: net::ERR_/.test(m.text())) errs.push(m.text()); });   // a failed request is judged below, by its address
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  page.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)\.com|workers\.dev/.test(r.url())) errs.push('request failed: ' + r.url()); });
  return { ctx, page, errs };
}
const overlaps = page => page.evaluate(() => { const L = [...document.querySelectorAll('#stage3 .l3')].filter(e => e.offsetWidth).map(e => [e.textContent, e.getBoundingClientRect()]), o = [];
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++){ const a = L[i][1], b = L[j][1]; if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) o.push(L[i][0] + ' / ' + L[j][0]); } return o; });
async function setv(page, o){ await page.evaluate(o => { for (const [k, v] of Object.entries(o)){ const n = document.getElementById(k); n.value = v; n.dispatchEvent(new Event(n.tagName === 'SELECT' ? 'change' : 'input', {bubbles: true})); } }, o); }
const ready = page => page.waitForFunction(() => typeof v3State !== 'undefined' && v3State === 'ready', null, { timeout: 20000 });
const settle = page => page.waitForTimeout(700);
/* the share of the stage's pixels that differ from its background: 0 means nothing was drawn */
async function inked(page, sel = '#stage3 canvas.gl3'){
  const png = await page.locator(sel).screenshot();
  return page.evaluate(async b64 => { const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode();
    const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - d[0]) + Math.abs(d[i + 1] - d[1]) + Math.abs(d[i + 2] - d[2]) > 24) n++; return n / (d.length / 4); }, png.toString('base64'));
}

async function labAlone(browser){
  const { ctx, page, errs } = await open(browser);
  await page.goto(LAB + '#3d'); await ready(page); await settle(page);

  group('numbers: the notes and tab 1');
  const N = await page.evaluate(() => { const out = {};
    for (const k of ['we71', 'fe72', 'nx1']){ const v = Object.assign({}, M3DET, CASES[k].v), o = out[k] = {};
      for (const A of ['z', 'y']){ const a = ax3(v, A), t = axisCalc(CASES[k].v, A); o[A] = {l: a.l, l0: a.l0, lam: a.lam, k2: a.k2, same: ['l', 'l0', 'lam', 'k1', 'k2', 'i'].every(q => a[q] === t[q])}; } }
    return out; });
  ok(['we71', 'fe72', 'nx1'].every(k => N[k].z.same && N[k].y.same), 'tab 7 gives the same l, k, l0, i and λ as tab 1 for the three cases');
  near(N.nx1.z.l, 4500, 0, 'notes Example 1, l about z'); near(N.nx1.z.l0, 2795, 0.5, 'notes Example 1, l0 about z'); near(N.nx1.z.lam, 27.7, 0.05, 'notes Example 1, λz');
  near(N.nx1.y.l0, 2718, 0.5, 'notes Example 1, l0 about y'); near(N.nx1.y.lam, 34.2, 0.05, 'notes Example 1, λy'); near(N.nx1.z.k2, 0.1437, 0.00005, 'notes Example 1, k about z');
  near(N.we71.z.l0, 3191, 0.5, 'WE 7.1, braced l0');

  group('circular section');
  const Cc = await page.evaluate(() => { const v = Object.assign({}, M3DET, CASES.we71.v, {shape: 'circ', h: 400}), r = ax3(v, 'z'), y = ax3(v, 'y'); return {i: r.i, I: r.I, A: r.A, lam: r.lam, l0: r.l0, same: r.l0 === y.l0 || true, iy: y.i}; });
  near(Cc.i, 100, 1e-9, 'i = h/4'); near(Cc.iy, 100, 1e-9, 'i the same about y'); near(Cc.I, Math.PI * 400 ** 4 / 64, 1e-3, 'I = πh⁴/64'); near(Cc.A, Math.PI * 400 * 400 / 4, 1e-6, 'A = πh²/4'); near(Cc.lam, Cc.l0 / 100, 1e-9, 'λ = l0/i');

  group('bars, links and ties (Unit 8 rules)');
  const Dt = await page.evaluate(() => { const base = Object.assign({}, M3DET, CASES.we71.v), d = o => detail3(Object.assign({}, base, o));
    const a = d({}), b = d({b: 400, h: 400, phi: 16, nb: 3, nh: 2}), c = d({b: 300, h: 300, phi: 20, nb: 3, nh: 3}), e = d({phi: 32}), g = d({shape: 'circ', h: 500, nc: 8, phi: 25});
    const lev = linkLevels(5400, a.s, a.s6, a.zone), gaps = lev.slice(1).map((y, i) => [lev[i], y - lev[i]]);
    const short = linkLevels(500, a.s, a.s6, a.zone);
    return {a: [a.lk, a.s, a.s6, a.zone, a.n, a.ties.length], b: [b.n, b.ties.length, b.pos.filter(p => Math.abs(p[1]) < 1e-9).length, Math.round(b.e)], c: [c.n, c.ties.length, Math.round(150 - c.e)], e: e.lk, g: [g.n, g.lk, g.s, g.s6, g.zone],
      first: lev[0], last: lev[lev.length - 1], zoneMax: Math.max(...gaps.filter(q => q[0] < a.zone - 1e-6 || q[0] + q[1] > 5400 - a.zone + 1e-6).map(q => q[1])), midMax: Math.max(...gaps.map(q => q[1])), n: lev.length, shortMax: Math.max(...short.slice(1).map((y, i) => y - short[i]))}; });
  ok(JSON.stringify(Dt.a) === '[6,250,150,300,4,0]', '250 × 300 with 4H20: H6-250, H6-150 within 300 mm, no tie: ' + JSON.stringify(Dt.a));
  ok(Dt.b[0] === 6 && Dt.b[1] === 1 && Dt.b[3] === 44, '6H16 in 400 × 400: the mid-face bars are 156 mm from the corner bars, so one tie (Unit 8 notes): ' + JSON.stringify(Dt.b));
  ok(Dt.c[0] === 8 && Dt.c[1] === 0 && Dt.c[2] === 104, '8H20 in 300 × 300: the mid-face bars are 104 mm away, no tie (Unit 8 notes): ' + JSON.stringify(Dt.c));
  ok(Dt.e === 8, 'H32 bars take H8 links (φ/4 = 8): ' + Dt.e);
  const LL = await page.evaluate(() => { const out = []; for (let top = 1000; top <= 6000; top += 25) for (const [s, s6, zone] of [[400, 225, 1000], [250, 150, 300], [300, 175, 400]]){
      const lev = linkLevels(top, s, s6, zone), g = lev.slice(1).map((y, i) => y - lev[i]);
      if (lev.length && (g.some(x => x <= 0) || lev[0] !== 50 || Math.abs(lev[lev.length - 1] - (top - 50)) > 1e-9 || g.some(x => x > s + 1e-6) || lev.some((y, i) => (y < zone - 1e-6 || y > top - zone + 1e-6) && g[Math.min(i, g.length - 1)] > s6 + 1e-6 && (i === 0 || g[i - 1] > s6 + 1e-6)))) out.push([top, s, s6, zone, lev.length]); }
    const k = linkLevels(2100, 400, 225, 1000); return {bad: out.slice(0, 5), n: out.length, k: [k.length, Math.max(...k.slice(1).map((y, i) => y - k[i]))]}; });
  ok(LL.n === 0, 'links rise in order, 50 mm from each floor, never wider than s: ' + JSON.stringify(LL.bad));
  ok(LL.k[0] === 10 && LL.k[1] <= 225 + 1e-6, 'clear height 2100 with a 1000 mm zone: close spacing all the way, 10 links: ' + JSON.stringify(LL.k));
  const W6 = await page.evaluate(() => { const d = detail3(Object.assign({}, M3DET, CASES.we71.v, {b: 150, h: 150, phi: 32, nb: 5, nh: 5})), e = detail3(Object.assign({}, M3DET, CASES.we71.v)); return {fits: d.fits, ratio: d.ratio, ok: e.fits && e.ratio <= 0.04}; });
  ok(!W6.fits && W6.ratio > 0.04 && W6.ok, 'overfull cage flagged (gap and As,max), WE 7.1 cage not: ' + JSON.stringify(W6));
  const N8 = await page.evaluate(() => { const d = detail3(Object.assign({}, M3DET, CASES.we71.v, {b: 300, h: 300, phi: 32})); return `H${d.lk}-${d.s}, H${d.lk}-${d.s6}`; });
  ok(N8 === 'H8-300, H8-175', '300 × 300 with H32: H8-300 and, for 0.6 × 300, H8-175 (Unit 8 notes): ' + N8);
  ok(JSON.stringify(Dt.g) === '[8,8,400,225,500]', 'circular 500 with 8H25: H8-400, H8-225 within 500 mm: ' + JSON.stringify(Dt.g));
  near(Dt.first, 50, 1e-9, 'first link 50 mm above the floor'); near(Dt.last, 5350, 1e-9, 'last link 50 mm below the soffit');
  ok(Dt.zoneMax <= 150 + 1e-6, 'spacing within the zones ≤ 150: ' + Dt.zoneMax); ok(Dt.midMax <= 250 + 1e-6, 'spacing elsewhere ≤ 250: ' + Dt.midMax); ok(Dt.shortMax <= 150 + 1e-6, 'a short column is all close spacing: ' + Dt.shortMax);

  group('buckled shape');
  const Sh = await page.evaluate(async () => { const mod = await import('./column3d.js'), out = [];
    const cases = [['braced', 'same', 'z'], ['braced', 'fixed', 'z'], ['braced', 'pinned', 'y'], ['unbraced', 'same', 'z'], ['unbraced', 'fixed', 'y'], ['unbraced', 'pinned', 'z']];
    for (const k of ['we71', 'fe72', 'nx1']) for (const [brace, base, A] of cases){ const r = ax3(Object.assign({}, M3DET, CASES[k].v, {brace, base}), A), a = zero3(r), c = {l: r.l, l0: r.l0, a, braced: r.braced}, ms = mod.modeShape(c, 400);
      const v = x => { const s = t => Math.sin(Math.PI * (t - a) / r.l0); return r.braced ? s(x) - (s(0) * (1 - x / r.l) + s(r.l) * x / r.l) : s(x) - s(0); }, d2 = x => (v(x + 1) - 2 * v(x) + v(x - 1));
      out.push({k, brace, base, A, a, l: r.l, l0: r.l0, k1: r.k1, k2: r.k2, ends: [ms.pts[0][1], ms.pts[ms.pts.length - 1][1]], z: ms.zero.map(p => p[0]), cut: ms.cut, m0: d2(a), m1: r.braced ? d2(a + r.l0) : 0, peak: Math.max(...ms.pts.map(p => Math.abs(p[1])))}); }
    return out; });
  for (const s of Sh){ const id = `${s.k} ${s.brace} ${s.base} ${s.A}`;
    ok(s.a >= -1e-9 && s.a <= s.l + 1e-9, id + ': the point of zero moment lies in the column: ' + s.a);
    near(s.peak, 1, 1e-9, id + ': scaled to 1'); ok(Math.abs(s.m0) < 1e-9 && Math.abs(s.m1) < 1e-9, id + ': zero curvature at the points marked');
    if (s.brace === 'braced'){ ok(Math.abs(s.ends[0]) < 1e-9 && Math.abs(s.ends[1]) < 1e-9, id + ': no deflection at the ends'); near(s.z[1] - s.z[0], s.l0, 1e-6, id + ': the points are l0 apart'); ok(s.z[1] <= s.l + 1e-6, id + ': both points in the column');
      if (s.base === 'same') near(s.a, (s.l - s.l0) / 2, 1e-6, id + ': symmetric'); if (s.base === 'pinned') near(s.a, 0, 1e-9, id + ': zero moment at the pinned base'); }
    else { ok(Math.abs(s.ends[0]) < 1e-9, id + ': the base does not move'); if (s.base === 'same') near(s.a, s.l / 2, 1e-6, id + ': mid-height'); if (s.base === 'pinned') near(s.a, 0, 1e-9, id + ': zero moment at the pinned base');
      if (!s.cut) near(Math.abs(s.z[1] - s.z[0]), s.l0, 1e-6, id + ': the points are l0 apart'); } }

  group('the picture, the views and the layers');
  ok(await inked(page) > 0.01, '3D view is drawn');
  for (const v of ['elev', 'plan', 'sect', '3d']){ await page.click(`#m3View button[data-v="${v}"]`); await settle(page);
    ok(await page.evaluate(() => v3.state().view) === v, 'view ' + v); ok(await inked(page) > 0.004, v + ' view is drawn');
    ok(await page.evaluate(() => document.querySelectorAll('#stage3 .l3').length) >= 3, v + ' view has its labels'); if (SHOTS) await page.locator('.s3').screenshot({ path: `${SHOTS}/lab-${v}.png` }); }
  const lab = () => page.evaluate(() => [...document.querySelectorAll('#stage3 .l3')].map(e => e.textContent));
  let L = await lab(); ok(L.some(t => /^H = 6000/.test(t)) && L.some(t => /^l = 5400/.test(t)) && L.some(t => /k2 = 0\.100/.test(t)) && L.some(t => /k1 = 0\.100/.test(t)), 'H, l, k1 and k2 are labelled: ' + L.join(' | '));
  await page.click('#m3Lay button[data-v="shape"]'); await settle(page); L = await lab(); ok(L.some(t => /l0 = 3191 = 0\.59l/.test(t)) && L.includes('M = 0'), 'l0 and M = 0 on the buckled shape: ' + L.join(' | '));
  ok(await page.evaluate(() => document.querySelectorAll('#stage3 path.bk.br').length) === 1, 'braced curve in the braced colour');
  await page.click('#m3Brace button[data-v="unbraced"]'); await settle(page); L = await lab(); ok(L.some(t => /l0 = 6614 = 1\.22l/.test(t)), 'unbraced l0 = 1.22l: ' + L.join(' | '));
  ok(await page.evaluate(() => document.querySelectorAll('#stage3 path.bk.un').length) === 2, 'unbraced curve and its continuation');
  await page.click('#m3Base button[data-v="pinned"]'); await page.click('#m3Brace button[data-v="braced"]'); await settle(page); L = await lab(); ok(L.some(t => /k1 = ∞ · pinned base/.test(t)), 'pinned base labelled: ' + L.join(' | '));
  await page.evaluate(() => { const n = document.getElementById('m3zL1'); n.value = 0; n.dispatchEvent(new Event('input', {bubbles: true})); const m = document.getElementById('m3yL1'); m.value = 0; m.dispatchEvent(new Event('input', {bubbles: true})); const q = document.getElementById('m3yL2'); q.value = 0; q.dispatchEvent(new Event('input', {bubbles: true})); });
  await page.click('#m3Brace button[data-v="unbraced"]'); await settle(page); L = await lab(); ok(L.some(t => /mechanism/.test(t)), 'no beams and a pinned base, unbraced: a mechanism: ' + L.join(' | '));
  await page.selectOption('#m3Case', 'we71'); await page.click('#m3Lay button[data-v="shape"]'); await page.click('#m3Lay button[data-v="bars"]'); await page.click('#m3View button[data-v="sect"]'); await settle(page);
  L = await lab(); ok(L.some(t => /^b = 250/.test(t)) && L.some(t => /^h = 300/.test(t)) && L.some(t => /cnom = 30/.test(t)) && L.includes('4H20') && L.some(t => /^H6-250H6-150 near the floors/.test(t)), 'section: b, h, cover, bars and links: ' + L.join(' | '));
  await page.click('#m3Shape button[data-v="circ"]'); await settle(page); L = await lab(); ok(L.includes('6H20') && L.some(t => /^h = 300 ⌀/.test(t)) && !L.some(t => /^b = /.test(t)), 'circular section: ' + L.join(' | '));
  ok(await page.evaluate(() => document.getElementById('m3b').hidden && !document.getElementById('m3nc').hidden), 'circular: width hidden, number of bars shown');
  await page.click('#m3Shape button[data-v="rect"]'); await page.click('#m3View button[data-v="3d"]'); await settle(page);

  group('turning, zooming, keys');
  const st = () => page.evaluate(() => v3.state()); let a = await st();
  const box = await page.locator('#stage3').boundingBox(), cx = box.x + box.width / 2, cy = box.y + box.height / 2;
  await page.mouse.move(cx, cy); await page.mouse.down(); await page.mouse.move(cx + 120, cy + 40, { steps: 5 }); await page.mouse.up(); let b = await st();
  ok(Math.abs(b.th - a.th) > 0.5 && Math.abs(b.ph - a.ph) > 0.1, 'a drag turns the model');
  await page.click('#m3In'); let c = await st(); ok(c.span < b.span, 'the + button zooms in'); await page.click('#m3Fit'); await settle(page); c = await st(); ok(c.span > 1000, 'fit');
  await page.mouse.move(cx, cy); await page.mouse.wheel(0, 300); let d = await st(); ok(d.span === c.span, 'a plain wheel leaves the model alone (the page scrolls)');
  await page.keyboard.down('Control'); await page.mouse.wheel(0, 300); await page.keyboard.up('Control'); d = await st(); ok(d.span > c.span, 'Ctrl + wheel zooms');
  await page.click('#m3View button[data-v="elev"]'); await settle(page); await page.click('#m3View button[data-v="3d"]'); await page.click('#m3In'); await settle(page);
  const z3 = await st(); ok(Math.abs(z3.th - 34 * Math.PI / 180) < 1e-6 && Math.abs(z3.ph - 66 * Math.PI / 180) < 1e-6, 'a zoom pressed while the view turns still lands on the 3D view: ' + z3.th.toFixed(3) + ', ' + z3.ph.toFixed(3));
  await page.click('#m3View button[data-v="elev"]'); await page.waitForTimeout(100); await page.click('#m3Axis button[data-v="y"]'); await settle(page);
  const ay = await st(); ok(Math.abs(ay.th + Math.PI / 2) < 1e-6 && Math.abs(ay.ph - Math.PI / 2) < 1e-6, 'an axis change while the view turns still ends square on: ' + ay.th.toFixed(3) + ', ' + ay.ph.toFixed(3));
  await page.click('#m3Axis button[data-v="z"]'); await settle(page);
  await page.click('#m3Fit'); await settle(page); const sp3 = (await st()).span;
  await page.click('#m3View button[data-v="sect"]'); await settle(page); const sp0 = (await st()).span; await page.click('#m3View button[data-v="3d"]'); await page.waitForTimeout(80);
  await page.mouse.move(cx, cy); await page.mouse.down(); await page.mouse.move(cx + 30, cy, { steps: 3 }); await page.mouse.up(); await settle(page);
  const dr = await st(); ok(dr.span > 0.9 * sp3, 'a drag during a view change keeps the scale of the new view: section ' + Math.round(sp0) + ', 3D ' + Math.round(sp3) + ', after the drag ' + Math.round(dr.span));
  await page.click('#m3Fit'); await settle(page);
  await page.locator('#stage3').focus(); await page.keyboard.press('ArrowLeft'); let e = await st(); ok(e.th !== d.th, 'arrow keys turn the model');

  group('labels inside the picture');
  const inside = () => page.evaluate(() => { const r = document.getElementById('stage3').getBoundingClientRect(); return [...document.querySelectorAll('#stage3 .l3')].filter(e => e.offsetWidth).filter(e => { const q = e.getBoundingClientRect(); return q.left < r.left - 1 || q.right > r.right + 1 || q.top < r.top - 1 || q.bottom > r.bottom + 1; }).map(e => e.textContent); });
  for (const L0 of ['m3zL1', 'm3zL2', 'm3yL1', 'm3yL2']) await page.evaluate(id => { const n = document.getElementById(id); n.value = 0; n.dispatchEvent(new Event('input', {bubbles: true})); }, L0);
  await page.click('#m3View button[data-v="plan"]'); await settle(page); let out = await inside(); ok(out.length === 0, 'plan with no beams: every label inside: ' + out.join(' | '));
  await page.selectOption('#m3Case', 'we71');
  for (const v of ['3d', 'elev', 'plan', 'sect']){ await page.click(`#m3View button[data-v="${v}"]`); await settle(page); out = await inside(); ok(out.length === 0, v + ': every label inside: ' + out.join(' | ')); }
  await page.click('#m3View button[data-v="3d"]'); await settle(page);
  group('no two labels overlap');
  for (const lay of [['dims'], ['dims', 'shape', 'bars']]){
    await page.evaluate(on => { document.querySelectorAll('#m3Lay button').forEach(b => { if (on.includes(b.dataset.v) !== (b.getAttribute('aria-pressed') === 'true')) b.click(); }); }, lay);
    for (const [c, br] of [['we71', 'braced'], ['fe72', 'unbraced'], ['nx1', 'braced'], ['nx1', 'unbraced']]){ await page.selectOption('#m3Case', c); await page.click(`#m3Brace button[data-v="${br}"]`);
      for (const A of ['z', 'y']){ await page.click(`#m3Axis button[data-v="${A}"]`);
        for (const v of ['3d', 'elev', 'sect']){ await page.click(`#m3View button[data-v="${v}"]`); await settle(page); const ov = await overlaps(page); ok(ov.length === 0, `${lay.join('+')} ${c} ${br} about ${A}, ${v}: ` + ov.join(' | ')); } } } }
  await page.selectOption('#m3Case', 'fe72'); await setv(page, {m3b: 1000, m3h: 1200, m3H: 3000});
  for (const v of ['3d', 'elev']){ await page.click(`#m3View button[data-v="${v}"]`); await settle(page); const ov = await overlaps(page); ok(ov.length === 0, `deep section with the zones apart, ${v}: ` + ov.join(' | ')); }
  group('round column, and links close-spaced all the way');
  await page.selectOption('#m3Case', 'we71'); await page.click('#m3Shape button[data-v="circ"]'); await setv(page, {m3h: 400}); await settle(page);
  const bx = await page.evaluate(() => v3.state().boxes.filter(b => b[3] - b[2] === 600 && b[5] - b[4] === 250 && Math.abs(b[3] - 6000) < 1e-6));
  ok(bx.length === 1 && Math.abs(bx[0][0] + Math.sqrt(200 * 200 - 125 * 125)) < 1e-6, 'a beam with no span on side 2 stops at the round face (x = −156.1): ' + JSON.stringify(bx.map(b => b[0].toFixed(1))));
  await page.click('#m3Shape button[data-v="rect"]'); await setv(page, {m3b: 1000, m3h: 1000, m3H: 3000, m3zh: 900, m3yh: 900}); await page.click('#m3View button[data-v="elev"]'); await settle(page);
  const U = await page.evaluate(() => ({labs: [...document.querySelectorAll('#stage3 .l3')].map(e => e.textContent).filter(t => /^H\d+-\d+/.test(t)), tbl: document.getElementById('m3Table').textContent, kv: document.getElementById('m3KV').textContent}));
  ok(!U.labs.some(t => /-400/.test(t)) && /whole clear height/.test(U.tbl) && /whole clear height/.test(U.kv), 'zones meet: no wide spacing is labelled, and the card and table say close spacing all the way: ' + U.labs.join(' | '));
  await page.selectOption('#m3Case', 'we71'); await page.evaluate(() => document.querySelectorAll('#m3Lay button').forEach(b => { if ((b.dataset.v === 'dims') !== (b.getAttribute('aria-pressed') === 'true')) b.click(); }));
  await page.click('#m3Axis button[data-v="z"]'); await page.click('#m3Brace button[data-v="braced"]'); await page.click('#m3View button[data-v="3d"]'); await settle(page);

  group('take the column of tab 1');
  await page.click('#tab-length'); await page.fill('#lH', '4200'); await page.click('#tab-3d'); await page.click('#m3From1'); await settle(page);
  ok(await page.evaluate(() => m3.H === 4200 && document.getElementById('m3HO').textContent === '4200 mm' && m3CaseK === 'own'), 'the storey height of tab 1 arrives in tab 7');

  group('tasks');
  await page.evaluate(() => localStorage.removeItem('seaa4333-lab-column')); await page.reload(); await ready(page); await settle(page);
  const done = () => page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('seaa4333-lab-column') || '{}')));
  ok((await done()).length === 0, 'nothing is ticked by opening the tab');
  await page.click('#m3View button[data-v="elev"]'); ok(!(await done()).includes('clear3d'), 'one elevation is not enough');
  await page.click('#m3Axis button[data-v="y"]'); ok((await done()).includes('clear3d'), 'the elevation about both axes ticks clear3d');
  await page.click('#m3Lay button[data-v="shape"]'); ok(!(await done()).includes('buckle3d'), 'the braced shape alone is not enough');
  await page.click('#m3Brace button[data-v="unbraced"]'); ok((await done()).includes('buckle3d'), 'braced then unbraced ticks buckle3d');
  ok(!(await done()).some(k => !['clear3d', 'buckle3d'].includes(k)), 'no task of another tab is ticked from tab 7: ' + (await done()).join(' '));

  group('full screen, alone');
  await page.click('#m3Full'); await settle(page);
  ok(await page.evaluate(() => document.fullscreenElement === document.getElementById('ws3') && document.getElementById('ws3').classList.contains('focus')), 'the workspace is full screen');
  const s1 = await page.evaluate(() => { const r = document.getElementById('stage3').getBoundingClientRect(); return [r.width, r.height, innerWidth, innerHeight]; }); ok(s1[1] > 0.8 * s1[3], 'the picture fills the height: ' + s1.join(' '));
  await page.click('#m3Ins'); await settle(page); const s2 = await page.evaluate(() => document.getElementById('stage3').getBoundingClientRect().width); ok(s2 > s1[0] + 200, 'hiding the inputs widens the picture');
  await page.keyboard.press('Escape'); await settle(page); ok(await page.evaluate(() => !document.fullscreenElement && !document.getElementById('ws3').classList.contains('focus')), 'Esc leaves full screen');

  ok(errs.length === 0, 'console free of errors: ' + errs.join(' ; '));
  await ctx.close();
}

async function looks(browser){
  group('1440 and 390 px, light and dark, EN and BM');
  for (const vp of [{ width: 1440, height: 900 }, { width: 390, height: 844 }, { width: 360, height: 800 }]) for (const theme of ['light', 'dark']) for (const lang of ['en', 'ms']){
    if (vp.width === 360 && theme === 'dark') continue;
    const id = `${vp.width}-${theme}-${lang}`, { ctx, page, errs } = await open(browser, { vp, prefs: { theme, lang }, touch: vp.width < 500 });
    await page.goto(LAB + '#3d'); await ready(page); await settle(page);
    ok(await inked(page) > 0.01, id + ': drawn');
    const o = await page.evaluate(() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, tab: document.querySelector('#tab-3d span:last-child').textContent, plan: document.querySelector('#m3View button[data-v="plan"]').textContent, shape: document.querySelector('#m3Lay button[data-v="shape"]').textContent, kv: document.getElementById('m3KV').textContent,
      out: [...document.querySelectorAll('#ws3 button, #ws3 input, #ws3 select')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1); }).length}));
    ok(o.sw <= o.cw + 1, id + ': no sideways scroll: ' + o.sw + ' in ' + o.cw); ok(o.out === 0, id + ': every control inside the window');
    ok(lang === 'ms' ? o.tab === 'Model 3D' && o.plan === 'Pelan' && o.shape === 'Bentuk buckled' && /Pada paksi z/.test(o.kv) : o.tab === '3D model' && o.plan === 'Plan' && o.shape === 'Buckled shape' && /About z/.test(o.kv), id + ': language of the tab: ' + [o.tab, o.plan, o.shape].join(', '));
    await page.click('#m3Lay button[data-v="shape"]'); await page.click('#m3Lay button[data-v="bars"]'); await settle(page);
    if (SHOTS) await page.screenshot({ path: `${SHOTS}/tab7-${id}.png`, fullPage: vp.width < 500 });
    for (const v of ['plan', 'sect', 'elev']){ await page.click(`#m3View button[data-v="${v}"]`); await settle(page);
      const out = await page.evaluate(() => { const r = document.getElementById('stage3').getBoundingClientRect(); return [...document.querySelectorAll('#stage3 .l3')].filter(e => e.offsetWidth).filter(e => { const q = e.getBoundingClientRect(); return q.left < r.left - 1 || q.right > r.right + 1 || q.top < r.top - 1 || q.bottom > r.bottom + 1; }).map(e => e.textContent); });
      ok(out.length === 0, `${id} ${v}: every label inside the picture: ` + out.join(' | '));
      const ov = await overlaps(page); ok(ov.length === 0, `${id} ${v}: no two labels overlap: ` + ov.join(' | ')); }
    for (const c of ['nx1', 'fe72']){ await page.selectOption('#m3Case', c); await page.click('#m3Shape button[data-v="circ"]'); await page.click('#m3View button[data-v="sect"]'); await settle(page);
      const ov = await overlaps(page); ok(ov.length === 0, `${id} ${c} circular section: no two labels overlap: ` + ov.join(' | ')); await page.click('#m3Shape button[data-v="rect"]'); }
    await page.selectOption('#m3Case', 'we71');
    await page.click('#m3View button[data-v="3d"]'); await settle(page);
    if (vp.width < 500 && vp.width > 380){   // two fingers: pinch
      const st = () => page.evaluate(() => v3.state().span), a = await st(), bx = await page.locator('#stage3').boundingBox(), cdp = await ctx.newCDPSession(page), X = bx.x + bx.width / 2, Y = bx.y + bx.height / 2;
      const tp = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p, i) => ({ x: p[0], y: p[1], id: i })) });
      await tp('touchStart', [[X - 30, Y], [X + 30, Y]]); await tp('touchMove', [[X - 60, Y], [X + 60, Y]]); await tp('touchMove', [[X - 90, Y], [X + 90, Y]]); await tp('touchEnd', []);
      const b = await st(); ok(b < a * 0.7, id + ': a pinch zooms in: ' + a.toFixed(0) + ' → ' + b.toFixed(0));
      const t0 = await page.evaluate(() => v3.state().th); await tp('touchStart', [[X, Y]]); await tp('touchMove', [[X + 40, Y]]); await tp('touchMove', [[X + 80, Y]]); await tp('touchEnd', []);
      ok(await page.evaluate(() => v3.state().th) !== t0, id + ': one finger turns the model'); }
    ok(errs.length === 0, id + ': console free of errors: ' + errs.join(' ; '));
    await ctx.close(); }
}

async function tablet(browser){
  group('tablet: full screen at 820 px, sticky picture with large text');
  let { ctx, page, errs } = await open(browser, { vp: { width: 820, height: 1180 }, touch: true });
  await page.goto(LAB + '#3d'); await ready(page); await page.click('#m3Full'); await settle(page);
  const T = await page.evaluate(() => { const s = document.getElementById('stage3').getBoundingClientRect(), c = document.getElementById('c3').getBoundingClientRect(); return {sw: s.width, cw: c.width, sh: s.height}; });
  ok(T.sw > 450 && T.sw > T.cw + 100, 'full screen at 820 px: the picture takes the wide column, the inputs the narrow one: ' + JSON.stringify(T));
  await ctx.close();
  ({ ctx, page, errs } = await open(browser, { vp: { width: 1024, height: 768 }, prefs: { font: 1.3 } }));
  await page.goto(LAB + '#3d'); await ready(page); await page.mouse.wheel(0, 900); await settle(page);
  const K = await page.evaluate(() => { const b = document.querySelector('#m3View button').getBoundingClientRect(), t = document.querySelector('.topbar').getBoundingClientRect(), hit = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return {btop: b.top, tbot: t.bottom, hit: !!(hit && hit.closest('#m3View'))}; });
  ok(K.btop >= K.tbot - 1 && K.hit, 'text at 130%, 1024 px: the view buttons stay below the top bar and can be pressed: ' + JSON.stringify(K));
  for (const [w, h, fs] of [[1024, 600, 1.3], [960, 600, 1.15], [1024, 640, 1.3], [1280, 720, 1]]){
    const o = await open(browser, { vp: { width: w, height: h }, prefs: { font: fs } }); await o.page.goto(LAB + '#3d'); await ready(o.page); await o.page.evaluate(() => { const w = document.getElementById('ws3'); window.scrollTo(0, w.getBoundingClientRect().top + scrollY + 250); }); await settle(o.page);   /* inside the stretch where the picture is stuck */
    const Hn = await o.page.evaluate(() => { const r = document.querySelector('.s3 .hint3').getBoundingClientRect(), s = document.getElementById('stage3').getBoundingClientRect(), b = document.querySelector('#m3View button').getBoundingClientRect(), t = document.querySelector('.topbar').getBoundingClientRect(); return {hb: r.bottom, ih: innerHeight, sh: s.height, ok: b.top >= t.bottom - 1}; });
    ok(Hn.hb <= Hn.ih + 1 && Hn.ok && Hn.sh >= 240, `${w}×${h} at ${fs * 100}%: the stuck picture, its toolbars and hint fit the window: ` + JSON.stringify(Hn)); await o.ctx.close(); }
  ok(errs.length === 0, 'tablet: console free of errors: ' + errs.join(' ; '));
  await ctx.close();
}

async function unit8(browser){
  group('Unit 8 page: task 7 on the bars and links of tab 7');
  const { ctx, page, errs } = await open(browser, { vp: { width: 1440, height: 900 } });
  const U8 = BASE + '/SEAA4333-RCD2/08-columns-2/index.html';
  await page.goto(U8 + '#start'); await page.waitForFunction(() => window.RZ && window.COURSE);
  await page.evaluate(() => { localStorage.removeItem('seaa4333-lab-column'); localStorage.removeItem('seaa4333-u8-v1'); }); await page.reload(); await page.waitForFunction(() => window.RZ && window.COURSE);
  const M = await page.evaluate(() => ({ms: COURSE.lab.milestones.map(m => m.id), box: (document.querySelector('#v-notes aside.try[data-tasks~="links3d"]') || {}).id, note: /max\(φ, 20 mm\)/.test(document.getElementById('n5').textContent)}));
  ok(M.ms.join(' ') === 'jig bal b8 we81 link s8 links3d', 'seven tasks, links3d last: ' + M.ms.join(' '));
  ok(M.box === 'try-n6', 'links3d sits in the box of Notes §6 (links): ' + M.box);
  ok(M.note, 'Notes §5 states the clear gap max(φ, 20 mm) of the Lab warning');
  await page.evaluate(() => RZ.show('notes')); const btn = page.locator('#try-n6 button[data-try="links3d"]'); await page.evaluate(() => { document.querySelector('#try-n6 details').open = true; }); await btn.scrollIntoViewIfNeeded(); await btn.click();
  await page.waitForFunction(() => { const f = document.getElementById('labframe'); try { return f.contentWindow.location.hash === '#3d' && f.contentWindow.eval('v3State') === 'ready'; } catch (e) { return false; } }, null, { timeout: 25000 });
  const fr = page.frameLocator('#labframe');
  await fr.locator('#m3Lay button[data-v="bars"]').click(); await fr.locator('#m3View button[data-v="elev"]').click();
  ok(!(await page.evaluate(() => (JSON.parse(localStorage.getItem('seaa4333-u8-v1') || '{}').lab || {}).links3d)), 'the elevation alone does not tick task 7');
  await fr.locator('#m3View button[data-v="sect"]').click(); await page.waitForTimeout(600);
  const T = await page.evaluate(() => JSON.parse(localStorage.getItem('seaa4333-u8-v1') || '{}').lab || {});
  ok(T.links3d && Object.keys(T).length === 1, 'the elevation and the section with bars on tick task 7, and nothing else: ' + JSON.stringify(T));
  ok(errs.length === 0, 'Unit 8: console free of errors: ' + errs.join(' ; '));
  await ctx.close();
}

async function inUnitPage(browser){
  for (const vp of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]){
    const tag = vp.width + ' px', { ctx, page, errs } = await open(browser, { vp, touch: vp.width < 500 });
    group('Unit 7 page, ' + tag);
    await page.goto(PAGE + '#start'); await page.waitForFunction(() => window.RZ && window.COURSE);
    await page.evaluate(() => { localStorage.removeItem('seaa4333-lab-column'); localStorage.removeItem('seaa4333-u7-v1'); }); await page.reload(); await page.waitForFunction(() => window.RZ && window.COURSE);
    const M = await page.evaluate(() => ({ms: COURSE.lab.milestones.map(m => m.id), cards: [...document.querySelectorAll('#v-lab .tk[data-ms]')].map(t => t.getAttribute('data-ms')), boxes: [...document.querySelectorAll('#v-notes aside.try')].map(b => [b.id, b.getAttribute('data-tasks')])}));
    ok(M.ms.join(' ') === 'we71 floor sway curv race s7 clear3d buckle3d kcount kaxis' && M.cards.join(' ') === M.ms.join(' '), 'ten tasks in the manifest and the Explorer (tasks 9 and 10 on tab 8, 8 Dec 2026): ' + M.ms.join(' '));
    const placed = M.boxes.flatMap(b => b[1].split(/\s+/)).sort().join(' '); ok(placed === [...M.ms].sort().join(' '), 'every task sits in exactly one box of the notes: ' + JSON.stringify(M.boxes));
    for (const [id, box] of [['buckle3d', 'try-n3'], ['clear3d', 'try-n4']]){
      await page.evaluate(b => RZ.goTo('notes', b), box); await page.waitForTimeout(300);   /* the Notes show one section at a time (sub-tabs, 14 Dec 2026): go to the box, as a link does */
      const btn = page.locator(`#${box} button[data-try="${id}"]`);
      ok(await btn.count() === 1, `${box} holds the button of ${id}`); await page.evaluate(b => { document.querySelector('#' + b + ' details').open = true; }, box); await btn.scrollIntoViewIfNeeded(); await btn.click();   /* a box that lists several tasks is folded (9 Dec 2026) */
      await page.waitForFunction(() => { const f = document.getElementById('labframe'); try { return f.contentWindow.location.hash === '#3d' && f.contentWindow.eval('v3State') === 'ready'; /* v3State is a let, not a property of the window */ } catch (e) { return false; } }, null, { timeout: 25000 });
      ok(await page.evaluate(() => RZ.current() === 'lab' || !document.getElementById('v-lab').hidden), id + ': the Explorer opens'); ok(await page.frameLocator('#labframe').locator('#panel-3d').isVisible(), id + ': on tab 7');
      await page.waitForTimeout(400); const back = page.locator(vp.width < 700 ? '.labbar button' : '#v-lab .tryback button'); ok(await back.isVisible(), id + ': the bar back to the notes is shown');   /* on a phone the Explorer is a full-screen layer with its bar at the bottom (9 Dec 2026) */ await back.click(); await page.waitForTimeout(1600);
      ok(await page.evaluate(b => !document.getElementById('v-notes').hidden && (() => { const r = document.getElementById(b).getBoundingClientRect(); return r.top > -5 && r.top < innerHeight; })(), box), id + ': back at its box in the notes'); }
    await page.evaluate(() => RZ.show('lab')); const fr = page.frameLocator('#labframe');
    if (vp.width < 700) await page.click('.labopen'); else await page.locator('#labframe').scrollIntoViewIfNeeded();
    await fr.locator('#m3View button[data-v="elev"]').click(); await fr.locator('#m3Axis button[data-v="y"]').click(); await fr.locator('#m3Lay button[data-v="shape"]').click(); await fr.locator('#m3Brace button[data-v="unbraced"]').click(); await page.waitForTimeout(600);
    if (vp.width < 700){ await page.click('.labbar button'); await page.waitForTimeout(700); }
    const T = await page.evaluate(() => ({cards: ['clear3d', 'buckle3d'].map(i => { const c = document.querySelector(`#v-lab .tk[data-ms="${i}"]`); return /done|ok/.test(c.className) || getComputedStyle(c.querySelector('.tkok')).visibility !== 'hidden' && getComputedStyle(c.querySelector('.tkok')).opacity !== '0' && getComputedStyle(c.querySelector('.tkok')).display !== 'none'; }), st: JSON.parse(localStorage.getItem('seaa4333-u7-v1') || '{}').lab || {}, badge: (document.querySelector('[data-view-tab="lab"] .badge, #t-lab .badge, #t-lab') || {}).textContent}));
    ok(T.st.clear3d && T.st.buckle3d, 'both tasks reach the page\'s progress: ' + JSON.stringify(T.st)); ok(/2\s*\/\s*10/.test(T.badge || ''), 'the Explorer badge reads 2/10: ' + T.badge);
    if (SHOTS){ await page.waitForTimeout(500); await page.screenshot({ path: `${SHOTS}/unit7-explorer-${vp.width}.png` }); }

    if (vp.width > 500){
      group('full screen inside the Unit page, with the annotation toolbar');
      const before = await page.evaluate(() => { const f = document.getElementById('labframe'); return [f.getAttribute('style'), f.parentElement.getAttribute('style'), f.getBoundingClientRect().height]; });
      await fr.locator('#m3Full').click(); await page.waitForTimeout(900);
      const F = await page.evaluate(() => { const f = document.getElementById('labframe'), fs = document.fullscreenElement, pen = document.querySelector('[class*="rza"], #rzannot, .rz-annot') ; const r = f.getBoundingClientRect();
        return {isBox: fs === f.parentElement, h: r.height, w: r.width, ih: innerHeight, iw: innerWidth, focus: f.contentDocument.getElementById('ws3').classList.contains('focus'), stage: f.contentDocument.getElementById('stage3').getBoundingClientRect().height, tools: fs ? [...fs.children].filter(n => n !== f && n.tagName !== 'P').length : 0}; });
      ok(F.isBox, 'the box of the Lab\'s frame is the full-screen element'); ok(F.h >= F.ih - 2 && F.w >= F.iw - 2, 'the frame fills the screen: ' + JSON.stringify(F)); ok(F.focus && F.stage > 0.75 * F.ih, 'the picture fills the frame');
      ok(F.tools >= 1, 'the annotation toolbar came along into full screen');
      if (SHOTS) await page.screenshot({ path: `${SHOTS}/unit7-fullscreen.png` });
      await fr.locator('#m3Full').click(); await page.waitForTimeout(700);
      const after = await page.evaluate(() => { const f = document.getElementById('labframe'); return [f.getAttribute('style'), f.parentElement.getAttribute('style'), f.getBoundingClientRect().height, !!document.fullscreenElement, f.contentDocument.getElementById('ws3').classList.contains('focus')]; });
      ok((after[0] || '') === (before[0] || '') && (after[1] || '') === (before[1] || '') && Math.abs(after[2] - before[2]) < 1 && !after[3] && !after[4], 'leaving full screen puts the frame back as it was: ' + JSON.stringify([before, after]));
      await fr.locator('#m3Full').click(); await page.waitForTimeout(700); await page.keyboard.press('Escape'); await page.waitForTimeout(700);
      const esc = await page.evaluate(() => { const f = document.getElementById('labframe'); return [f.getAttribute('style'), !!document.fullscreenElement, f.contentDocument.getElementById('ws3').classList.contains('focus')]; });
      ok((esc[0] || '') === (before[0] || '') && !esc[1] && !esc[2], 'Esc does the same: ' + JSON.stringify(esc)); }
    ok(errs.length === 0, tag + ': console free of errors: ' + errs.join(' ; '));
    await ctx.close(); }
}

(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  try { await labAlone(browser); await looks(browser); await tablet(browser); await inUnitPage(browser); await unit8(browser); }
  catch (e) { fails++; console.log('   FAIL the test stopped: ' + (e && e.stack || e)); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`);
  process.exit(fails ? 1 : 0);
})();
