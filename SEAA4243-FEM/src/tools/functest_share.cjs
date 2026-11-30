#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the QR button (shared/rz-share.js) on every page of My_Lectures.

   How to call it. Serve the repository, install the decoder once in a folder of your own, then run:
     cd My_Lectures && python3 -m http.server 8765 &
     (mkdir -p ~/qrtest && cd ~/qrtest && npm i jsqr@1.4.0 pngjs@7.0.0)
     NODE_PATH=$(npm root -g):$HOME/qrtest/node_modules node SEAA4243-FEM/src/tools/functest_share.cjs http://localhost:8765
   Needs Node with Playwright and its Chromium. jsQR (Apache-2.0) and pngjs (MIT) are used by this test only;
   nothing of them goes into a page. It prints one line per group and ends with the number of failures.

   What it checks: on every page (course homes, part and Unit pages, Explorers opened on their own, the hubs) the
   button is there once, in the settings buttons before ⓘ (or bottom left where a page has none), 30 × 30 like its
   neighbours; the code read back from the screen is the page's public address; inside a Unit page's Explorer it is
   the Lab on its open tab; an Explorer inside a page adds no button; Esc, Close and a click outside close the card
   and give the focus back; Malay labels in Malay; the footer names the co-authors; no sideways scroll at 390 px;
   no console error. */
const { chromium } = require('playwright');
const jsQR = require('jsqr'), { PNG } = require('pngjs');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SITE = 'https://razinutm.github.io/My_Lectures/';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c){ fails++; console.log('   FAIL ' + what); } };
const group = s => console.log('· ' + s);
const PAGES = [
  ['index.html', 'fab'], ['SEAA3012-CE-Lab-II/index.html', 'fab'], ['SEAA3012-CE-Lab-II/S2-influence-lines/index.html', 'prefs'],
  ['SEAA4243-FEM/index.html', 'prefs'], ...[1, 2, 3, 4, 5, 6].map(i => [`SEAA4243-FEM/0${i}-${['heat-transfer-1', 'heat-transfer-2', 'plane-stress-1', 'plane-stress-2', 'plane-stress-3', 'ansys-demo'][i - 1]}/index.html`, 'prefs']),
  ...['shape', 'heat', 'cant', 'stress'].map(n => [`SEAA4243-FEM/labs/${n}.html`, 'fab']),
  ['SEAA4333-RCD2/index.html', 'prefs'],
  ...['01-staircases-1', '02-staircases-2', '03-frame-analysis-1', '04-frame-analysis-2', '05-frame-analysis-3', '06-frame-analysis-4', '07-columns-1', '08-columns-2', '09-columns-3',
      '10-foundations-1', '11-foundations-2', '12-foundations-3', '13-retaining-walls-1', '14-retaining-walls-2'].map(u => [`SEAA4333-RCD2/${u}/index.html`, 'prefs']),
  ...['staircase', 'frame', 'wind', 'column', 'foundation', 'retaining-wall'].map(n => [`SEAA4333-RCD2/labs/${n}.html`, 'prefs']),
  ['Research-NURBS-Meshfree/index.html', 'prefs'], ['Research-NURBS-Meshfree/01-foundations/index.html', 'prefs'], ['Research-NURBS-Meshfree/labs/rk-bspline.html', 'prefs'],
];
const pub = path => SITE + path.replace(/(^|\/)index\.html$/, '$1');
async function decode(page){
  const png = PNG.sync.read(await page.locator('.rzsh-qr').screenshot());
  const r = jsQR(new Uint8ClampedArray(png.data), png.width, png.height); return r && r.data;
}
async function open(b, vp, prefs){
  const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1 });
  if (prefs) await ctx.addInitScript(p => { try { for (const k of ['seaa4333-prefs', 'seaa4243-prefs', 'seaa3012-s2-prefs', 'nmf-prefs', 'rz-nmf-prefs']) localStorage.setItem(k, JSON.stringify(p)); } catch (e) {} }, prefs);
  const page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource: net::ERR_/.test(m.text())) errs.push(m.text()); });
  page.on('requestfailed', r => { if (r.url().startsWith(BASE)) errs.push('request failed: ' + r.url()); });
  return { ctx, page, errs };
}

