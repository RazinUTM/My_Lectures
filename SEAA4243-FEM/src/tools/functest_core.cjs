#!/usr/bin/env node
// SPDX-License-Identifier: MIT
/* Functional test of the core Explorers in two languages: the six of Weeks 1–7 (bar, beam, truss, frame, buckling,
   vibration) and the four of the 2D parts (shape, heat, cant, stress).

   Each Explorer on its own, at 1280 px and 390 px, in English and in Malay: no page or console errors, no sideways
   scroll, the language follows the course preference, the BM/EN button works and is remembered. The Explorer is then
   walked the same way in both languages (every tab; in each tab the last option of every segmented control, then the
   first; then every button of the controls), and after each step every number shown, in the page and on the canvases,
   must be the same in Malay as in English: a translation may not change, drop or add a number.

   --snap <file>      write the English numbers of the walk to a file
   --compare <file>   compare the English numbers of the walk with such a file (taken before a change of wording)
   --left             list the strings that read the same in Malay as in English (to find text left untranslated)
   --only <id,id>     some Explorers;  --shots <dir>  screenshots in Malay

   NODE_PATH=$(npm root -g) node SEAA4243-FEM/src/tools/functest_core.cjs [--only bar] [--compare core_numbers.json] */
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const SITE = path.resolve(__dirname, '..', '..');
const args = process.argv.slice(2), opt = k => args.indexOf(k) >= 0 ? args[args.indexOf(k) + 1] : null;
const only = opt('--only'), snap = opt('--snap'), cmp = opt('--compare'), shots = opt('--shots'), left = args.includes('--left');
if (shots) fs.mkdirSync(shots, { recursive: true });
/* the six core Explorers of Weeks 1–7 and the four of the 2D parts (Heat Transfer, Plane Stress) */
const LABS = ['bar', 'beam', 'truss', 'frame', 'buckling', 'vibration', 'shape', 'heat', 'cant', 'stress'].filter(l => !only || only.split(',').includes(l));
const WIDTHS = [1280, 390];

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.txt': 'text/plain' };
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0].split('#')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p); if (!f.startsWith(SITE)) { r.writeHead(403); return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(d); });
});

let pass = 0, fail = 0; const fails = [];
function check(ok, msg) { if (ok) pass++; else { fail++; fails.push(msg); console.log('FAIL ' + msg); } }
const nums = s => (s.match(/\d+(?:\.\d+)?/g) || []);

