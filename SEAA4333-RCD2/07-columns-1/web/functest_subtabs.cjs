#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the sub-tabs of the Unit 7 page (shared/subtabs.js, shared/subtabs.css): the Notes show one
   section at a time and the Examples one example at a time, with a row of buttons under the tab bar.

   How to call it. Serve the repository first, then run the test against that address:
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/07-columns-1/web/functest_subtabs.cjs http://localhost:8765 [folder for screenshots]
   It prints one line per group of checks and ends with the number of failures (exit code 1 if any).

   What it checks, on a phone (390 px) and on a desktop (1440 px):
   - the row: a button per section and All, directly under the tab bar, staying there while the page scrolls;
     on the phone every button is in sight without scrolling the row;
   - one section on screen; a button, Previous and Next change it, land on its heading just under the two
     bars, and the address follows; the page is several times shorter than with every section shown;
   - everything of the engine that goes to a place still arrives, also when that place is in a section that
     is not on screen: the contents list, a typed address, Dr RJ's Go to, the search box, "Back to Notes" from
     the Explorer, a deep link on a fresh load;
   - the choice survives a reload; All shows the whole tab as before; printing shows every section;
   - an example reached by its button or by Previous / Next opens with its steps hidden; the example on screen,
     a reload and All leave the steps as they are;
   - a section marked as read shows on its button; Bahasa Melayu; the screen guide names the row;
   - the ink of the annotation toolbar stays with the section it was written on;
   - no sideways scroll of the page, also at the largest text size; no page errors. */
const { chromium } = require('playwright');
const path = require('path');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, ''), SHOTS = process.argv[3] || '';
const PAGE = BASE + '/SEAA4333-RCD2/07-columns-1/index.html';
let fails = 0, total = 0;
const ok = (cond, what) => { total++; if (!cond){ fails++; console.log('   FAIL ' + what); } };
const group = name => console.log('· ' + name);
const NOTES = ['n1', 'n2', 'n3', 'n4', 'n5', 'n6'], EXS = ['x1', 'x2', 'x3'];

async function open(browser, hash, opt = {}){
  const phone = (opt.vp || {}).width < 700;
  const ctx = await browser.newContext({ viewport: opt.vp || { width: 1440, height: 900 }, isMobile: phone, hasTouch: phone });
  await ctx.addInitScript(p => { try { if (!localStorage.getItem('seaa4333-prefs')) localStorage.setItem('seaa4333-prefs', JSON.stringify(p)); } catch (e) {} }, opt.prefs || { lang: 'en', theme: 'light' });
  const page = await ctx.newPage(), errs = [];
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push(m.text()); });
  page.on('pageerror', e => errs.push('page error: ' + e.message));
  await page.goto(PAGE + (hash ? '#' + hash : '')); await page.waitForFunction(() => window.RZSubtabs && window.RZ); await page.waitForTimeout(500);
  return { ctx, page, errs };
}
// what is on screen: the sections shown, the two bars, the first heading shown, the address
const state = page => page.evaluate(() => {
  const v = document.querySelector('.view:not([hidden])'), bar = v.querySelector(':scope > .subnav'), nav = document.getElementById('navwrap').getBoundingClientRect();
  const shown = [...v.querySelectorAll('section.nsec, section.xsec')].filter(s => s.offsetHeight > 0), h = shown[0] && shown[0].querySelector('h2'), b = bar && bar.getBoundingClientRect();
  return { view: v.getAttribute('data-view'), shown: shown.map(s => s.id), hash: location.hash, navBottom: nav.bottom, barTop: b ? b.top : null, barBottom: b ? b.bottom : null,
           h2: h ? h.getBoundingClientRect().top : null, doc: document.documentElement.scrollHeight, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
           cur: bar ? (bar.querySelector('.sc[aria-current="true"]') || {}).dataset?.id : null, y: scrollY };
});
const under = s => s.h2 !== null && s.h2 >= s.barBottom - 1 && s.h2 <= s.barBottom + 60;      // the heading sits just under the two bars
const stuck = s => Math.abs(s.barTop - s.navBottom) <= 2;