(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  try {
    for (const vp of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]){
      group(`every page, ${vp.width} px`);
      for (const [path, where] of PAGES){
        const { ctx, page, errs } = await open(b, vp), id = `${vp.width} ${path}`;
        await page.goto(`${BASE}/${path}`); await page.waitForTimeout(600);
        const B = await page.evaluate(() => { const all = document.querySelectorAll('#btn-qr'), b = all[0]; if (!b) return { n: 0 };
          const r = b.getBoundingClientRect(), p = b.closest('.prefs'), nb = p && (document.getElementById('btn-theme') || p.querySelector('button')).getBoundingClientRect();
          return { n: all.length, inPrefs: !!p, beforeInfo: b.nextElementSibling ? b.nextElementSibling.id === 'btn-info' : null, w: r.width, h: r.height, nw: nb && nb.width, nh: nb && nb.height, top: r.top, ntop: nb && nb.top,
            title: b.title, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
            foot: /co-authors and Universiti Teknologi Malaysia|pengarang bersama dan Universiti Teknologi Malaysia/.test(document.body.innerText), hash: location.hash }; });
        ok(B.n === 1, id + ': one QR button: ' + B.n);
        if (B.n !== 1){ await ctx.close(); continue; }
        if (where === 'prefs'){ ok(B.inPrefs && B.beforeInfo !== false, id + ': in the settings buttons, before ⓘ'); ok(Math.abs(B.w - B.nw) < 1 && Math.abs(B.h - B.nh) < 1 && Math.abs(B.top - B.ntop) < 2, id + `: the size and row of its neighbours (${B.w}×${B.h} against ${B.nw}×${B.nh})`); }
        else ok(!B.inPrefs, id + ': a round button where the page has no settings buttons');
        ok(/QR/.test(B.title), id + ': titled: ' + B.title);
        ok(B.sw <= B.cw + 1, id + `: no sideways scroll (${B.sw} in ${B.cw})`);
        ok(B.foot, id + ': the footer names the co-authors');
        await page.click('#btn-qr'); await page.waitForTimeout(150);
        const want = pub(path) + (B.hash && B.hash !== '#' ? B.hash : ''); const got = await decode(page); ok(got === want, id + ': the code reads ' + got + ', the page is at ' + want);   /* a page that opens on a tab keeps it */
        const sz = await page.evaluate(() => { const r = document.querySelector('.rzsh-qr').getBoundingClientRect(); return Math.min(r.width, r.height) / Math.min(innerWidth, innerHeight); });
        ok(sz > 0.55, id + ': the code is large: ' + sz.toFixed(2) + ' of the screen');
        await page.keyboard.press('Escape'); ok(await page.evaluate(() => document.querySelector('.rzsh-ov').hidden && document.activeElement.id === 'btn-qr'), id + ': Esc closes and the focus is back on the button');
        ok(errs.length === 0, id + ': console free of errors: ' + errs.join(' ; '));
        await ctx.close();
      }
    }

    group('Explorer inside a page: the Lab on its open tab, and no button of its own');
    for (const [path, tab, want, wantTitle] of [
      ['SEAA4333-RCD2/07-columns-1/index.html', '3d', 'SEAA4333-RCD2/labs/column.html#3d', /Column Lab · Tab 7 · 3D model/],
      ['SEAA4333-RCD2/13-retaining-walls-1/index.html', null, 'SEAA4333-RCD2/labs/retaining-wall.html', /Retaining Wall Lab/],
      ['SEAA4243-FEM/02-heat-transfer-2/index.html', null, 'SEAA4243-FEM/labs/heat.html', /./],
      ['Research-NURBS-Meshfree/01-foundations/index.html', null, 'Research-NURBS-Meshfree/labs/rk-bspline.html', /./]]){
      const { ctx, page, errs } = await open(b, { width: 1440, height: 900 });
      await page.goto(`${BASE}/${path}#lab`); await page.waitForTimeout(800);
      await page.evaluate(() => { const f = document.getElementById('labframe'); if (f) f.scrollIntoView(); });
      await page.waitForFunction(() => { const f = document.getElementById('labframe'); try { return f && f.contentDocument && f.contentDocument.readyState === 'complete' && f.contentWindow.location.href !== 'about:blank'; } catch (e) { return false; } }, null, { timeout: 20000 });
      if (tab){ await page.evaluate(t => { document.getElementById('labframe').contentWindow.location.hash = t; }, tab); await page.waitForTimeout(800); }
      ok(await page.evaluate(() => !document.getElementById('labframe').contentDocument.getElementById('btn-qr')), path + ': no button inside the frame');
      await page.click('#btn-qr'); await page.waitForTimeout(150);
      const got = await decode(page), cap = await page.evaluate(() => document.getElementById('rzsh-t').textContent);
      ok(got && got.split('#')[0] === pub(want).split('#')[0] && (!tab || got === pub(want)), path + ': the code reads the Lab: ' + got);
      ok(wantTitle.test(cap), path + ': the card names it: ' + cap);
      ok(errs.length === 0, path + ': console free of errors: ' + errs.join(' ; '));
      await ctx.close();
    }

    group('Malay, the dark theme, closing, a tab in the address');
    { const { ctx, page, errs } = await open(b, { width: 1280, height: 860 }, { lang: 'ms', theme: 'dark' });
      await page.goto(`${BASE}/SEAA4333-RCD2/07-columns-1/index.html#notes-n4`); await page.waitForTimeout(600);
      ok(/Kod QR/.test(await page.getAttribute('#btn-qr', 'title')), 'Malay title on the button');
      ok(/pengarang bersama dan Universiti Teknologi Malaysia/.test(await page.evaluate(() => document.querySelector('footer').innerText)), 'Malay footer names the co-authors');
      await page.click('#btn-qr'); await page.waitForTimeout(150);
      const T = await page.evaluate(() => ({k: document.querySelector('.rzsh-k').textContent, b: [...document.querySelectorAll('.rzsh-b button')].map(x => x.textContent).join('|'), bg: getComputedStyle(document.querySelector('.rzsh-card')).backgroundColor}));
      ok(/Imbas/.test(T.k) && /Salin pautan/.test(T.b) && /Tutup/.test(T.b), 'the card in Malay: ' + JSON.stringify(T));
      ok(T.bg === 'rgb(255, 255, 255)', 'black on white on the dark theme: ' + T.bg);
      ok(await decode(page) === SITE + 'SEAA4333-RCD2/07-columns-1/#notes-n4', 'the section after # is kept');
      await page.mouse.click(5, 5); ok(await page.evaluate(() => document.querySelector('.rzsh-ov').hidden), 'a click outside the card closes it');
      await page.click('#btn-qr'); await page.click('.rzsh-b button.pri'); ok(await page.evaluate(() => document.querySelector('.rzsh-ov').hidden), 'Close closes it');
      await page.goto(`${BASE}/SEAA4333-RCD2/07-columns-1/index.html?endpoint=x#start`); await page.waitForTimeout(500); await page.click('#btn-qr'); await page.waitForTimeout(150);
      ok(await decode(page) === SITE + 'SEAA4333-RCD2/07-columns-1/#start', 'a ?query is dropped');
      ok(errs.length === 0, 'console free of errors: ' + errs.join(' ; '));
      await ctx.close(); }

    group('after review: addresses of local copies, a Lab still loading, keys, a phone held sideways, the hub, the screen guide');
    { const { ctx, page, errs } = await open(b, { width: 1280, height: 860 });
      await page.goto(`${BASE}/SEAA4333-RCD2/07-columns-1/index.html#start`); await page.waitForTimeout(500);
      const C = await page.evaluate(() => [
        'file:///C:/Users/razin/Research/My_Lectures/index.html', 'file:///C:/Users/razin/Research/My_Lectures/SEAA4333-RCD2/07-columns-1/index.html#t2',
        'file:///home/razin/SEAA4333%20notes/My_Lectures/SEAA4243-FEM/labs/heat.html', 'http://localhost:8000/SEAA3012-CE-Lab-II/',
        'https://razinutm.github.io/My_Lectures/SEAA4333-RCD2/index.html', 'https://razinutm.github.io/My_Lectures/', 'http://127.0.0.1:5500/index.html',
        'file:///d/Research/My_Lectures-main/Research-NURBS-Meshfree/01-foundations/index.html#notes'].map(u => RZShare.canon(u)));
      const W = ['', 'SEAA4333-RCD2/07-columns-1/#t2', 'SEAA4243-FEM/labs/heat.html', 'SEAA3012-CE-Lab-II/', 'SEAA4333-RCD2/', '', '', 'Research-NURBS-Meshfree/01-foundations/#notes'].map(x => SITE + x);
      C.forEach((c, i) => ok(c === W[i], 'public address of a local copy: ' + c + ' (want ' + W[i] + ')'));
      await page.evaluate(() => RZ.show('slides')); await page.waitForTimeout(500);
      const sl0 = await page.evaluate(() => (document.getElementById('svscrub') || {}).value);
      await page.click('#btn-qr'); for (const k of ['ArrowRight', 'PageDown', ' ', '/']) await page.keyboard.press(k);
      const K = await page.evaluate(() => ({sl: (document.getElementById('svscrub') || {}).value, open: !document.querySelector('.rzsh-ov').hidden, inCard: !!document.activeElement.closest('.rzsh-ov') || document.activeElement.id === 'btn-qr'}));
      ok(K.sl === sl0, 'keys pressed with the card open do not turn the slide behind it: ' + sl0 + ' → ' + K.sl);
      ok(!K.open || K.inCard, 'the focus does not leave the card for the page (/ is the search key)');
      if (K.open) await page.keyboard.press('Escape');
      await page.evaluate(() => window.RZAnnotate && RZAnnotate.on()); await page.waitForTimeout(200);
      const anOn = await page.evaluate(() => { const c = document.querySelector('.rzan-cv'); return !!c && !c.hidden; });
      await page.evaluate(() => RZShare.open()); await page.waitForTimeout(200);
      const anOff = await page.evaluate(() => { const c = document.querySelector('.rzan-cv'); return !document.querySelector('.rzsh-ov').hidden && (!c || c.hidden); });
      ok(anOn && anOff, 'opening the card puts the annotation toolbar away (on before: ' + anOn + ', away after: ' + anOff + ')');
      await page.keyboard.press('Escape'); ok(await page.evaluate(() => document.querySelector('.rzsh-ov').hidden), 'one Esc closes the card');
      ok(errs.length === 0, 'console free of errors: ' + errs.join(' ; ')); await ctx.close(); }
    for (const path of ['SEAA4333-RCD2/07-columns-1/index.html', 'SEAA4243-FEM/02-heat-transfer-2/index.html', 'Research-NURBS-Meshfree/01-foundations/index.html']){
      const { ctx, page, errs } = await open(b, { width: 1280, height: 860 });
      await page.route('**/labs/*.html', async r => { await new Promise(res => setTimeout(res, 6000)); try { await r.continue(); } catch (e) {} });
      await page.goto(`${BASE}/${path}#lab`); await page.waitForTimeout(700);
      await page.evaluate(() => { const f = document.getElementById('labframe'); if (f) f.scrollIntoView(); }); await page.waitForTimeout(300);
      const still = await page.evaluate(() => { try { return document.getElementById('labframe').contentWindow.location.href; } catch (e) { return 'x'; } });
      await page.click('#btn-qr'); await page.waitForTimeout(150); const got = await decode(page), cap = await page.evaluate(() => document.getElementById('rzsh-t').textContent);
      ok(/about:/.test(still) ? (/\/labs\/[a-z-]+\.html/.test(got || '') && cap.length > 0) : true, path + ': a Lab still loading gives its own address and name: ' + got + ' | ' + cap + ' (frame ' + still + ')');
      await page.unroute('**/labs/*.html'); await ctx.close(); }
    for (const vp of [{ width: 740, height: 360 }, { width: 800, height: 360 }, { width: 640, height: 360 }]){
      const { ctx, page } = await open(b, vp); await page.goto(`${BASE}/SEAA4333-RCD2/index.html`); await page.waitForTimeout(500); await page.click('#btn-qr'); await page.waitForTimeout(150);
      const R = await page.evaluate(() => [...document.querySelectorAll('.rzsh-b button, .rzsh-qr')].map(e => { const r = e.getBoundingClientRect(); return r.bottom <= innerHeight + 1 && r.top >= -1; }));
      ok(R.every(Boolean), `${vp.width}×${vp.height}: the code and the buttons stay on screen`); ok(!!(await decode(page)), `${vp.width}×${vp.height}: the smaller code still reads`); await ctx.close(); }
    for (const [hub, vp] of [['index.html', { width: 360, height: 640 }], ['index.html', { width: 390, height: 844 }], ['SEAA3012-CE-Lab-II/index.html', { width: 360, height: 640 }]]){
      const { ctx, page } = await open(b, vp); await page.goto(`${BASE}/${hub}`); await page.waitForTimeout(400); await page.evaluate(() => window.scrollTo(0, 1e6)); await page.waitForTimeout(200);
      const cov = await page.evaluate(() => { const r = document.getElementById('btn-qr').getBoundingClientRect(); return [...document.querySelectorAll('main p, main li, main a, main h1')].filter(e => { const q = e.getBoundingClientRect(); return q.width && q.left < r.right && r.left < q.right && q.top < r.bottom && r.top < q.bottom; }).map(e => e.textContent.slice(0, 40)); });
      ok(cov.length === 0, `${hub} ${vp.width}×${vp.height}: the round button covers no text: ` + cov.join(' | ')); await ctx.close(); }
    for (const path of ['SEAA4333-RCD2/07-columns-1/index.html', 'SEAA4333-RCD2/index.html', 'SEAA4243-FEM/01-heat-transfer-1/index.html', 'SEAA4243-FEM/index.html', 'SEAA3012-CE-Lab-II/S2-influence-lines/index.html']){
      const { ctx, page } = await open(b, { width: 1280, height: 860 }); await page.goto(`${BASE}/${path}`); await page.waitForTimeout(500);
      const g = await page.evaluate(() => { const t = document.documentElement.innerHTML; return /a QR code that opens this page on a phone/.test(t) && /kod QR untuk membuka halaman ini di telefon/.test(t); });
      ok(g, path + ': the screen guide names the QR button, in English and Malay'); await ctx.close(); }
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + (e && e.stack || e)); }
  await b.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`);
  process.exit(fails ? 1 : 0);
})();