/* what the page shows now: the visible text of the page (answers opened) and what was drawn on the canvases since the last look */
async function look(pg) {
  return pg.evaluate(() => {
    document.querySelectorAll('details').forEach(d => { d.open = true; });
    const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) {
      const e = n.parentElement, s = n.nodeValue.replace(/\s+/g, ' ').trim();
      if (!s || !e || e.closest('script,style,#sitebar,#sitefoot,#k-lang')) continue;
      if (e.checkVisibility && !e.checkVisibility()) continue;
      out.push(s);
    }
    const cv = Array.from(new Set(window.__drawn || [])).sort(); window.__drawn = [];
    return { text: out, canvas: cv };
  });
}
/* the walk: the same steps whatever the language, named by ids and positions only */
async function walk(pg) {
  const seen = [], settle = () => pg.waitForTimeout(160);
  const cap = async name => { await settle(); const v = await look(pg); seen.push({ step: name, text: v.text, canvas: v.canvas }); };
  const tabs = await pg.evaluate(() => Array.from(document.querySelectorAll('button.tab[data-tab]')).map(b => b.getAttribute('data-tab')));
  for (const tab of (tabs.length ? tabs : [null])) {
    if (tab) await pg.evaluate(t => { location.hash = t; }, tab);
    await settle(); await look(pg);            /* drop what the earlier steps drew */
    if (tab) await pg.evaluate(() => window.dispatchEvent(new Event('resize')));
    await cap('tab ' + (tab || '-'));
    const groups = await pg.evaluate(() => Array.from(new Set(Array.from(document.querySelectorAll('.controls input[type=radio]')).filter(i => { const l = document.querySelector('label[for="' + i.id + '"]'); return l && l.checkVisibility(); }).map(i => i.name))));
    for (const g of groups) {
      for (const which of ['last', 'first']) {
        const id = await pg.evaluate(([g, which]) => { const r = Array.from(document.querySelectorAll('.controls input[type=radio][name="' + g + '"]')); if (!r.length) return null; return (which === 'last' ? r[r.length - 1] : r[0]).id; }, [g, which]);
        if (!id) continue;
        const lab = pg.locator('label[for="' + id + '"]');
        if (!(await lab.isVisible().catch(() => false))) continue;
        await lab.click(); await cap((tab || '-') + ' · ' + g + ' ' + which);
      }
    }
  }
  const btns = await pg.evaluate(() => Array.from(document.querySelectorAll('.controls button[id]')).map(b => b.id));
  for (const id of btns) {
    const b = pg.locator('#' + id); if (!(await b.isVisible().catch(() => false)) || !(await b.isEnabled().catch(() => false))) continue;
    await b.click(); await cap('button #' + id);
  }
  return seen;
}

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = 'http://127.0.0.1:' + srv.address().port;
  const br = await chromium.launch();
  const BASE = cmp ? JSON.parse(fs.readFileSync(cmp, 'utf8')) : null, SNAP = {};
  for (const lab of LABS) {
    for (const W of WIDTHS) {
      const runs = {};
      for (const lang of ['en', 'ms']) {
        const tag = `${lab} ${W}px ${lang}`, errs = [];
        const ctx = await br.newContext({ viewport: { width: W, height: W < 500 ? 844 : 950 }, hasTouch: W < 500 });
        const pg = await ctx.newPage();
        pg.on('pageerror', e => errs.push(String(e))); pg.on('console', m => { if (m.type() === 'error' && !/fonts\.g|ERR_|Failed to load resource/.test(m.text())) errs.push(m.text()); });
        await pg.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort());
        await pg.addInitScript(l => {
          try { localStorage.setItem('seaa4243-prefs', JSON.stringify({ lang: l })); } catch (e) {}
          window.__drawn = []; const P = CanvasRenderingContext2D.prototype, f = P.fillText;
          P.fillText = function (s) { window.__drawn.push(String(s)); return f.apply(this, arguments); };
          /* a still picture: animations draw their first frame only, and the clock stands */
          window.requestAnimationFrame = function () { return 0; };
        }, lang);
        await pg.goto(`${base}/labs/${lab}.html`); await pg.waitForTimeout(500);
        check((await pg.getAttribute('html', 'data-lang')) === lang, `${tag}: language follows the course preference`);
        check((await pg.locator('#k-lang').count()) === 1, `${tag}: BM/EN button`);
        const seen = await walk(pg); runs[lang] = seen;
        const ov = await pg.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
        check(ov <= 1, `${tag}: no sideways scroll (${ov}px)`);
        check(errs.length === 0, `${tag}: no errors (${errs.slice(0, 2).join(' | ')})`);
        if (lang === 'ms') {
          if (shots) { await pg.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = false; }); window.scrollTo(0, 0); }); await pg.screenshot({ path: path.join(shots, `${lab}-${W}-ms.png`), fullPage: true }); }
          /* the button: to English and back, remembered */
          const nb = await pg.locator('#k-lang').count();
          if (nb) {
            const h1 = await pg.innerText('.lede'); await pg.click('#k-lang'); await pg.waitForTimeout(200);
            check((await pg.getAttribute('html', 'data-lang')) === 'en' && (await pg.evaluate(() => JSON.parse(localStorage.getItem('seaa4243-prefs')).lang)) === 'en', `${tag}: the button switches to English and is remembered`);
            check((await pg.innerText('.lede')) !== h1, `${tag}: the text changes with the language`);
            await pg.click('#k-lang'); await pg.waitForTimeout(200);
            check((await pg.innerText('.lede')) === h1, `${tag}: and back to Malay`);
          }
        }
        await ctx.close();
      }
      /* the same numbers in both languages, step by step */
      const en = runs.en, ms = runs.ms; let bad = 0, first = '';
      check(en.length === ms.length && en.length > 3, `${lab} ${W}px: the walk has the same ${en.length} steps in both languages`);
      for (let i = 0; i < Math.min(en.length, ms.length); i++) {
        for (const part of ['text', 'canvas']) {
          const a = nums(en[i][part].join(' ')).sort().join(' '), b = nums(ms[i][part].join(' ')).sort().join(' ');
          if (a !== b) { bad++; if (!first) { const A = a.split(' '), B = b.split(' '); const da = A.filter(x => !B.includes(x)), db = B.filter(x => !A.includes(x)); first = `${en[i].step} (${part}): only in English [${da.slice(0, 8)}], only in Malay [${db.slice(0, 8)}], counts ${A.length}/${B.length}`; } }
        }
      }
      check(bad === 0, `${lab} ${W}px: every number is the same in Malay as in English (${bad} step(s) differ; first: ${first})`);
      const key = `${lab}@${W}`; SNAP[key] = en.map(s => ({ step: s.step, text: nums(s.text.join(' ')).sort(), canvas: nums(s.canvas.join(' ')).sort() }));
      if (BASE && BASE[key]) {
        let d = 0, f1 = '';
        if (BASE[key].length !== SNAP[key].length) { d++; f1 = `steps ${BASE[key].length} → ${SNAP[key].length}`; }
        for (let i = 0; i < Math.min(BASE[key].length, SNAP[key].length); i++) for (const part of ['text', 'canvas']) {
          const A = BASE[key][i][part], B = SNAP[key][i][part];
          if (A.join(' ') !== B.join(' ')) { d++; if (!f1) f1 = `${SNAP[key][i].step} (${part}): gone [${A.filter(x => !B.includes(x)).slice(0, 8)}], new [${B.filter(x => !A.includes(x)).slice(0, 8)}], counts ${A.length}/${B.length}`; }
        }
        check(d === 0, `${lab} ${W}px: the English numbers are those of the reference walk (${d} differ; first: ${f1})`);
      }
      if (left) {
        const E = new Set(), same = new Set();
        en.forEach(s => s.text.concat(s.canvas).forEach(x => E.add(x)));
        ms.forEach(s => s.text.concat(s.canvas).forEach(x => { if (E.has(x) && (x.match(/[A-Za-z]{3,}/g) || []).length >= 2) same.add(x); }));
        console.log(`\n--- ${lab} ${W}px: ${same.size} strings read the same in both languages`); Array.from(same).sort().forEach(x => console.log('   ' + x.slice(0, 150)));
      }
      console.log(`${lab} ${W}px: ${en.length} steps`);
    }
  }
  if (snap) fs.writeFileSync(snap, JSON.stringify(SNAP));
  await br.close(); srv.close();
  console.log(`\n${pass} passed, ${fail} failed`); if (fail) { console.log(fails.join('\n')); process.exit(1); }
})();
