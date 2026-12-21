#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of tab 8 of the Column Lab, "k and l0" (labs/column.html), and of its two tasks in the
   Unit 7 page (tasks 9 kcount and 10 kaxis, both in the "Try it yourself" box of Notes §4).

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_kl.cjs http://localhost:8765 [folder for screenshots]
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks, and against what:
   - the numbers of tab 8 against the worked line of Notes §4 (course notes Example 1 about z: k = 0.1437,
     l0 = 2795 mm) and against tab 1 (axisCalc) for the three cases and for one, two and no beams;
   - that a slider or a count changes only the axis it belongs to, and that "was" shows the value before;
   - the two milestones, and that nothing of another tab is ticked from tab 8;
   - the plan's labels do not overlap; no page errors at 1440 and 390 px, light and dark, EN and BM;
   - in the Unit page: ten tasks, the box of §4 opens tab 8 (and the tab is in view in the Lab's tab bar),
     the tasks tick there and reach the page's progress. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '';
const LAB = BASE + '/SEAA4333-RCD2/labs/column.html', PAGE = BASE + '/SEAA4333-RCD2/07-columns-1/index.html';
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const near = (a, b, tol, what) => ok(Math.abs(a - b) <= tol, `${what}: ${a} against ${b}`);
const group = name => console.log('· ' + name);
async function open(browser, opt = {}){
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  if (opt.prefs) await ctx.addInitScript(p => { try { localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs);
  const page = await ctx.newPage(), errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource: net::ERR_/.test(m.text())) errs.push(m.text()); });
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  page.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)\.com|workers\.dev/.test(r.url())) errs.push('request failed: ' + r.url()); });
  return { ctx, page, errs };
}
const state = page => page.evaluate(() => { const R = k8Calc(); return {z: {k2: R.z.k2, l0: R.z.l0, l: R.z.l}, y: {k2: R.y.k2, l0: R.y.l0, l: R.y.l}}; });
const done = page => page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('seaa4333-lab-column') || '{}')));
async function slide(page, id, v){ await page.evaluate(([id, v]) => { const n = document.getElementById(id); n.value = v; n.dispatchEvent(new Event('input', {bubbles: true})); }, [id, v]); }
const planOverlaps = page => page.evaluate(() => { const L = [...document.querySelectorAll('#kPlan text')].map(t => [t.textContent, t.getBoundingClientRect()]), o = [];
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++){ const a = L[i][1], b = L[j][1]; if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) o.push(L[i][0] + ' / ' + L[j][0]); }
  return o; });

