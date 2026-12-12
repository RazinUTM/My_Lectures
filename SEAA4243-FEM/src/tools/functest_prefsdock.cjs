#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the settings buttons that stay in reach (12 Dec 2026): when the header scrolls away, its button
   group (BM/EN, theme, text size, QR, ⓘ) moves into the sticky tab bar, or into a small holder at the top right on a
   page without one, and comes back when the header returns. The block is the same text in SEAA4243-FEM/shared/course.js
   (source of record), SEAA4333-RCD2/shared/course.js and the Lab S2 engine, so this one test covers the three courses.
     cd My_Lectures && python3 -m http.server 8765 &
     NODE_PATH=$(npm root -g) node SEAA4243-FEM/src/tools/functest_prefsdock.cjs http://localhost:8765
   For each page, at 1440 px and 390 px, light and dark: at the top the group is in the header; scrolled down it is in
   the dock, every button whole on screen, 30 × 30 and not covered, the tab bar and the header keep their size, there is
   no sideways scroll; each button still works from the dock (language, theme, text size round the four steps, the
   screen guide, the QR code on wide screens); Short notes opens from the tab bar; back at the top the group returns. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGES = ['SEAA4243-FEM/06-ansys-demo/', 'SEAA4243-FEM/1d-01-bar-1/', 'SEAA4243-FEM/', 'SEAA4333-RCD2/05-frame-analysis-3/', 'SEAA4333-RCD2/01-staircases-1/', 'SEAA4333-RCD2/', 'SEAA3012-CE-Lab-II/S2-influence-lines/'];