(async () => {
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});

  for (const [name, vp] of [['phone 390 px', { width: 390, height: 844 }], ['desktop 1440 px', { width: 1440, height: 900 }]]){
    const phone = vp.width < 700;
    let { ctx, page, errs } = await open(browser, 'notes', { vp });

    group(name + ': the row of the Notes');
    let s = await state(page);
    const row = await page.evaluate(() => { const bar = document.querySelector('#v-notes > .subnav'), cs = [...bar.querySelectorAll('.sc')];
      return { ids: cs.map(c => c.dataset.id), labels: cs.map(c => c.innerText.trim()), fits: bar.scrollWidth <= bar.clientWidth + 1, first: bar.previousElementSibling === null,
               small: cs.filter(c => c.getBoundingClientRect().height < 34).length, title: cs.filter(c => c.getAttribute('aria-current') === 'true').map(c => c.querySelector('.st').offsetWidth > 0)[0] }; });
    ok(row.ids.join() === NOTES.concat('all').join(), 'a button per section and All: ' + row.ids.join(' '));
    ok(row.labels[0].startsWith('§1') && row.labels[6] === 'All', 'labels: ' + row.labels.join(' | '));
    ok(row.first && s.barTop >= s.navBottom && s.barTop - s.navBottom < 16, 'the row is the first thing under the tab bar (gap ' + Math.round(s.barTop - s.navBottom) + ' px)');
    ok(row.small === 0, 'every button is at least 34 px high');
    ok(phone ? (row.fits && !row.title) : row.title, phone ? 'phone: all buttons in sight, the current one shows its number only' : 'desktop: the current button shows its title');
    ok(s.shown.join() === 'n1' && s.cur === 'n1', 'one section on screen at the start: ' + s.shown.join());
    const oneLen = s.doc;

    group(name + ': a button, Next and Previous');
    await page.click('#v-notes > .subnav .sc[data-id="n3"]'); await page.waitForTimeout(350); s = await state(page);
    ok(s.shown.join() === 'n3' && s.hash === '#notes-n3' && s.cur === 'n3', '§3: shown ' + s.shown.join() + ', address ' + s.hash);
    ok(under(s) && stuck(s), '§3 starts just under the bars (heading at ' + Math.round(s.h2) + ', bars end at ' + Math.round(s.barBottom) + ')');
    await page.evaluate(() => window.scrollBy(0, 900)); await page.waitForTimeout(250); s = await state(page);
    ok(stuck(s), 'the row stays under the tab bar while the section scrolls');
    if (SHOTS) await page.screenshot({ path: path.join(SHOTS, 'subtabs-' + (phone ? 'phone' : 'desktop') + '-notes.png') });
    await page.evaluate(() => document.querySelector('#v-notes .subpn').scrollIntoView({ block: 'center' })); await page.waitForTimeout(200);
    const pn = await page.evaluate(() => [...document.querySelectorAll('#v-notes .subpn button')].map(b => b.dataset.id + ':' + b.innerText.replace(/\s+/g, ' ').trim()));
    ok(pn.length === 2 && pn[0].startsWith('n2:PREVIOUS SECTION §2') && pn[1].startsWith('n4:NEXT SECTION §4'), 'under §3: ' + pn.join(' | '));
    await page.click('#v-notes .subpn .pnext'); await page.waitForTimeout(350); s = await state(page);
    ok(s.shown.join() === 'n4' && s.hash === '#notes-n4' && under(s), 'Next: §4 from its heading');
    await page.click('#v-notes .subpn .pprev'); await page.waitForTimeout(350); s = await state(page);
    ok(s.shown.join() === 'n3' && under(s), 'Previous: back to §3');
    await page.click('#v-notes > .subnav .sc[data-id="n1"]'); await page.waitForTimeout(300);
    const ends1 = await page.evaluate(() => [...document.querySelectorAll('#v-notes .subpn button')].map(b => b.className));
    await page.click('#v-notes > .subnav .sc[data-id="n6"]'); await page.waitForTimeout(300);
    const ends6 = await page.evaluate(() => [...document.querySelectorAll('#v-notes .subpn button')].map(b => b.className));
    ok(ends1.join() === 'pnext' && ends6.join() === 'pprev', 'the first section has only Next, the last only Previous');
    await page.focus('#v-notes > .subnav .sc[data-id="n6"]'); await page.keyboard.press('ArrowLeft'); await page.waitForTimeout(250); s = await state(page);
    ok(s.shown.join() === 'n5', 'the arrow keys move along the row');

    group(name + ': the engine still arrives, also in a section that is not on screen');
    await page.click('#v-notes > .subnav .sc[data-id="n1"]'); await page.waitForTimeout(250);
    await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(150);
    await page.click('#v-notes .toc a[data-toc="n6"]'); await page.waitForTimeout(900); s = await state(page);
    ok(s.shown.join() === 'n6' && s.cur === 'n6' && under(s), 'the contents list: §6 (' + s.shown.join() + ', heading at ' + Math.round(s.h2 || -1) + ')');
    await page.evaluate(() => { location.hash = '#notes-n2'; }); await page.waitForTimeout(900); s = await state(page);
    ok(s.shown.join() === 'n2' && under(s), 'a typed address #notes-n2');
    const box = await page.evaluate(() => { const b = document.querySelector('#v-notes .nsec#n4 aside.try'); return b ? b.id : ''; });
    await page.evaluate(id => window.RZ.goTo('notes', id), box); await page.waitForTimeout(900); s = await state(page);
    const boxTop = await page.evaluate(id => document.getElementById(id).getBoundingClientRect().top, box);
    ok(box && s.shown.join() === 'n4' && s.hash === '#notes-' + box && boxTop >= s.barBottom - 1 && boxTop < 400, 'Dr RJ Go to a box inside §4 (' + box + ' at ' + Math.round(boxTop) + ')');
    await page.evaluate(() => window.RZ.goTo('examples', 'x2')); await page.waitForTimeout(900); s = await state(page);
    ok(s.view === 'examples' && s.shown.join() === 'x2' && under(s), 'Go to Example 2: only Example 2, from its heading');
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.fill('#hq', 'slenderness ratio'); await page.waitForTimeout(250);
    const hit = await page.evaluate(() => { const bs = [...document.querySelectorAll('#hres button')], i = bs.findIndex(b => /^notes\s+5\./i.test(b.innerText)); if (i >= 0) bs[i].click(); return i >= 0 ? bs[i].innerText.replace(/\s+/g, ' ').slice(0, 60) : ''; });
    await page.waitForTimeout(900); s = await state(page);
    ok(hit && s.view === 'notes' && s.shown.join() === 'n5' && under(s), 'the search box: "' + hit + '" opens §5');
    if (!phone){
      await page.click('#v-notes > .subnav .sc[data-id="n4"]'); await page.waitForTimeout(250);
      await page.evaluate(id => { const b = document.querySelector('#' + id + ' button[data-try], #' + id + ' .trygo, #' + id + ' button'); b.click(); }, box); await page.waitForTimeout(700);
      const inLab = (await state(page)).view;
      await page.evaluate(() => window.RZSubtabs.show('notes', 'n1'));              // the choice changes while the Explorer is on screen
      const quiet = await page.evaluate(() => location.hash);
      await page.click('#v-lab .tryback button'); await page.waitForTimeout(900); s = await state(page);
      ok(inLab === 'lab' && !/notes/.test(quiet) && s.view === 'notes' && s.shown.join() === 'n4', '"Back to Notes" from the Explorer returns to §4 (' + inLab + ' -> ' + s.view + ' ' + s.shown.join() + ')');
    }

    group(name + ': read mark, All, reload, print');
    await page.click('#v-notes > .subnav .sc[data-id="n3"]'); await page.waitForTimeout(250);
    await page.evaluate(() => document.querySelector('#n3 .readck input').click()); await page.waitForTimeout(250);
    ok(await page.evaluate(() => document.querySelector('#v-notes > .subnav .sc[data-id="n3"]').classList.contains('isread') && /1\/6/.test(document.querySelector('#t-notes').textContent)), 'a section marked as read shows on its button and in the tab badge');
    await page.evaluate(() => document.querySelector('[data-nmode="key"]').click()); await page.waitForTimeout(200);
    ok((await state(page)).shown.join() === 'n3', '"Key points only" keeps the one section');
    await page.evaluate(() => document.querySelector('[data-nmode="full"]').click());
    await page.click('#v-notes > .subnav .sc.all'); await page.waitForTimeout(350); s = await state(page);
    ok(s.shown.join() === NOTES.join() && s.hash === '#notes' && s.cur === 'all', 'All: every section, address ' + s.hash);
    ok(await page.evaluate(() => document.querySelector('#v-notes .subpn').offsetHeight === 0) && s.doc > 2.5 * oneLen, 'All: no Previous/Next; the page is ' + s.doc + ' px against ' + oneLen + ' px with one section');
    const n3top = await page.evaluate(() => document.querySelector('#n3 h2').getBoundingClientRect().top);
    ok(n3top >= s.barBottom - 1 && n3top <= s.barBottom + 60, 'All keeps the reader at the section that was on screen (§3 at ' + Math.round(n3top) + ')');
    await page.reload(); await page.waitForFunction(() => window.RZSubtabs); await page.waitForTimeout(500);
    ok((await state(page)).shown.length === 6, 'All is kept over a reload');
    await page.click('#v-notes > .subnav .sc[data-id="n2"]'); await page.waitForTimeout(300);
    await page.reload(); await page.waitForFunction(() => window.RZSubtabs); await page.waitForTimeout(500); s = await state(page);
    ok(s.shown.join() === 'n2' && s.hash === '#notes-n2', '§2 is kept over a reload');
    await page.emulateMedia({ media: 'print' });
    ok(await page.evaluate(() => [...document.querySelectorAll('#v-notes .nsec')].every(x => x.offsetHeight > 0) && getComputedStyle(document.querySelector('#v-notes > .subnav')).display === 'none' && getComputedStyle(document.querySelector('#v-notes .subpn')).display === 'none'), 'print: every section, no row, no Previous/Next');
    await page.emulateMedia({ media: 'screen' });

    group(name + ': the Examples');
    await page.evaluate(() => window.RZ.show('examples')); await page.waitForTimeout(400); s = await state(page);
    const exrow = await page.evaluate(() => [...document.querySelectorAll('#v-examples > .subnav .sc')].map(c => c.innerText.trim()));
    ok(exrow.join('|') === 'Example 1|Example 2|Example 3|All', 'row: ' + exrow.join(' | '));
    await page.click('#v-examples > .subnav .sc[data-id="x2"]'); await page.waitForTimeout(350); s = await state(page);
    ok(s.shown.join() === 'x2' && s.hash === '#examples-x2' && under(s), 'Example 2 alone, from its heading');
    ok(await page.evaluate(() => { const c = document.getElementById('x2-cs'); return c.offsetHeight > 200 && c.querySelector('.cs-given').offsetHeight > 100; }), 'its calc sheet is drawn');
    const pnx = await page.evaluate(() => [...document.querySelectorAll('#v-examples .subpn button')].map(b => b.innerText.replace(/\s+/g, ' ').trim()));
    ok(/^PREVIOUS EXAMPLE Example 1/.test(pnx[0]) && /^NEXT EXAMPLE Example 3/.test(pnx[1]), 'under it: ' + pnx.join(' | '));
    await page.evaluate(() => { location.hash = '#examples-x1-1-1'; }); await page.waitForTimeout(900); s = await state(page);
    ok(s.shown.join() === 'x1', 'an address inside Example 1 (#examples-x1-1-1) shows Example 1');
    ok(s.sw <= s.cw, 'no sideways scroll of the page (' + s.sw + ' against ' + s.cw + ')');

    group(name + ': screen guide, annotation ink');
    await page.evaluate(() => window.RZ.show('notes')); await page.waitForTimeout(300);
    await page.click('#btn-info'); await page.waitForTimeout(250);
    ok(await page.evaluate(() => [...document.querySelectorAll('#sglist button b')].some(b => b.textContent === 'Sections of this tab')), 'the screen guide lists the row');
    await page.keyboard.press('Escape'); await page.waitForTimeout(200);
    await page.evaluate(() => { const g = document.getElementById('sguide'); if (g && !g.hidden) document.getElementById('btn-info').click(); });
    await page.click('#v-notes > .subnav .sc[data-id="n1"]'); await page.waitForTimeout(300);
    const ink = () => page.evaluate(() => { const c = document.querySelector('canvas.rzan-cv'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 16) if (d[i] > 0) n++; return n; });
    await page.evaluate(() => window.RZAnnotate.on()); await page.waitForTimeout(250);
    const bx = Math.round(vp.width * 0.3), by = Math.round(vp.height * 0.55);
    await page.mouse.move(bx, by); await page.mouse.down(); await page.mouse.move(bx + 80, by + 40, { steps: 6 }); await page.mouse.up(); await page.waitForTimeout(200);
    const drawn = await ink();
    await page.evaluate(() => { window.RZAnnotate.off(); window.RZSubtabs.show('notes', 'n3'); }); await page.waitForTimeout(250);
    await page.evaluate(() => window.RZAnnotate.on()); await page.waitForTimeout(250);
    const other = await ink();
    await page.evaluate(() => { window.RZAnnotate.off(); window.RZSubtabs.show('notes', 'n1'); }); await page.waitForTimeout(250);   // §1 from its heading, as when the line was drawn
    await page.evaluate(() => window.RZAnnotate.on()); await page.waitForTimeout(250);
    const again = await ink();
    await page.evaluate(() => window.RZAnnotate.off());
    ok(drawn > 0 && other === 0, 'ink written on §1 (' + drawn + ' samples) is not on §3 (' + other + ')');
    ok(again > 0 && Math.abs(again - drawn) <= 0.2 * drawn, 'back on §1 its ink is there again (' + again + ' samples, ' + drawn + ' when drawn)');
    ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
    await ctx.close();

    group(name + ': a deep link on a fresh load');
    ({ ctx, page, errs } = await open(browser, 'notes-n5', { vp }));
    s = await state(page);
    ok(s.shown.join() === 'n5' && s.cur === 'n5' && under(s), '#notes-n5 opens §5 from its heading (' + s.shown.join() + ', ' + Math.round(s.h2 || -1) + ')');
    await ctx.close();
    ({ ctx, page, errs } = await open(browser, 'examples-x3', { vp }));
    s = await state(page);
    ok(s.view === 'examples' && s.shown.join() === 'x3', '#examples-x3 opens Example 3');
    await ctx.close();

    group(name + ': an example opens with its steps hidden');
    ({ ctx, page, errs } = await open(browser, 'examples-x1', { vp }));
    const steps = id => page.evaluate(i => { const sec = document.getElementById(i), all = sec.querySelectorAll('.xstep');
      return { open: [...all].filter(e => !e.hidden).length, all: all.length, hide: !sec.querySelector('.xbar .linkbtn').hidden, rev: window.COURSE_API.state.xrev[i] || 0, read: !!window.COURSE_API.state.read[i] }; }, id);
    const chip = (view, id) => page.click('#v-' + view + ' > .subnav .sc[data-id="' + id + '"]').then(() => page.waitForTimeout(350));
    await page.click('#x1 .xbar .btn.ghost'); await page.waitForTimeout(150);
    let x = await steps('x1');
    ok(x.all === 8 && x.open === 8 && x.read, 'Example 1: Show all steps opens its ' + x.all + ' steps and counts it as read');
    await chip('examples', 'x1'); x = await steps('x1');
    ok(x.open === 8, 'pressing the button of the example on screen leaves its steps as they are');
    await chip('examples', 'x2'); await page.click('#x2 .xbar .btn'); await page.click('#x2 .xbar .btn'); await page.waitForTimeout(150);
    ok((await steps('x2')).open === 2, 'Example 2: two steps opened');
    await chip('examples', 'x1'); x = await steps('x1'); s = await state(page);
    ok(s.shown.join() === 'x1' && x.open === 0 && !x.hide && x.rev === 0, 'back on Example 1 by its button: every step hidden again (' + x.open + ' open)');
    ok(x.read && /isread/.test(await page.evaluate(() => document.querySelector('#v-examples > .subnav .sc[data-id="x1"]').className)), 'Example 1 stays counted as read, and its button keeps the tick');
    await page.click('#v-examples .subpn button:last-child'); await page.waitForTimeout(350); x = await steps('x2'); s = await state(page);
    ok(s.shown.join() === 'x2' && x.open === 0 && x.rev === 0, 'Next: Example 2 opens with its steps hidden (' + x.open + ' open)');
    await page.click('#x2 .xbar .btn'); await page.waitForTimeout(100); await page.reload(); await page.waitForFunction(() => window.RZSubtabs && window.RZ); await page.waitForTimeout(400);
    x = await steps('x2');
    ok(x.open === 1, 'a reload keeps the example on screen where the reader was (1 step open)');
    await chip('examples', 'all'); x = await steps('x2');
    ok(x.open === 1, 'All does not fold anything');
    await page.evaluate(() => window.RZ.show('notes')); await page.waitForTimeout(200); await chip('notes', 'n2');
    ok((await state(page)).shown.join() === 'n2', 'the Notes row has nothing to fold and changes section as before');
    ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
    await ctx.close();
  }

  // ------------------------------------------------------------------ Bahasa Melayu, dark, the largest text
  let { ctx, page, errs } = await open(browser, 'notes-n3', { vp: { width: 390, height: 844 }, prefs: { lang: 'ms', theme: 'dark', font: 1.3 } });
  group('phone, Bahasa Melayu, dark, text size 130%');
  const ms = await page.evaluate(() => { const bar = document.querySelector('#v-notes > .subnav'), pn = document.querySelector('#v-notes .subpn');
    return { all: bar.querySelector('.sc.all').innerText.trim(), en: [...bar.querySelectorAll('.en'), ...pn.querySelectorAll('.en')].filter(e => e.offsetParent !== null).length,
             pn: pn.innerText.replace(/\s+/g, ' ').trim(), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
             cur: (r => r.left >= 0 && r.right <= innerWidth)(bar.querySelector('.sc[aria-current="true"]').getBoundingClientRect()) }; });
  ok(ms.all === 'Semua' && ms.en === 0 && /SEKSYEN SEBELUMNYA §2/.test(ms.pn) && /SEKSYEN SETERUSNYA §4/.test(ms.pn), 'Malay words: ' + ms.all + ' · ' + ms.pn.slice(0, 80));
  ok(ms.sw <= ms.cw && ms.cur, 'no sideways scroll of the page at 130%; the current button is in sight');
  await page.evaluate(() => window.RZ.show('examples')); await page.waitForTimeout(300);
  ok(await page.evaluate(() => [...document.querySelectorAll('#v-examples > .subnav .sc')].map(c => c.innerText.trim()).join('|')) === 'Contoh 1|Contoh 2|Contoh 3|Semua', 'the Examples row in Malay');
  ok(errs.length === 0, 'no page errors: ' + errs.join(' | '));
  await ctx.close();
  await browser.close();

  console.log((fails ? 'FAILED: ' + fails + ' of ' : 'passed: ') + total + ' checks');
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
