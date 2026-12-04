#!/usr/bin/env node
// SPDX-License-Identifier: MIT
/* Functional test of the layered Explorers (1 Foundation, 2 Derivation, 3 Beyond the text; src/EXPLORER_PLAN.md).

   Each Explorer on its own, at 1280 px and 390 px, in English and in Malay: no page or console errors, no sideways
   scroll, every canvas drawn, every tab opens, every bilingual string has its Malay, the BM/EN button works and is
   remembered, every task has a "Check answer", the Explorer's own numbers agree with src/mj/labs/ref/layers_ref.json
   (written by ref/layers_ref.py), and every task ticks when its state is reached.

   Then inside the part pages: the shelf lists the core Explorer and the three layers; a card loads its Explorer into
   the frame and back; a task done there shows on the card and leaves the progress bar alone; every "Explore further"
   box of the notes opens its Explorer and its back bar returns; "Try it yourself" still opens the core Explorer; the
   page's language reaches the Explorer.

   Then the course home: it lists every optional Explorer, each card opens a built Explorer and shows the tasks done.

   NODE_PATH=$(npm root -g) node SEAA4243-FEM/src/tools/functest_layers.cjs [--shots <dir>] [--only <lab id>] [--page <part slug>] */
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const SITE = path.resolve(__dirname, '..', '..');
const args = process.argv.slice(2);
const shots = args.indexOf('--shots') >= 0 ? path.resolve(args[args.indexOf('--shots') + 1]) : null;
const only = args.indexOf('--only') >= 0 ? args[args.indexOf('--only') + 1] : null;
const onePage = args.indexOf('--page') >= 0 ? args[args.indexOf('--page') + 1] : null;   /* one part page and its Explorers */
if (shots) fs.mkdirSync(shots, { recursive: true });
const REF = JSON.parse(fs.readFileSync(path.join(SITE, 'src/mj/labs/ref/layers_ref.json'), 'utf8'));

/* hook: the Explorer's read-only test object; tabs: its tab ids (none: a single view);
   recipe: for each task, the states (hook.set) that the student would reach by hand, in order;
   a step that is only { tab } follows the Explorer's own tab link */
const LABS = {};   /* functest_layers_<week>.json, one file per week: { lab id: { page, hook, tabs, recipe } } */
for (const f of fs.readdirSync(__dirname).filter(f => /^functest_layers_.*\.json$/.test(f)).sort()) Object.assign(LABS, JSON.parse(fs.readFileSync(path.join(__dirname, f), 'utf8')));
const PAGES = {};   /* part page → its optional Explorers, in the order of the file (layer 1, 2, 3) */
for (const id of Object.keys(LABS)) (PAGES[LABS[id].page] = PAGES[LABS[id].page] || []).push(id);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.txt': 'text/plain', '.py': 'text/plain' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0].split('#')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p); if (!f.startsWith(SITE)) { r.writeHead(403); return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
});
const fails = []; let npass = 0;
function check(cond, msg) { if (cond) { npass++; console.log('PASS ' + msg); } else { fails.push(msg); console.log('FAIL ' + msg); } }
const close = (a, b) => Math.abs(a - b) <= 1e-12 + 1e-6 * Math.max(Math.abs(a), Math.abs(b));