let total = 0, fails = 0;
const ok = (c, what) => { total++; if (!c) { fails++; console.log('   FAIL ' + what); } };
const click = async (page, sel, tag) => { try { await page.click(sel, { timeout: 5000 }); return true; } catch (e) { const why = await page.evaluate(s => { const b = document.querySelector(s); if (!b) return 'missing'; const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return 'at ' + [r.left, r.top, r.width, r.height].map(Math.round) + ' covered by ' + (e ? e.tagName + '.' + e.className : 'nothing') + ' docked=' + document.documentElement.classList.contains('prefs-docked'); }, sel); ok(false, `${tag}: could not click ${sel}: ${why}`); return false; } };
const STATE = () => { const g = document.querySelector('.prefs'), h = document.documentElement, nav = document.getElementById('navwrap'), tools = document.querySelector('#hdr .tools');
  const btns = [...g.querySelectorAll('button')].filter(b => b.getBoundingClientRect().width > 0);
  const whole = btns.every(b => { const r = b.getBoundingClientRect(); if (r.top < 0 || r.left < 0 || r.bottom > innerHeight || r.right > innerWidth) return false; const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e && (e === b || b.contains(e)); });
  const sizes = btns.every(b => { const r = b.getBoundingClientRect(); return Math.abs(r.width - 30) < 0.6 && Math.abs(r.height - 30) < 0.6; });
  const bar = nav && nav.querySelector('.prog .bar');
  return { docked: h.classList.contains('prefs-docked'), inDock: !!g.closest('.prefs-dock'), inHeader: !!g.closest('#hdr'), ph: !!document.querySelector('#hdr .prefs-ph'), n: btns.length, whole, sizes,
    navH: nav ? nav.getBoundingClientRect().height : 0, toolsW: tools ? tools.getBoundingClientRect().width : 0, hdrH: document.getElementById('hdr').getBoundingClientRect().height,
    bar: bar ? bar.getBoundingClientRect().width : -1, pad: nav ? nav.querySelector('.prog').style.paddingRight : '', wide: document.documentElement.scrollWidth <= innerWidth + 1,
    lang: h.getAttribute('lang') + '/' + (h.dataset.lang || ''), theme: h.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'), font: (h.style.getPropertyValue('--font-scale') || getComputedStyle(h).getPropertyValue('--font-scale')).trim() }; };

(async () => {
  const browser = await chromium.launch();
  try {
    for (const theme of ['light', 'dark']) for (const [w, h] of [[1440, 900], [390, 844]]) {
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, colorScheme: theme, isMobile: w < 500, hasTouch: w < 500 }), page = await ctx.newPage(), errs = [];
      page.on('pageerror', e => errs.push(e.message));
      await page.route(u => !u.href.startsWith(BASE), r => r.abort());
      for (const P of PAGES) {
        const tag = `${P.replace(/\/$/, '') || 'home'} @${w} ${theme}`;
        await page.goto(BASE + '/' + P + 'index.html'); await page.waitForTimeout(400);
        await page.evaluate(() => { if (window.RZ && RZ.show && document.getElementById('v-notes')) RZ.show('notes'); scrollTo(0, 0); }); await page.waitForTimeout(250);
        const top = await page.evaluate(STATE);
        ok(top.inHeader && !top.docked && !top.ph && top.n >= 4 && top.sizes, `${tag}: at the top the ${top.n} buttons are in the header, 30 × 30`);
        const H = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
        if (H < 400) { ok(true, `${tag}: page too short to scroll (${H} px)`); continue; }
        await page.evaluate(y => scrollTo(0, y), Math.min(1600, Math.round(H / 2))); await page.waitForTimeout(250);
        const d = await page.evaluate(STATE);
        ok(d.docked && d.inDock && d.ph && d.n === top.n, `${tag}: scrolled down, the group is in the dock (${d.n} buttons)`);
        ok(d.whole && d.sizes, `${tag}: every docked button is whole on screen, 30 × 30 and not covered`);
        ok(Math.abs(d.navH - top.navH) < 0.6 && Math.abs(d.toolsW - top.toolsW) < 0.6 && Math.abs(d.hdrH - top.hdrH) < 0.6 && d.wide, `${tag}: nothing moves: tab bar ${top.navH}→${d.navH}, header ${top.hdrH}→${d.hdrH}, tools ${top.toolsW}→${d.toolsW}; no sideways scroll`);
        if (d.bar >= 0) ok(d.bar > 60, `${tag}: the progress bar stays readable beside the dock (${Math.round(d.bar)} px)`);
        // each button, clicked in the dock
        const b0 = await page.evaluate(STATE);
        await click(page, '.prefs-dock #btn-lang', tag); await page.waitForTimeout(150); const l1 = (await page.evaluate(STATE)).lang;
        await click(page, '.prefs-dock #btn-lang', tag); await page.waitForTimeout(150); const l2 = (await page.evaluate(STATE)).lang;
        ok(l1 !== b0.lang && l2 === b0.lang, `${tag}: language from the dock: ${b0.lang} → ${l1} → ${l2}`);
        await click(page, '.prefs-dock #btn-theme', tag); await page.waitForTimeout(150); const t1 = (await page.evaluate(STATE)).theme;
        await click(page, '.prefs-dock #btn-theme', tag); await page.waitForTimeout(150); const t2 = (await page.evaluate(STATE)).theme;
        ok(t1 && t1 !== b0.theme && t2 === b0.theme, `${tag}: theme from the dock: ${b0.theme} → ${t1} → ${t2}`);
        const fs = []; for (let i = 0; i < 4; i++) { await click(page, '.prefs-dock #btn-font', tag); await page.waitForTimeout(120); fs.push((await page.evaluate(STATE)).font); }
        ok(new Set(fs).size === 4 && fs[3] === b0.font, `${tag}: text size from the dock goes round the four steps: ${b0.font} → ${fs.join(' → ')}`);
        const still = await page.evaluate(STATE);
        ok(still.docked && still.whole, `${tag}: after the clicks the group is still docked and whole on screen`);
        await click(page, '.prefs-dock #btn-info', tag); await page.waitForTimeout(300);
        const gOpen = await page.evaluate(() => { const b = document.getElementById('btn-info'), id = b.getAttribute('aria-controls'), el = id && document.getElementById(id);
          return b.getAttribute('aria-expanded') === 'true' || !!(el && el.getBoundingClientRect().height > 0 && !el.hidden) || !!document.querySelector('dialog[open], .sguide.open, .sg-overlay:not([hidden])'); });
        await page.keyboard.press('Escape'); await page.waitForTimeout(300);
        ok(gOpen, `${tag}: ⓘ opens the screen guide from the dock`);
        const qrVis = await page.evaluate(() => { const q = document.getElementById('btn-qr'); return !!q && q.getBoundingClientRect().width > 0; });
        if (qrVis && w > 600) {
          await click(page, '.prefs-dock #btn-qr', tag); await page.waitForTimeout(300);
          const open = await page.evaluate(() => { const o = document.querySelector('.rzsh-ov'); return !!o && !o.hidden && o.getBoundingClientRect().height > 0; });
          await page.keyboard.press('Escape'); await page.waitForTimeout(300);
          const back = await page.evaluate(() => { const o = document.querySelector('.rzsh-ov'); return (!o || o.hidden) && document.activeElement && document.activeElement.id === 'btn-qr'; });
          ok(open && back, `${tag}: the QR code opens from the dock, Esc closes it and the focus returns to its button`);
        }
        const sn = await page.evaluate(() => { const b = document.getElementById('snbtn'); if (!b) return null; const r = b.getBoundingClientRect(); return { inBar: !!b.closest('#navwrap'), vis: r.top >= 0 && r.bottom <= innerHeight && r.width > 0 }; });
        if (sn) {
          ok(sn.inBar && sn.vis, `${tag}: Short notes is in the tab bar and on screen while scrolled`);
          await click(page, '#snbtn', tag); await page.waitForTimeout(300);
          const exp = await page.evaluate(() => document.getElementById('snbtn').getAttribute('aria-expanded'));
          await page.keyboard.press('Escape'); await page.waitForTimeout(300);
          if ((await page.evaluate(() => document.getElementById('snbtn').getAttribute('aria-expanded'))) === 'true') { await click(page, '#snbtn', tag); await page.waitForTimeout(200); }
          ok(exp === 'true', `${tag}: Short notes opens from the tab bar`);
        }
        await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(250);
        const back = await page.evaluate(STATE);
        ok(back.inHeader && !back.docked && !back.ph && back.pad === '', `${tag}: back at the top the group returns to the header`);
      }
      ok(!errs.length, `@${w} ${theme}: no page errors: ${errs.slice(0, 3).join(' | ')}`);
      await ctx.close();
    }
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
