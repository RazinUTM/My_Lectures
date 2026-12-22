// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Playwright checks of the built page.
   NODE_PATH=$(npm root -g) node tools/functest.cjs [path/to/index.html] [--shots <dir>]
   Every route at 1440 px and 390 px (no page error, no formula that failed, no sideways overflow, every figure drawn),
   every internal link, the settings buttons, Try-first mode, the practice-problem check, the short-question rating,
   the overview search and filters, the formula drawer, the figure lightbox, and print. */
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const a = process.argv.slice(2);
const file = path.resolve(a.find((x) => !x.startsWith('--') && a[a.indexOf(x) - 1] !== '--shots') || path.join(__dirname, '../../../by-hand/index.html'));
const shots = a.includes('--shots') ? a[a.indexOf('--shots') + 1] : null;
const url = 'file://' + file;
let fails = 0, passes = 0;
const ok = (c, msg) => { if (c) passes++; else { fails++; console.log('FAIL ' + msg); } };

(async () => {
  const b = await chromium.launch();
  const errs = [];
  const mk = async (w, h, opts = {}) => {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, ...opts }); const p = await ctx.newPage();
    p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/fonts\.g|ERR_|Failed to load resource/.test(m.text())) errs.push(m.text()); });
    return p;
  };
  const go = async (p, r) => { await p.goto(url + '#' + r); await p.evaluate((r2) => { if (location.hash !== '#' + r2) location.hash = '#' + r2; }, r); await p.waitForTimeout(60); };

  // ---------- the routes ----------
  const p = await mk(1440, 900); await p.goto(url + '#home'); await p.waitForTimeout(400);
  const info = await p.evaluate(() => {
    const B = window.BOOK, routes = ['home', 'formulas', 'types', 'about'], ids = [];
    B.chapters.forEach((c) => { routes.push('ch-' + c.n); ['know', 'exam', 'ex', 'sq', 'pp', 'key'].forEach((s) => routes.push('ch-' + c.n + '-' + s)); c.examples.forEach((e) => { routes.push(e.id); ids.push(e.id); }); (c.practice ? c.practice.items : []).forEach((q) => ids.push(q.id)); (c.short ? c.short.items : []).forEach((q) => ids.push(q.id)); });
    return { routes, ids, n: [B.chapters.length, B.chapters.reduce((s, c) => s + c.examples.length, 0), B.chapters.reduce((s, c) => s + (c.short ? c.short.items.length : 0), 0), B.chapters.reduce((s, c) => s + (c.practice ? c.practice.items.length : 0), 0), Object.keys(B.figs).length] };
  });
  console.log(`book: ${info.n[0]} chapters, ${info.n[1]} examples, ${info.n[2]} short questions, ${info.n[3]} practice problems, ${info.n[4]} figures; ${info.routes.length} routes`);
  const valid = new Set([...info.routes, ...info.ids]);
  const ph = await mk(390, 800);
  const seenFig = new Set(); let wide = 0;
  for (const r of info.routes) {
    for (const [pg, name] of [[p, 'desktop'], [ph, 'phone']]) {
      const e0 = errs.length; await go(pg, r);
      const st = await pg.evaluate(() => {
        const v = document.getElementById('view');
        const links = [...v.querySelectorAll('a[href^="#"]')].map((x) => x.getAttribute('href').slice(1)).filter((x) => x);
        return { kerr: document.querySelectorAll('.katex-error').length, raw: [...v.querySelectorAll('i-m:not([data-k]), d-m:not([data-k])')].length, ovf: document.documentElement.scrollWidth - document.documentElement.clientWidth,
          emptyFig: [...v.querySelectorAll('figure.fig')].filter((f) => !f.querySelector('svg')).map((f) => f.getAttribute('data-fig')), figs: [...v.querySelectorAll('figure.fig')].map((f) => f.getAttribute('data-fig')),
          links, text: v.textContent.length, wide: v.querySelectorAll('d-m.wide').length, dollar: (() => { const c = v.cloneNode(true); c.querySelectorAll('.katex-mathml').forEach((x) => x.remove()); return (c.textContent.match(/\$[^$\n]{1,40}\$/g) || []).slice(0, 3); })() };   // the TeX source kept inside a typeset formula does not count
      });
      ok(errs.length === e0, `${r} (${name}): page error: ${errs.slice(e0).join(' | ')}`);
      ok(st.kerr === 0, `${r} (${name}): ${st.kerr} formula(s) failed`);
      ok(st.raw === 0, `${r} (${name}): ${st.raw} formula(s) not typeset`);
      ok(st.ovf <= 1, `${r} (${name}): the page is ${st.ovf} px wider than the screen`);
      ok(st.emptyFig.length === 0, `${r} (${name}): figure(s) not drawn: ${st.emptyFig.join(', ')}`);
      ok(st.text > 150, `${r} (${name}): the view is nearly empty`);
      ok(st.dollar.length === 0, `${r} (${name}): raw TeX left in the text: ${st.dollar.join(' ')}`);
      if (name === 'desktop') { st.figs.forEach((f) => seenFig.add(f)); wide += st.wide; for (const l of st.links) ok(valid.has(l), `${r}: link to #${l} leads nowhere`); }
    }
  }
  console.log(`routes done · figures shown somewhere: ${seenFig.size} of ${info.n[4]} · display formulas wider than their column at 1440 px: ${wide}`);
  ok(seenFig.size === info.n[4], `only ${seenFig.size} of ${info.n[4]} figures are shown in a view`);

  // ---------- settings buttons ----------
  await go(p, 'home');
  const sizes = await p.evaluate(() => [...document.querySelectorAll('.prefs button')].map((x) => { const r = x.getBoundingClientRect(); return x.id + ':' + Math.round(r.width) + 'x' + Math.round(r.height); }));
  ok(sizes.length === 5 && sizes.every((s) => /:30x30$/.test(s)), 'settings buttons are not five 30 × 30 buttons: ' + sizes.join(' '));
  ok(sizes.map((s) => s.split(':')[0]).join(' ') === 'btn-lang btn-theme btn-font btn-qr btn-info', 'order of the settings buttons: ' + sizes.join(' '));
  const font = async () => p.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--font-scale').trim());
  const seq = []; for (let i = 0; i < 4; i++) { await p.click('#btn-font'); seq.push(await font()); }
  ok(seq.join(' ') === '1.15 1.3 0.9 1', 'text size steps: ' + seq.join(' '));
  await p.click('#btn-font', { modifiers: ['Shift'] }); ok((await font()) === '0.9', 'Shift+click does not step down'); await p.click('#btn-font');
  const l0 = await p.evaluate(() => document.documentElement.lang); await p.click('#btn-lang'); const l1 = await p.evaluate(() => document.documentElement.lang);
  ok(l0 !== l1, 'language button does not switch'); const navT = await p.textContent('#navbar a'); ok(navT === (l1 === 'ms' ? 'Gambaran' : 'Overview'), 'tab label not in ' + l1 + ': ' + navT);
  await p.click('#btn-theme'); const th = await p.evaluate(() => document.documentElement.getAttribute('data-theme')); ok(th === 'dark', 'theme button: ' + th);
  await p.reload(); await p.waitForTimeout(300);
  ok((await p.evaluate(() => document.documentElement.getAttribute('data-theme') + document.documentElement.lang)) === 'dark' + l1, 'preferences do not survive a reload');
  await p.click('#btn-theme'); if ((await p.evaluate(() => document.documentElement.lang)) !== 'en') await p.click('#btn-lang');
  await p.click('#btn-info'); ok(await p.isVisible('#guide[open]'), 'the guide does not open'); await p.keyboard.press('Escape');
  await p.click('#btn-qr'); ok(await p.isVisible('.rzsh-ov'), 'the QR card does not open'); const qr = await p.textContent('.rzsh-u'); ok(/razinutm\.github\.io\/My_Lectures\/SEAA4243-FEM\/by-hand\/#home/.test(qr), 'QR address: ' + qr); await p.keyboard.press('Escape');

  // ---------- Try first on the first example that has values to check ----------
  const ex = await p.evaluate(() => { for (const c of window.BOOK.chapters) for (const e of c.examples) { const k = e.rows.findIndex((r) => r.asks.length); if (k >= 0) return { id: e.id, k, v: e.rows[k].asks[0].value, shown: e.rows[k].asks[0].shown, lock: e.rows.filter((r) => r.type !== 'picture' && r.type !== 'plan').length }; } return null; });
  if (ex) {
    await go(p, ex.id); await p.click('[data-seg="mode"][data-v="try"]');
    ok((await p.locator('#sheet .row.locked').count()) === ex.lock, `Try first: ${await p.locator('#sheet .row.locked').count()} rows locked, expected ${ex.lock}`);
    ok(!(await p.isVisible(`#r${ex.k} .body`)), 'Try first: a locked step still shows its working');
    const inp = p.locator(`#r${ex.k} .ask input`).first();
    await inp.fill(String(-ex.v)); await inp.press('Enter'); ok(/sign/.test(await p.textContent(`#r${ex.k} .ask .fb`)) || ex.v === 0, 'a value with the wrong sign is not recognised');
    await inp.fill(String(ex.v * 1000)); await p.click(`#r${ex.k} .ck`); ok(/units/.test(await p.textContent(`#r${ex.k} .ask .fb`)), 'a value wrong by 10^3 is not recognised');
    await inp.fill('abc'); await p.click(`#r${ex.k} .ck`); ok(/number/.test(await p.textContent(`#r${ex.k} .ask .fb`)), 'text in a value field is not refused');
    await inp.fill(ex.shown); await p.click(`#r${ex.k} .ck`); ok(await p.locator(`#r${ex.k} .ask.ok`).count() >= 1, 'the book\'s own value is not accepted: ' + ex.shown);
    await p.click(`#r${ex.k} .rv`); ok(await p.isVisible(`#r${ex.k} .body`), 'Reveal this step does not show the working');
    await p.reload(); await p.waitForTimeout(300); ok(await p.isVisible(`#r${ex.k} .body`), 'a revealed step is hidden again after a reload');
    await p.keyboard.press('n'); await p.click('#sb-all'); ok((await p.locator('#sheet .row.locked').count()) === 0, 'Reveal all leaves locked rows');
    await p.click('[data-seg="view"][data-v="compact"]'); ok(!(await p.isVisible('#sheet .row-picture')) , 'Compact still shows the physical picture');
    await p.click('[data-seg="view"][data-v="detailed"]'); await p.click('#sb-reset'); await p.click('[data-seg="mode"][data-v="read"]');
    ok((await p.locator('#sheet .row.locked').count()) === 0, 'Read mode has locked rows');
    await p.click('#ex-done'); ok(await p.isVisible('#donepill'), 'Mark as done shows no pill'); await p.click('#ex-done');
    await p.click('#tb-formulas'); ok(await p.isVisible('#fdrawer[open]'), 'the formula drawer does not open'); ok((await p.locator('#fdrawer .katex').count()) > 20, 'the formula drawer has no mathematics'); await p.keyboard.press('Escape');
    const z = p.locator('#view [data-zoom]').first(); if (await z.count()) { await z.click(); ok(await p.isVisible('#lightbox[open] svg'), 'the figure lightbox does not open'); await p.keyboard.press('Escape'); }
    await p.emulateMedia({ media: 'print' }); await p.click('[data-seg="mode"][data-v="try"]', { force: true }).catch(() => {});
    await p.emulateMedia({ media: 'screen' }); await p.click('[data-seg="mode"][data-v="try"]'); await p.emulateMedia({ media: 'print' });
    ok(await p.isVisible(`#r${ex.k} .body`), 'print hides the working of locked steps'); ok(!(await p.isVisible('.toolbar')), 'print shows the toolbar');
    if (shots) { fs.mkdirSync(shots, { recursive: true }); await p.pdf({ path: path.join(shots, 'print-example.pdf'), format: 'A4' }).catch(() => {}); }
    await p.emulateMedia({ media: 'screen' }); await p.click('[data-seg="mode"][data-v="read"]');
  }
  // ---------- practice problems and short questions ----------
  const pp = await p.evaluate(() => { for (const c of window.BOOK.chapters) for (const q of (c.practice ? c.practice.items : [])) if (q.asks.length) return { id: q.id, shown: q.asks.map((x) => x.shown) }; return null; });
  if (pp) {
    await go(p, pp.id); const card = p.locator('#' + pp.id); const ins = card.locator('.ask input');
    await ins.first().fill('123456'); await card.locator('.pp-check').click(); ok(await card.locator('.ask.no').count() === 1, 'a wrong practice answer is not marked');
    for (let i = 0; i < pp.shown.length; i++) await ins.nth(i).fill(pp.shown[i]);
    await card.locator('.pp-check').click(); ok(await card.locator('.ask.ok').count() === pp.shown.length, 'the book\'s practice answers are not all accepted'); ok(/r-ok/.test(await card.getAttribute('class')), 'a fully correct practice problem is not marked done');
    await card.locator('.pp-show').click(); ok(await card.locator('.ppans').isVisible(), 'the book\'s answers do not show');
    await card.locator('.pp-done').click();
  }
  const sq = await p.evaluate(() => { for (const c of window.BOOK.chapters) if (c.short) return c.short.items[0].id; return null; });
  if (sq) {
    await go(p, sq); const card = p.locator('#' + sq); ok(!(await card.locator('.model').isVisible()), 'a model answer is visible before it is asked for');
    await card.locator('.sq-show').click(); ok(await card.locator('.model').isVisible(), 'the model answer does not show');
    await card.locator('[data-rate="ok"]').click(); ok(/r-ok/.test(await card.getAttribute('class')), 'the rating is not kept'); await card.locator('[data-rate="ok"]').click();
  }
  // ---------- overview ----------
  await go(p, 'home'); const all = await p.locator('#ov-list .ovcard').count();
  await p.fill('#ov-q', 'zzzzqqq'); ok((await p.locator('#ov-list .ovcard').count()) === 0 && (await p.isVisible('#ov-clear')), 'a search with no match still lists cards'); await p.click('#ov-clear');
  await p.click('[data-kind="pp"]'); const nPP = await p.locator('#ov-list .ovcard').count(); ok(nPP === info.n[3], `Practice filter lists ${nPP}, expected ${info.n[3]}`);
  await p.click('[data-kind="sq"]'); const nSQ = await p.locator('#ov-list .ovcard').count(); ok(nSQ === info.n[2], `Short-question filter lists ${nSQ}, expected ${info.n[2]}`);
  await p.click('[data-kind="ex"]'); const nEX = await p.locator('#ov-list .ovcard').count(); ok(nEX === info.n[1], `Example filter lists ${nEX}, expected ${info.n[1]}`);
  await p.click('[data-kind="all"]'); ok((await p.locator('#ov-list .ovcard').count()) === all, 'All does not restore the list');
  const nT = await p.locator('#ov-type option').count(); if (nT > 1) { await p.selectOption('#ov-type', '0'); const k = await p.locator('#ov-list .ovcard').count(); ok(k > 0 && k < all, 'the question-type filter does not narrow the list: ' + k); await p.selectOption('#ov-type', '-1'); }
  if (shots) for (const [r, n] of [['home', 'home'], [ex ? ex.id : 'home', 'example'], ['types', 'types'], ['formulas', 'formulas']]) { await go(p, r); await p.waitForTimeout(200); await p.screenshot({ path: path.join(shots, n + '-1440.png') }); await go(ph, r); await ph.waitForTimeout(200); await ph.screenshot({ path: path.join(shots, n + '-390.png') }); }
  // ---------- without storage ----------
  const q = await mk(1280, 800); await q.addInitScript(() => { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); });
  const e1 = errs.length; await q.goto(url + '#' + (ex ? ex.id : 'home')); await q.waitForTimeout(300); ok(errs.length === e1 && (await q.locator('#view').textContent()).length > 200, 'the page fails when storage is blocked: ' + errs.slice(e1).join(' | '));
  // ---- calculations set downwards: no word and no symbol is lost, nothing sticks out of the sheet on a phone, and short lines stay whole
  const bk = { ex: await p.evaluate(() => { const o = []; for (const c of window.BOOK.chapters) for (const e of c.examples) o.push({ id: e.id, rows: e.rows.map((r) => r.html).join('') }); return o; }) };
  for (const [w, h] of [[1440, 900], [390, 800]]) {
    const s2 = await mk(w, h); const tot = { lines: 0, col: 0, one: 0, alt: 0, wide: 0, scaled: 0 }; let lost = 0;
    for (const e of bk.ex) {
      await go(s2, e.id);
      const r = await s2.evaluate(([html]) => {
        const strip = (x) => x.replace(/\s+/g, ''), norm = (x) => x.replace(/\\displaystyle|\\qquad|\\quad|\\ |\{\}|\s+/g, '');
        const src = document.createElement('div'); src.innerHTML = html;
        const drop = '.katex-mathml, .ans, aside, table, d-m, i-m, figure';
        const plain = (root) => { const c = root.cloneNode(true); c.querySelectorAll(drop).forEach((x) => x.remove()); return strip(c.textContent); };
        const tex = (root, rendered) => { const c = root.cloneNode(true); c.querySelectorAll('.ans, aside, table, d-m, figure, .eqb').forEach((x) => x.remove()); return norm([...c.querySelectorAll('i-m')].map((x) => rendered ? x.querySelector('annotation').textContent : x.textContent).join('')); };
        const bodies = [...document.querySelectorAll('#sheet .calc .body')];
        const words = plain(src) === bodies.map((x) => plain(x)).join(''), maths = tex(src, false) === bodies.map((x) => tex(x, true)).join('');
        // a display set again as rows holds the symbols of the display it stands for, in the same order
        const env = (x) => norm(x.replace(/\\(?:begin|end)\{(?:aligned|gathered)\}|\\\\(?:\s*\[[^\]]*\])?|&/g, ''));
        let blocks = 0; document.querySelectorAll('#sheet .eqsw').forEach((sw) => { const a = env(sw.firstChild.querySelector('annotation').textContent), b = env([...sw.lastChild.querySelectorAll('annotation')].map((x) => x.textContent).join('')); if (a !== b) blocks++; });
        // mathematics that sticks out of its column without a scroller, and a page that scrolls sideways
        let clip = 0; document.querySelectorAll('#sheet .katex').forEach((k) => { const rc = k.getBoundingClientRect(); if (!rc.width || k.closest('.wide, .tblscroll, table, .res')) return; const lim = (k.closest('.body, .out') || document.querySelector('#sheet')).getBoundingClientRect().right; if (rc.right > lim + 1.5) clip++; });
        const q = (x) => document.querySelectorAll('#sheet ' + x).length;
        // a short chain that fits must not be cut: in a line set as a column, the pieces side by side would be wider than the line or than 24 em
        return { words, maths, blocks, clip, hover: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
          lines: q('.cl'), col: q('.cl.eqn.g > .rh:not(.one)'), one: q('.cl.eqn.g > .rh.one'), alt: q('.eqsw.alt'), wide: q('.wide'), scaled: [...document.querySelectorAll('#sheet d-m, #sheet .eqb, #sheet .cl.eqn')].filter((x) => x.style.fontSize && parseFloat(x.style.fontSize) < 90).length };
      }, [e.rows]);
      for (const k in tot) tot[k] += r[k];
      if (!r.words || !r.maths) lost++;
      ok(r.words, `${e.id} (${w} px): the words of the steps changed when the calculations were set downwards`);
      ok(r.maths, `${e.id} (${w} px): the mathematics of the running text changed when the calculations were set downwards`);
      ok(r.blocks === 0, `${e.id} (${w} px): ${r.blocks} display(s) set as rows do not hold the symbols of the book's display`);
      ok(r.clip === 0, `${e.id} (${w} px): ${r.clip} formula(s) stick out of the column without a scroller`);
      ok(!r.hover, `${e.id} (${w} px): the page scrolls sideways`);
    }
    ok(tot.lines > 500 && tot.one > 100 && tot.col > 40, `calculations set downwards (${w} px): ${JSON.stringify(tot)}`);
    if (w < 500) ok(tot.wide <= 12, `at ${w} px ${tot.wide} formulas need sideways scrolling (only the large matrices should)`); else ok(tot.wide === 0 && tot.scaled === 0, `at ${w} px ${tot.wide} formulas scroll and ${tot.scaled} are set smaller`);
    console.log(`calculations set downwards at ${w} px: ${tot.lines} lines, ${tot.one} one-line and ${tot.col} stacked chains, ${tot.alt} displays set as rows, ${tot.scaled} set smaller than 90%, ${tot.wide} scrolling sideways, ${lost} example(s) with changed words or symbols`);
    await s2.close();
  }
  // ---- a question that builds on another one shows that figure again under its statement (never a figure twice, never an empty one)
  {
    const want = await p.evaluate(() => { const B = window.BOOK, o = []; const cites = (h) => /data-figref="|href="#(?:ex|pp)-\d+-\d+"/.test(h), own = (h) => /data-fig="/.test(h);
      for (const c of B.chapters) { for (const e of c.examples) o.push({ id: e.id, route: e.id, sel: '.casebox', cites: cites(e.problem), own: own(e.problem) });
        for (const q of c.practice.items) o.push({ id: q.id, route: 'ch-' + c.n + '-pp', sel: '#' + q.id, cites: cites(q.html), own: own(q.html) });
        for (const q of c.short.items) o.push({ id: q.id, route: 'ch-' + c.n + '-sq', sel: '#' + q.id, cites: cites(q.q), own: false }); }
      return o; });
    let nAgain = 0, cur = '';
    for (const it of want) {
      if (it.route !== cur) { await go(p, it.route); cur = it.route; }
      const r = await p.evaluate((sel) => { const c = document.querySelector(sel); if (!c) return null; const ag = [...c.querySelectorAll(':scope > .cb-text > figure.fig.again, :scope > .txt > figure.fig.again')];
        return { again: ag.length, drawn: ag.filter((f) => f.querySelector('svg') && f.querySelector('.again-note a')).length, dup: ag.filter((f) => c.querySelectorAll('figure.fig[data-fig="' + f.getAttribute('data-fig') + '"]').length > 1).length }; }, it.sel);
      if (!r) { ok(false, `${it.id}: its card is not on the page`); continue; }
      if (it.own) ok(r.again === 0, `${it.id}: prints its own figure, yet another one is shown again`);
      else if (it.cites) { ok(r.again >= 1, `${it.id}: cites a figure or another question but shows no figure`); nAgain += r.again ? 1 : 0; }
      else ok(r.again === 0, `${it.id}: shows a figure again without citing anything`);
      ok(r.drawn === r.again && r.dup === 0, `${it.id}: a figure shown again is empty, has no source line, or is shown twice`);
    }
    ok(nAgain >= 25, `only ${nAgain} questions show the figure of the question they build on`);
    console.log(`figures shown again under a question that builds on another one: ${nAgain}`);
  }
  await b.close();
  console.log(`${passes} checks passed, ${fails} failed`);
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