async function newPage(b, width, lang, errs) {
  const ctx = await b.newContext({ viewport: { width, height: 900 }, deviceScaleFactor: 1, hasTouch: width < 500 });
  const pg = await ctx.newPage();
  pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  await pg.route(/^https:\/\/(fonts\.googleapis|fonts\.gstatic|rz-tutor)/, r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
  if (lang) await pg.addInitScript(l => { try { if (!localStorage.getItem('seaa4243-prefs')) localStorage.setItem('seaa4243-prefs', JSON.stringify({ lang: l })); } catch (e) {} }, lang);
  return { ctx, pg };
}
/* every canvas has a size and something drawn on it */
const canvasesDrawn = pg => pg.evaluate(() => Array.from(document.querySelectorAll('canvas')).filter(c => c.offsetParent !== null).map(c => {
  if (!(c.width > 0 && c.height > 0)) return false; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4 * 97) if (d[i]) return true; return false; }));

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}`;
  const b = await chromium.launch();

  /* ---- 1. each Explorer on its own ---- */
  for (const id of Object.keys(LABS)) {
    if (only && id !== only) continue;
    if (onePage && LABS[id].page !== onePage) continue;
    const L = LABS[id], tabs = L.tabs && L.tabs.length ? L.tabs : [''];
    for (const width of [1280, 390]) for (const lang of ['en', 'ms']) {
      const errs = [], { ctx, pg } = await newPage(b, width, lang, errs), tag = `${id} ${width}px ${lang}`;
      for (const t of tabs) {
        await pg.goto(`${base}/labs/${id}.html${t ? '#' + t : ''}`); await pg.waitForTimeout(350);
        const ov = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
        check(ov <= 1, `${tag}${t ? ' #' + t : ''}: no sideways scroll` + (ov > 1 ? ` (${ov}px)` : ''));
        const cv = await canvasesDrawn(pg);
        check(cv.length > 0 && cv.every(Boolean), `${tag}${t ? ' #' + t : ''}: ${cv.length} canvas(es) drawn`);
        if (shots && (lang === 'en' || width === 390)) await pg.screenshot({ path: path.join(shots, `${id}${t ? '-' + t : ''}-${width}-${lang}.png`), fullPage: true });
      }
      check((await pg.getAttribute('html', 'data-lang')) === lang, `${tag}: language follows the course preference`);
      if (lang === 'ms') {
        const st = await pg.evaluate(() => { const a = Array.from(document.querySelectorAll('[data-bm]')); return { n: a.length, empty: a.filter(e => !e.getAttribute('data-bm').trim() || !e.textContent.trim()).length, same: a.filter(e => e._en != null && e._en.trim() === e.getAttribute('data-bm').trim() && e._en.trim().split(/\s+/).length > 6).length }; });
        check(st.n > 8 && st.empty === 0, `${tag}: ${st.n} bilingual strings, none empty`);
        check(st.same === 0, `${tag}: no sentence left untranslated` + (st.same ? ` (${st.same})` : ''));
      }
      check(errs.length === 0, `${tag}: no errors` + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
      await ctx.close();
    }
    /* numbers, tasks, language button: once, at 1280 px */
    const errs = [], { ctx, pg } = await newPage(b, 1280, 'en', errs);
    await pg.goto(`${base}/labs/${id}.html`); await pg.waitForTimeout(350);
    const vals = await pg.evaluate(h => window[h] && window[h].values(), L.hook), ref = REF[id] || {};
    check(!!vals && Object.keys(ref).length > 0, `${id}: ${L.hook}.values() and ${Object.keys(ref).length} reference numbers`);
    if (vals) {
      const miss = Object.keys(ref).filter(k => !(k in vals)), extra = Object.keys(vals).filter(k => !(k in ref)), bad = Object.keys(ref).filter(k => k in vals && !close(vals[k], ref[k]));
      check(miss.length === 0 && extra.length === 0, `${id}: the Explorer and the reference name the same numbers` + (miss.length || extra.length ? ` (missing ${miss.slice(0, 4)}, extra ${extra.slice(0, 4)})` : ''));
      check(bad.length === 0, `${id}: every number agrees with the reference` + (bad.length ? ': ' + bad.slice(0, 4).map(k => `${k} ${vals[k]} ≠ ${ref[k]}`).join('; ') : ''));
    }
    const tasks = await pg.evaluate(() => Array.from(document.querySelectorAll('.tasks li[data-ms]')).map(li => ({ id: li.getAttribute('data-ms'), ans: !!li.querySelector('details p') && li.querySelector('details p').textContent.trim().length > 40 })));
    check(tasks.length >= 3 && tasks.every(t => t.ans), `${id}: ${tasks.length} tasks, each with a "Check answer"`);
    check(JSON.stringify(tasks.map(t => t.id).sort()) === JSON.stringify(Object.keys(L.recipe).sort()), `${id}: the test has a recipe for every task`);
    check((await pg.evaluate(() => document.querySelectorAll('.tasks li.done').length)) === 0, `${id}: nothing ticked before the student acts`);
    await pg.mouse.click(4, 4);   /* a real action: milestones count only after one */
    for (const t of tasks) {
      for (const st of (L.recipe[t.id] || [])) { await pg.evaluate(([h, st]) => { if (st.tab && Object.keys(st).length === 1) location.hash = st.tab; else window[h].set(st); }, [L.hook, st]); await pg.waitForTimeout(120); }
      check(await pg.evaluate(t => document.querySelector(`.tasks li[data-ms="${t}"]`).classList.contains('done'), t.id), `${id}: task ${t.id} ticks`);
    }
    await pg.click('#k-lang'); await pg.waitForTimeout(150);
    check((await pg.getAttribute('html', 'data-lang')) === 'ms' && (await pg.evaluate(() => JSON.parse(localStorage.getItem('seaa4243-prefs')).lang)) === 'ms', `${id}: the BM/EN button switches and is remembered`);
    check(errs.length === 0, `${id}: no errors while doing the tasks` + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
    await ctx.close();
  }

  /* ---- 2. inside the part pages ---- */
  for (const slug of Object.keys(PAGES)) {
    if (only) break;
    if (onePage && slug !== onePage) continue;
    const more = PAGES[slug], errs = [], { ctx, pg } = await newPage(b, 1440, null, errs), url = `${base}/${slug}/index.html`;
    const frameOf = id => pg.frames().find(f => f.url().includes(`labs/${id}.html`));
    await pg.goto(url + '#lab'); await pg.waitForTimeout(1500);
    const C = await pg.evaluate(() => window.COURSE), core = C.lab.id;
    check(JSON.stringify((C.lab.more || []).map(m => m.id)) === JSON.stringify(more), `${slug}: the manifest lists ${more.join(', ')}`);
    check((await pg.$$('#xshelf .xcard')).length === more.length + 1, `${slug}: the shelf has the core Explorer and ${more.length} layers`);
    check(!!frameOf(core) && (await pg.getAttribute(`#xshelf .xcard[data-xlab="${core}"]`, 'aria-pressed')) === 'true', `${slug}: the core Explorer is shown first`);
    const pct0 = await pg.innerText('#ppct');
    if (shots) await pg.screenshot({ path: path.join(shots, `${slug}-shelf.png`) });
    for (const id of more) {
      await pg.click(`#xshelf .xcard[data-xlab="${id}"]`); await pg.waitForTimeout(900);
      const fr = frameOf(id);
      check(!!fr, `${slug}: the ${id} card loads it into the frame`);
      check(await pg.evaluate(() => document.querySelector('#v-lab .labgrid').classList.contains('xmode') && !document.getElementById('xnow').hidden), `${slug}: ${id} gets the full width and a way back`);
      check((await pg.getAttribute('#labown', 'href')).endsWith(`labs/${id}.html`), `${slug}: “own tab” link follows to ${id}`);
      if (fr) {
        const L = LABS[id], first = Object.keys(L.recipe)[0];
        await fr.click('h1'); for (const st of L.recipe[first]) { await fr.evaluate(([h, st]) => { if (st.tab && Object.keys(st).length === 1) location.hash = st.tab; else window[h].set(st); }, [L.hook, st]); await pg.waitForTimeout(150); }
        await pg.waitForTimeout(300);
        const n = await pg.innerText(`#xshelf .xcard[data-xlab="${id}"] .xn`);
        check(/^[1-9]\d*\/\d+$/.test(n), `${slug}: a task done in ${id} shows on its card (${n})`);
      }
      if (shots) await pg.screenshot({ path: path.join(shots, `${slug}-${id}-inpage.png`) });
    }
    check((await pg.innerText('#ppct')) === pct0, `${slug}: the optional tasks leave the progress bar alone (${pct0})`);
    await pg.click('#xnow button'); await pg.waitForTimeout(900);
    check(!!frameOf(core) && await pg.evaluate(() => !document.querySelector('#v-lab .labgrid').classList.contains('xmode') && document.getElementById('xnow').hidden), `${slug}: “back” returns to the core Explorer and its task list`);
    /* the notes: every "Explore further" box */
    const boxes = await pg.$$eval('aside.xtry', a => a.map(e => ({ id: e.id, labs: Array.from(e.querySelectorAll('button[data-xopen]')).map(x => x.getAttribute('data-xopen')) })));
    check(boxes.length === more.length && boxes.every(x => x.labs.length === 1), `${slug}: ${boxes.length} “Explore further” boxes in the notes`);
    for (const bx of boxes) {
      await pg.goto(url + '#notes'); await pg.waitForTimeout(300);
      await pg.click(`#${bx.id} button[data-xopen]`); await pg.waitForTimeout(900);
      check((await pg.getAttribute('.tab[data-view="lab"]', 'aria-selected')) === 'true' && !!frameOf(bx.labs[0]), `${slug}: box ${bx.id} opens ${bx.labs[0]}`);
      const back = await pg.$('.tryback button');
      if (back) { await back.click(); await pg.waitForTimeout(400); check((await pg.getAttribute('.tab[data-view="notes"]', 'aria-selected')) === 'true', `${slug}: the back bar returns from ${bx.labs[0]}`); }
      else check(false, `${slug}: back bar shown for ${bx.labs[0]}`);
    }
    if (shots) { await pg.goto(url + '#notes-' + boxes[0].id); await pg.waitForTimeout(500); await pg.screenshot({ path: path.join(shots, `${slug}-notes-more.png`) }); }
    /* "Try it yourself" after an optional Explorer was in the frame: the core one comes back */
    const tryId = await pg.$eval('aside.try', e => e.id);
    await pg.goto(url + '#notes'); await pg.waitForTimeout(300); await pg.click(`#${tryId} button`); await pg.waitForTimeout(900);
    check(!!frameOf(core) && await pg.evaluate(() => !document.querySelector('#v-lab .labgrid').classList.contains('xmode')), `${slug}: “Try it yourself” brings the core Explorer back`);
    /* the page's language reaches an optional Explorer */
    await pg.click(`#xshelf .xcard[data-xlab="${more[0]}"]`); await pg.waitForTimeout(900);
    const before = await frameOf(more[0]).evaluate(() => document.documentElement.getAttribute('data-lang'));
    await pg.click('#btn-lang'); await pg.waitForTimeout(400);
    const after = await frameOf(more[0]).evaluate(() => document.documentElement.getAttribute('data-lang'));
    check(before !== after && after === (await pg.getAttribute('html', 'data-lang')), `${slug}: the page’s language reaches the Explorer (${before} → ${after})`);
    /* a phone */
    await pg.setViewportSize({ width: 390, height: 844 }); await pg.goto(url + '#lab'); await pg.waitForTimeout(700);
    const ov = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    check(ov <= 1, `${slug}: the shelf fits a phone` + (ov > 1 ? ` (${ov}px over)` : ''));
    if (shots) await pg.screenshot({ path: path.join(shots, `${slug}-shelf-phone.png`) });
    check(errs.length === 0, `${slug}: no page errors` + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
    await ctx.close();
  }
  /* ---- 3. the course home lists them, by week and layer ---- */
  if (!only && !onePage) {
    const ids = Object.keys(LABS), errs = [], { ctx, pg } = await newPage(b, 1280, null, errs);
    await pg.addInitScript(id => { try { localStorage.setItem('seaa4243-lab-' + id, JSON.stringify({ a: 1 })); } catch (e) {} }, ids[0]);
    await pg.goto(`${base}/index.html`); await pg.waitForTimeout(500);
    const cards = await pg.$$eval('.xhc[data-xlab]', a => a.map(e => ({ id: e.getAttribute('data-xlab'), href: e.getAttribute('href'), n: e.querySelector('.xn').textContent })));
    check(JSON.stringify(cards.map(c => c.id).sort()) === JSON.stringify(ids.slice().sort()), `home: lists the ${ids.length} optional Explorers`);
    check(cards.every(c => fs.existsSync(path.join(SITE, c.href))), 'home: every card opens a built Explorer');
    check(cards.every(c => (c.id === ids[0] ? /^1\/\d+$/ : /^0\/\d+$/).test(c.n)), 'home: a card shows the tasks done in this browser');
    await pg.setViewportSize({ width: 390, height: 844 }); await pg.waitForTimeout(300);
    const ov = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    check(ov <= 1, 'home: the list fits a phone' + (ov > 1 ? ` (${ov}px over)` : ''));
    if (shots) { await pg.evaluate(() => { const e = document.getElementById('xmore'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 90); }); await pg.screenshot({ path: path.join(shots, 'home-more-phone.png') }); }
    check(errs.length === 0, 'home: no page errors' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
    await ctx.close();
  }
  await b.close(); srv.close();
  console.log(`\nlayered Explorers: ${npass} passed, ${fails.length} failed`); if (fails.length) console.log(fails.map(f => '  ✗ ' + f).join('\n'));
  process.exit(fails.length ? 1 : 0);
})();