async function labAlone(browser){
  const { ctx, page, errs } = await open(browser);
  await page.goto(LAB + '#kl'); await page.waitForTimeout(600);
  await page.evaluate(() => localStorage.removeItem('seaa4333-lab-column'));

  group('numbers: the worked line of Notes §4 and tab 1');
  let S = await state(page);
  near(+S.z.k2.toFixed(4), 0.1437, 0.0001, 'Example 1 about z, k'); near(Math.round(S.z.l0), 2795, 1, 'Example 1 about z, l0'); near(S.z.l, 4500, 0, 'Example 1 about z, l');
  ok(await page.evaluate(() => /2795/.test(document.getElementById('kCards').textContent) && /0\.144/.test(document.getElementById('kCards').textContent)), 'the card about z shows 0.144 and 2795');
  const same = await page.evaluate(() => ['nx1', 'we71', 'fe72'].every(k => { k8FromCase(k); const R = k8Calc(); return ['z', 'y'].every(ax => { const t = axisCalc(CASES[k].v, ax); return ['l', 'k1', 'k2', 'l0'].every(q => R[ax][q] === t[q]); }); }));
  ok(same, 'tab 8 gives the same l, k1, k2 and l0 as tab 1 for the three cases');
  await page.click('#kCase button[data-v="nx1"]'); await page.waitForTimeout(150);

  group('beams: two, one, none; each axis on its own');
  S = await state(page);
  await page.click('#kzn button[data-v="1"]'); let T = await state(page);
  near(+T.z.k2.toFixed(4), 0.2515, 0.0001, 'one beam (6 m) about z, k = 2.183/(2 × 4.340)'); near(Math.round(T.z.l0), 3057, 1, 'one beam about z, l0');
  ok(T.y.k2 === S.y.k2 && T.y.l0 === S.y.l0, 'the beams about z leave the values about y unchanged');
  ok(await page.evaluate(() => /was 0\.144/.test(document.getElementById('kCards').textContent)), 'the card shows the value before the change');
  ok((await done(page)).includes('kcount'), 'two beams to one ticks kcount');
  await page.click('#kzn button[data-v="0"]'); T = await state(page);
  ok(T.z.k2 === Infinity && T.z.l === 5000 && Math.round(T.z.l0) === 5000, 'no beam about z: k = ∞, l = H, braced l0 = l: ' + JSON.stringify(T.z));
  ok(await page.evaluate(() => document.getElementById('kzb').hidden && document.getElementById('kzL2').hidden), 'with no beam, the beam sliders about z are hidden');
  ok(!(await done(page)).includes('kaxis'), 'a change about z does not tick kaxis');
  const yb = await state(page); await slide(page, 'kyh', 700); T = await state(page);
  ok(T.y.k2 === 0.1 && T.y.l === 4300 && T.y.l0 < yb.y.l0, 'deeper beams about y: k stays at 0.1, l and l0 fall: ' + JSON.stringify(T.y));
  ok(T.z.l0 === yb.z.l0, 'the beams about y leave l0 about z unchanged');
  ok((await done(page)).includes('kaxis'), 'a change about y that moves l0 about y ticks kaxis');
  ok((await done(page)).every(k => ['kcount', 'kaxis'].includes(k)), 'no task of another tab is ticked from tab 8: ' + (await done(page)).join(' '));

  group('bracing and ends');
  await page.click('#kCase button[data-v="fe72"]'); S = await state(page);
  ok(S.z.l0 / S.z.l > 1.2, 'FE 7.2 is unbraced: l0 > 1.2 l');
  await page.click('#kBrace button[data-v="unbraced"]'); await page.click('#kBase button[data-v="pinned"]'); await page.click('#kzn button[data-v="0"]');
  T = await state(page); ok(T.z.l0 === Infinity, 'unbraced, pinned base and no beam: a mechanism');
  ok(await page.evaluate(() => /mechanism/.test(document.getElementById('kCards').textContent)), 'the card says so');
  ok(await page.evaluate(() => /off the chart/.test(document.getElementById('kChart').textContent)), 'the chart says the point is off it');

  for (const [vp, prefs] of [[{width: 1440, height: 900}, {lang: 'en', theme: 'light'}], [{width: 1440, height: 900}, {lang: 'ms', theme: 'dark'}], [{width: 390, height: 844}, {lang: 'en', theme: 'dark'}], [{width: 390, height: 844}, {lang: 'ms', theme: 'light'}]]){
    group(`${vp.width} px, ${prefs.lang}, ${prefs.theme}`);
    const o = await open(browser, {vp, prefs}); await o.page.goto(LAB + '#kl'); await o.page.waitForTimeout(600);
    for (const k of ['nx1', 'we71', 'fe72']){ await o.page.click(`#kCase button[data-v="${k}"]`); await o.page.waitForTimeout(100); const ov = await planOverlaps(o.page); ok(!ov.length, `${k}: no labels overlap in the plan: ${ov.join('; ')}`); }
    ok(await o.page.evaluate(() => { const t = document.getElementById('tab-kl'), b = document.querySelector('.tabs'); const r = t.getBoundingClientRect(), R = b.getBoundingClientRect(); return r.left >= R.left - 1 && r.right <= R.right + 1; }), 'tab 8 is in view in the tab bar');
    ok(await o.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll of the page');
    if (vp.width < 900){ await o.page.evaluate(() => scrollTo(0, document.getElementById('kyL1').getBoundingClientRect().top + scrollY - 300)); await o.page.waitForTimeout(200);
      ok(await o.page.evaluate(() => { const r = document.getElementById('kStrip').getBoundingClientRect(); return r.top >= -1 && r.top < 120 && r.height > 20; }), 'phone: the strip with k and l0 stays at the top while the sliders scroll'); }
    if (SHOTS) await o.page.screenshot({ path: `${SHOTS}/tab8-${vp.width}-${prefs.lang}-${prefs.theme}.png`, fullPage: true });
    ok(!o.errs.length, 'no errors: ' + o.errs.join(' | ')); await o.ctx.close();
  }
  ok(!errs.length, 'no errors in the Lab: ' + errs.join(' | '));
  await ctx.close();
}

async function unitPage(browser, vp){
  group('Unit 7 page, ' + vp.width + ' px');
  const { ctx, page, errs } = await open(browser, {vp});
  await page.goto(PAGE + '#start'); await page.waitForFunction(() => window.RZ && window.COURSE);
  await page.evaluate(() => { localStorage.removeItem('seaa4333-lab-column'); localStorage.removeItem('seaa4333-u7-v1'); }); await page.reload(); await page.waitForFunction(() => window.RZ && window.COURSE);
  const M = await page.evaluate(() => ({ms: COURSE.lab.milestones.map(m => m.id), box: document.getElementById('try-n4') && document.getElementById('try-n4').getAttribute('data-tasks')}));
  ok(M.ms.length === 10 && M.ms.slice(-2).join(' ') === 'kcount kaxis', 'ten tasks, 9 and 10 on tab 8: ' + M.ms.join(' '));
  ok(M.box === 'floor sway clear3d kcount kaxis', 'both tasks in the box of Notes §4: ' + M.box);
  await page.evaluate(() => RZ.goTo('notes', 'try-n4')); await page.waitForTimeout(300);   /* the Notes show one section at a time (sub-tabs, 14 Dec 2026): go to the box, as a link does */
  const btn = page.locator('#try-n4 button[data-try="kcount"]');
  ok(await btn.count() === 1, 'the box holds the button of kcount'); await page.evaluate(() => { document.querySelector('#try-n4 details').open = true; }); await btn.scrollIntoViewIfNeeded(); await btn.click();   /* the box is folded when it lists several tasks (9 Dec 2026) */
  await page.waitForFunction(() => { const f = document.getElementById('labframe'); try { return f.contentWindow.location.hash === '#kl'; } catch (e) { return false; } }, null, { timeout: 15000 });
  const fr = page.frameLocator('#labframe');
  ok(await fr.locator('#panel-kl').isVisible(), 'the Explorer opens on tab 8');
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => { const d = document.getElementById('labframe').contentDocument, t = d.getElementById('tab-kl'), b = d.querySelector('.tabs'); const r = t.getBoundingClientRect(), R = b.getBoundingClientRect(); return r.left >= R.left - 1 && r.right <= R.right + 1; }), 'tab 8 is scrolled into view in the Lab\'s tab bar');
  await fr.locator('#kzn button[data-v="1"]').click(); await fr.locator('#kyn button[data-v="1"]').click(); await page.waitForTimeout(700);
  const st = await page.evaluate(() => (JSON.parse(localStorage.getItem('seaa4333-u7-v1') || '{}').lab || {}));
  ok(st.kcount && st.kaxis, 'both tasks reach the page\'s progress: ' + JSON.stringify(st));
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/unit7-tab8-${vp.width}.png` });
  ok(!errs.length, 'no errors in the page: ' + errs.join(' | '));
  await ctx.close();
}

(async () => {
  const browser = await chromium.launch();
  try { await labAlone(browser); await unitPage(browser, {width: 1440, height: 900}); await unitPage(browser, {width: 390, height: 844}); }
  catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
