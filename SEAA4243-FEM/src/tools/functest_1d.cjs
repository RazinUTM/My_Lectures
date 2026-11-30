#!/usr/bin/env node
// SPDX-License-Identifier: MIT
/* Functional test of a 1D part page (Bar Element Parts 1 and 2), in Node because Python's Playwright is not
   installed everywhere. Serves the course folder itself, opens the page and checks: no page errors; every tab
   opens; every equation and figure is drawn; recall and quick checks answer; every Part B exercise accepts the
   answer of its own solution and rejects a wrong one; the Part A and C questions answer; every "Try it yourself"
   button opens the Explorer and its back bar returns; the slides load and page; the Explorer records a milestone;
   progress survives a reload. With --shots <dir> it also saves screenshots at 1440 px and 390 px.

   NODE_PATH=$(npm root -g) node SEAA4243-FEM/src/tools/functest_1d.cjs 1d-01-bar-1 [--shots <dir>] [--ms '#b-we11=we11'] */
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const SITE = path.resolve(__dirname, '..', '..');
let args = process.argv.slice(2); const slug = args[0] || '1d-01-bar-1';
const shots = args.indexOf('--shots') >= 0 ? path.resolve(args[args.indexOf('--shots') + 1]) : null;
// --ms '<button selector in the Explorer>=<milestone id>': press the button, expect the task card to tick (repeatable)
const MS = []; args.forEach((a, i) => { if (a === '--ms') { const v = args[i + 1], k = v.lastIndexOf('='); MS.push([v.slice(0, k), v.slice(k + 1)]); } });
if (!MS.length && slug === '1d-01-bar-1') MS.push(['#b-we11', 'we11']);
if (!MS.length && slug === '1d-02-bar-2') MS.push(['#b-we21', 'we21']);
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.txt': 'text/plain', '.py': 'text/plain'};
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0].split('#')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p); if (!f.startsWith(SITE)) { r.writeHead(403); return r.end(); }
  fs.readFile(f, (e, d) => { if (e){ r.writeHead(404); return r.end(); } r.writeHead(200, {'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream'}); r.end(d); });
});
const fails = []; let npass = 0;
function check(cond, msg){ if (cond) { npass++; console.log('PASS ' + msg); } else { fails.push(msg); console.log('FAIL ' + msg); } }

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const url = `http://127.0.0.1:${srv.address().port}/${slug}/index.html`;
  const b = await chromium.launch(); const ctx = await b.newContext({viewport: {width: 1440, height: 950}}); const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  await pg.route(/^https:\/\/(fonts\.googleapis|fonts\.gstatic|rz-tutor)/, r => r.fulfill({status: 200, contentType: 'text/css', body: ''}));
  await pg.goto(url); await pg.waitForTimeout(700);
  const C = await pg.evaluate(() => window.COURSE);
  check(!!C && !!C.lab && !!C.lab.id, 'COURSE manifest present, lab = ' + (C && C.lab && C.lab.id));
  // every equation and figure is an inline svg with size
  const bad = await pg.evaluate(() => Array.from(document.querySelectorAll('.eqwrap svg, figure .paper svg')).filter(s => !(s.getAttribute('width') > 0)).length);
  check(bad === 0, 'every equation and figure svg has a size');
  // recall
  for (const q of await pg.$$eval('.qc[data-qc^="r"]', a => a.map(e => [e.dataset.qc, e.dataset.ans]))) {
    await pg.click(`.qc[data-qc="${q[0]}"] .opt[data-k="${q[1]}"]`);
    check(await pg.getAttribute(`.qc[data-qc="${q[0]}"] .opt[data-k="${q[1]}"]`, 'data-state') === 'right', `recall ${q[0]} right answer accepted`);
  }
  // notes: quick checks, mark read
  await pg.click('.tab[data-view="notes"]'); await pg.waitForTimeout(200);
  for (const q of await pg.$$eval('.qc[data-qc^="q"]', a => a.map(e => [e.dataset.qc, e.dataset.ans]))) {
    await pg.click(`.qc[data-qc="${q[0]}"] .opt[data-k="${q[1]}"]`);
    check(await pg.getAttribute(`.qc[data-qc="${q[0]}"] .opt[data-k="${q[1]}"]`, 'data-state') === 'right', `quick check ${q[0]}`);
  }
  const nsec = C.notes.length;
  for (const sid of C.notes) await pg.check(`#${sid} .readck input`);
  check((await pg.innerText('[data-bd="notes"]')) === `${nsec}/${nsec}`, `notes badge ${nsec}/${nsec}`);
  if (shots) { await pg.goto(url + '#notes-n4'); await pg.waitForTimeout(500); await pg.screenshot({path: path.join(shots, `${slug}-notes.png`)}); }
  // try-it boxes
  const tries = await pg.$$eval('aside.try', a => a.map(e => e.id));
  for (const id of tries) {
    await pg.goto(url + '#notes-' + id); await pg.waitForTimeout(300);
    const btn = await pg.$(`#${id} button, #${id} a`);
    check(!!btn, `try box ${id} has a button`); if (!btn) continue;
    await btn.click(); await pg.waitForTimeout(400);
    check((await pg.getAttribute('.tab[data-view="lab"]', 'aria-selected')) === 'true', `try box ${id} opens the Explorer`);
    const back = await pg.$('.tryback button, .tryback a');
    if (back) { await back.click(); await pg.waitForTimeout(400); check((await pg.getAttribute('.tab[data-view="notes"]', 'aria-selected')) === 'true', `back bar returns from ${id}`); }
    else check(false, `back bar shown for ${id}`);
  }
  // exercises
  await pg.goto(url + '#exercises'); await pg.waitForTimeout(400);
  for (const q of await pg.$$eval('.q[data-q]', a => a.map(e => [e.dataset.q, e.dataset.ans]))) {
    await pg.click(`.q[data-q="${q[0]}"] [data-k="${q[1]}"]`);
    check((await pg.getAttribute(`.q[data-q="${q[0]}"]`, 'data-done')) === 'ok', `question ${q[0]} right answer accepted`);
  }
  const exids = await pg.$$eval('article.qx', a => a.map(e => e.dataset.ex));
  for (const id of exids) {
    // wrong answers first
    const flds = await pg.$$(`article.qx[data-ex="${id}"] input.ans`);
    for (const f of flds) await f.fill('12345.678');
    await pg.click(`article.qx[data-ex="${id}"] .qbar .btn:not(.ghost)`);
    check((await pg.getAttribute(`article.qx[data-ex="${id}"] .resline`, 'data-ok')) === 'false', `${id}: wrong numbers rejected`);
    // the answers of the spec, evaluated in the page with the same parameters
    const ans = await pg.evaluate((id) => { const s = EX.specs[id], st = JSON.parse(localStorage.getItem(COURSE.key)); let t = st.ex.seed[id] >>> 0;
      const rng = () => { t += 0x6D2B79F5; let r = Math.imul(t ^ (t >>> 15), 1 | t); r ^= r + Math.imul(r ^ (r >>> 7), 61 | r); return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };
      const P = s.gen(rng); return s.fields.map(f => f.fn(P)); }, id);
    for (let i = 0; i < flds.length; i++) await flds[i].fill(String(ans[i]));
    await pg.click(`article.qx[data-ex="${id}"] .qbar .btn:not(.ghost)`);
    check((await pg.getAttribute(`article.qx[data-ex="${id}"] .resline`, 'data-ok')) === 'true', `${id}: right numbers accepted (${ans.map(v => +v.toPrecision(4)).join(', ')})`);
    // hints and solution render
    const hb = await pg.$(`article.qx[data-ex="${id}"] .qbar .btn.ghost`); await hb.click();
    check((await pg.$$(`article.qx[data-ex="${id}"] .hintbox`)).length === 1, `${id}: first hint shown`);
  }
  if (shots) await pg.screenshot({path: path.join(shots, `${slug}-exercises.png`)});
  // examples
  await pg.goto(url + '#examples'); await pg.waitForTimeout(300);
  for (const x of C.examples) await pg.check(`#${x} .readck input`);
  check((await pg.innerText('[data-bd="examples"]')) === `${C.examples.length}/${C.examples.length}`, 'examples badge full');
  if (shots) { await pg.screenshot({path: path.join(shots, `${slug}-examples.png`), fullPage: false}); }
  // slides
  await pg.goto(url + '#slides'); await pg.waitForTimeout(1500);
  const ns = await pg.evaluate(() => document.querySelectorAll('#svcv .sl').length);
  check(ns === C.slides, `slides loaded: ${ns}/${C.slides}`);
  if (shots) {
    for (const k of (process.env.ALLSLIDES ? Array.from({length: ns}, (_, i) => i + 1) : [1, 6, 11, 13, 20, 26, 28])) { if (k > ns) continue; await pg.goto(url + '#slides-' + k); await pg.waitForTimeout(450); await (await pg.$('#svstage')).screenshot({path: path.join(shots, `${slug}-slide${k}.png`)}); }
  }
  if (await pg.isEnabled('#svfirst')) await pg.click('#svfirst'); await pg.waitForTimeout(200); await pg.click('#svnext'); await pg.waitForTimeout(200);
  check((await pg.innerText('#svcount')).startsWith('2 /'), 'slide viewer pages forward');
  // explorer milestone through the iframe
  await pg.goto('about:blank'); await pg.goto(url + '#lab'); await pg.waitForTimeout(1500);   // a fresh load: the Explorer opens on its first tab
  const fr = pg.frames().find(f => f.url().includes(`labs/${C.lab.id}.html`));
  check(!!fr, `Explorer iframe loaded (labs/${C.lab.id}.html)`);
  if (fr) {
    const ferrs = await fr.evaluate(() => (window.__errs || []).length).catch(() => 0);
    for (const [btn, ms] of MS) {
      try { await fr.click(btn, {timeout: 8000}); } catch (e) { check(false, `Explorer button ${btn} could not be clicked`); continue; }
      await pg.waitForTimeout(600);
      check(await pg.evaluate(ms => !!document.querySelector(`.tk[data-ms="${ms}"]`) && document.querySelector(`.tk[data-ms="${ms}"]`).classList.contains('done'), ms), `Explorer milestone ${ms} (${btn}) ticks its task card`);
    }
    if (!MS.length) console.log('NOTE no --ms given: the Explorer milestone was not exercised');
  }
  if (shots) await pg.screenshot({path: path.join(shots, `${slug}-lab.png`)});
  // reload keeps progress
  await pg.reload(); await pg.waitForTimeout(600);
  check((await pg.innerText('[data-bd="notes"]')) === `${nsec}/${nsec}`, 'progress survives a reload');
  // the start page and a phone width
  if (shots) {
    await pg.goto(url + '#start'); await pg.waitForTimeout(400); await pg.screenshot({path: path.join(shots, `${slug}-start.png`)});
    await pg.setViewportSize({width: 390, height: 844}); await pg.goto(url + '#notes-n2'); await pg.waitForTimeout(500); await pg.screenshot({path: path.join(shots, `${slug}-phone.png`)});
  }
  check(errs.length === 0, 'no page errors' + (errs.length ? ': ' + errs.join(' | ') : ''));
  await b.close(); srv.close();
  console.log(`\n${slug}: ${npass} passed, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
})();
