#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the annotation toolbar (shared/annotate.js) in headless Chromium: the Node port of
   functest_annotate.py, check for check, so that it runs where Python's Playwright is not installed.

     node functest_annotate.cjs                                  Part 1 of this course
     node functest_annotate.cjs --site <course folder> <page>    another page built on the template

   Needs Node with Playwright and its Chromium (NODE_PATH=$(npm root -g) when Playwright is installed globally).
   It serves the course folder itself on a free port. Three screens: a desktop with a mouse (1400 x 900), a tablet
   with touch and a pen (820 x 1180, 2x), and a phone (400 x 800). The checks read the canvas pixels, so "red line
   drawn" means red pixels where the pointer went. A real iPad with an Apple Pencil is not something this test can
   stand in for: touch and pen input are synthesised through the browser's debugging interface. */
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

let args = process.argv.slice(2), SITE = path.resolve(__dirname, '..', '..');
if (args[0] === '--site'){ SITE = path.resolve(args[1]); args = args.slice(2); }
const PAGE = args[0] || '01-heat-transfer-1/index.html';
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.txt': 'text/plain'};
const srv = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0].split('#')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p); if (!f.startsWith(SITE)) { r.writeHead(403); return r.end(); }
  fs.readFile(f, (e, d) => { if (e){ r.writeHead(404); return r.end(); } r.writeHead(200, {'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream'}); r.end(d); });
});
let BASE = '';
const fails = []; let npass = 0;
function check(cond, msg){ if (cond) npass++; else { fails.push(msg); console.log('FAIL ' + msg); } }
const J = o => JSON.stringify(o);

const PROBES = `
window.__cv = () => document.querySelector('.rzan-cv');
window.__k = () => { const c = __cv(); return c.width / c.getBoundingClientRect().width; };
window.__px = (x, y) => { const c = __cv(), k = __k(); return Array.from(c.getContext('2d').getImageData(Math.round(x * k), Math.round(y * k), 1, 1).data); };
window.__count = () => { const c = __cv(), a = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < a.length; i += 4) if (a[i] > 0) n++; return n; };
window.__thick = (x, y0, y1, min = 128) => { const c = __cv(), k = __k(), a = c.getContext('2d').getImageData(Math.round(x * k), Math.round(y0 * k), 1, Math.round((y1 - y0) * k)).data; let n = 0; for (let i = 3; i < a.length; i += 4) if (a[i] > min) n++; return n / k; };
window.__rect = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, r: r.right, b: r.bottom, shown: !e.hidden && e.getClientRects().length > 0 }; };
window.__view = () => { const v = document.querySelector('.view:not([hidden])'); return v ? v.getAttribute('data-view') : ''; };
window.__slide = () => { const s = document.querySelector('.sl.on, .slide.on'); return s ? Array.prototype.indexOf.call(s.parentNode.children, s) : -1; };
`;
const near = (p, rgb, tol = 40) => p[3] > 200 && [0, 1, 2].every(i => Math.abs(p[i] - rgb[i]) <= tol);
const MAGENTA = [255, 31, 192], CYAN = [0, 194, 238];
const glaze = (p, rgb) => p[3] >= 88 && p[3] <= 116 && [0, 1, 2].every(i => Math.abs(p[i] - rgb[i]) <= 22);   // a highlighter: the colour at about 40 %
const RED = [224, 32, 44], BLUE = [20, 99, 214], GREEN = [18, 150, 74], BLACK = [17, 17, 17], WHITE = [255, 255, 255], YELLOW = [246, 196, 0];
const SET = (i, v) => `(v => { const r = document.querySelectorAll('.rzan-size input')[${i}]; r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); })(${v})`;   // 0: thickness, 1: blank page
const PAPER = 'getComputedStyle(__cv()).backgroundColor';
const UNDO = '.rzan-b[data-act="undo"]';
const CAN_UNDO = `!document.querySelector('.rzan-b[data-act="undo"]').disabled`;
const wait = (pg, ms) => pg.waitForTimeout(ms);

async function openPage(b, width, height, touch = false, scale = 1, hash = '#notes'){
  const ctx = await b.newContext({ viewport: { width, height }, hasTouch: touch, deviceScaleFactor: scale });
  const pg = await ctx.newPage(), errs = [];
  pg.on('pageerror', e => errs.push(String(e)));
  await pg.route(u => !u.href.startsWith(BASE), r => /fonts\.googleapis/.test(r.request().url()) ? r.fulfill({ status: 200, contentType: 'text/css', body: '' }) : r.abort());
  await pg.addInitScript(PROBES);
  await pg.goto(BASE + PAGE + hash); await wait(pg, 800);
  return { ctx, pg, errs };
}
async function stroke(pg, x0, y0, x1, y1, steps = 14){ await pg.mouse.move(x0, y0); await pg.mouse.down(); await pg.mouse.move(x1, y1, { steps }); await pg.mouse.up(); await wait(pg, 60); }
async function toggle(pg){ await pg.click('.rzan-toggle'); await wait(pg, 120); }
async function first(pg, ...sels){ for (const s of sels) if (await pg.locator(s).count()) return s; return null; }
const ev = (pg, s) => pg.evaluate(s);

(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); BASE = `http://127.0.0.1:${srv.address().port}/`;
  const b = await chromium.launch();
  try {
    // ================= desktop, mouse =================
    let { ctx, pg, errs } = await openPage(b, 1400, 900); let T = 'desktop';
    const part = await pg.locator('#t-slides').count() > 0;          // a part page (tabs, slides); otherwise a plain page such as the course home
    const bar = await ev(pg, "__rect('.rzan-bar')");
    check(bar && bar.shown && 1400 - bar.r <= 20 && 900 - bar.b <= 20 && bar.w <= 50 && bar.h <= 50, `${T}: only the pencil button shows, in the bottom right corner (${J(bar)})`);
    check(await ev(pg, "!__rect('.rzan-cv').shown && !__rect('.rzan-tools').shown") && await ev(pg, 'window.RZAnnotate.isOn()') === false, `${T}: off at load: canvas and tools hidden`);
    check(await ev(pg, 'document.elementFromPoint(700, 450).className') !== 'rzan-cv', `${T}: off: the page is on top`);
    await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 300); await wait(pg, 250); const y0 = await ev(pg, 'scrollY');
    check(y0 > 0, `${T}: off: the wheel scrolls the page (${y0})`);
    await toggle(pg);
    let cv = await ev(pg, "({ r: __rect('.rzan-cv'), w: __cv().width, h: __cv().height, top: document.elementFromPoint(700, 450).className, pressed: document.querySelector('.rzan-toggle').getAttribute('aria-pressed') })");
    check(cv.r.shown && cv.top === 'rzan-cv' && cv.pressed === 'true' && Math.abs(cv.w - cv.r.w) <= 1 && Math.abs(cv.h - cv.r.h) <= 1 && cv.r.h >= 880, `${T}: on: the canvas covers the page (${J(cv)})`);
    const barOn = await ev(pg, "__rect('.rzan-bar')");
    check(barOn.w > 300 && Math.abs(barOn.r - bar.r) <= 1 && Math.abs(barOn.b - bar.b) <= 1 && barOn.x >= 0, `${T}: on: the tools open to the left of the pencil (${J(barOn)})`);
    // the page takes no input while it is on
    await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 400); await wait(pg, 200);
    for (const k of ['PageDown', 'End', 'ArrowDown']) await pg.keyboard.press(k);          // the focus is still on the pencil button
    await ev(pg, 'document.activeElement.blur()');
    for (const k of ['PageDown', 'Space', 'End', 'ArrowDown', '/', 'ArrowRight', 'PageUp']) await pg.keyboard.press(k);   // no slide on screen here: the paging keys are held back too
    await wait(pg, 250);
    check(await ev(pg, 'scrollY') === y0 && await ev(pg, 'window.RZAnnotate.isOn()') && await ev(pg, 'document.activeElement.tagName') !== 'INPUT', `${T}: on: wheel and keys do not scroll or reach the page (${await ev(pg, 'scrollY')} vs ${y0})`);
    if (part){
      const t = await ev(pg, "__rect('#t-slides')"), v0 = await ev(pg, '__view()');
      await pg.mouse.click(t.x + t.w / 2, t.y + t.h / 2); await wait(pg, 150);
      check(await ev(pg, '__view()') === v0 && v0 === 'notes', `${T}: on: a click where a tab is does not change the view`);
      await pg.click('.rzan-b[data-act="clear"]');
    }
    // drawing: colour, thickness, eraser, undo, clear
    await pg.click('.rzan-c[data-c="red"]'); await ev(pg, SET(0, 6));
    await stroke(pg, 300, 400, 600, 400);
    check(near(await ev(pg, '__px(450, 400)'), RED) && (await ev(pg, '__px(450, 330)'))[3] === 0, `${T}: a red line where the mouse went (${await ev(pg, '__px(450, 400)')})`);
    let th = await ev(pg, '__thick(450, 380, 420)'); check(th >= 4.5 && th <= 7.5, `${T}: thickness 6 draws about 6 px (${th})`);
    for (const [slot, rgb, y] of [['blue', BLUE, 440], ['ink', BLACK, 480], ['yellow', YELLOW, 520], ['green', GREEN, 548]]){
      await pg.click(`.rzan-c[data-c="${slot}"]`); await stroke(pg, 300, y, 600, y);
      check(near(await ev(pg, `__px(450, ${y})`), rgb), `${T}: ${slot} pen draws its colour (${await ev(pg, `__px(450, ${y})`)})`);
      check(await ev(pg, `document.querySelector('.rzan-c[data-c="${slot}"]').getAttribute('aria-pressed')`) === 'true', `${T}: ${slot} is shown as the pen in use`);
    }
    const rg = await ev(pg, "__rect('.rzan-size input')"), bar1 = await ev(pg, "__rect('.rzan-bar')");
    await pg.mouse.click(rg.x + rg.w * 0.88, rg.y + rg.h / 2); await wait(pg, 100);
    const val = parseInt(await ev(pg, "document.querySelector('.rzan-size input').value"), 10), bar2 = await ev(pg, "__rect('.rzan-bar')");
    check(val >= 18 && Math.abs(bar1.x - bar2.x) < 1 && Math.abs(bar1.y - bar2.y) < 1, `${T}: the slider sets the thickness by mouse (${val}) and does not drag the toolbar`);
    await pg.click('.rzan-c[data-c="red"]'); await stroke(pg, 300, 580, 600, 580);
    th = await ev(pg, '__thick(450, 550, 610)'); check(th >= val - 2.5 && th <= val + 2.5, `${T}: thickness ${val} draws about ${val} px (${th})`);
    // the eraser works by object: the line it touches goes as a whole, its neighbours stay
    const n0 = await ev(pg, '__count()');
    await pg.click('.rzan-b[data-act="eraser"]'); await stroke(pg, 450, 386, 450, 412);
    check((await ev(pg, '__px(450, 400)'))[3] === 0 && (await ev(pg, '__px(310, 400)'))[3] === 0 && (await ev(pg, '__px(590, 400)'))[3] === 0 && near(await ev(pg, '__px(340, 440)'), BLUE), `${T}: the eraser removes the whole line it crosses, and only that line`);
    await pg.keyboard.press('Control+z'); await wait(pg, 80);
    check(near(await ev(pg, '__px(450, 400)'), RED) && near(await ev(pg, '__px(310, 400)'), RED) && await ev(pg, '__count()') === n0, `${T}: Ctrl+Z brings the erased line back`);
    await pg.mouse.click(520, 441); await wait(pg, 60);
    check((await ev(pg, '__px(340, 440)'))[3] === 0 && near(await ev(pg, '__px(340, 400)'), RED) && near(await ev(pg, '__px(340, 480)'), BLACK), `${T}: one click with the eraser on a line removes that line`);
    await stroke(pg, 700, 300, 760, 340); check(await ev(pg, '__count()') < n0 && near(await ev(pg, '__px(340, 400)'), RED), `${T}: the eraser on empty space removes nothing more`);
    await stroke(pg, 320, 470, 330, 556, 3);
    let gone = true; for (const y of [480, 520, 548]) if ((await ev(pg, `__px(450, ${y})`))[3] !== 0) gone = false;
    check(gone && near(await ev(pg, '__px(450, 400)'), RED), `${T}: a quick sweep of the eraser removes every line it crosses`);
    for (let i = 0; i < 2; i++) await pg.keyboard.press('Control+z');
    await wait(pg, 80); check(await ev(pg, '__count()') === n0, `${T}: Ctrl+Z twice brings back the sweep and the single line`);
    await pg.click('.rzan-b[data-act="clear"]'); await wait(pg, 60); const empty = await ev(pg, '__count()'); await pg.keyboard.press('Control+z'); await wait(pg, 80);
    check(empty === 0 && await ev(pg, '__count()') === n0, `${T}: Ctrl+Z brings back what Clear all removed`);
    // the blank page behind the ink
    check(await ev(pg, PAPER) === 'rgba(0, 0, 0, 0)' && await ev(pg, "document.querySelectorAll('.rzan-size input')[1].value") === '0', `${T}: the blank page starts at 0%: the canvas is see-through`);
    await ev(pg, SET(1, 100)); const full = await ev(pg, PAPER); await ev(pg, SET(1, 50)); const half = await ev(pg, PAPER);
    check(full === 'rgb(255, 255, 255)' && half === 'rgba(255, 255, 255, 0.5)' && near(await ev(pg, '__px(450, 400)'), RED), `${T}: the blank page is white at 100% and half see-through at 50%, under the ink (${full} / ${half})`);
    const rv = await ev(pg, "__rect('.rzan-pg + input')"), barA = await ev(pg, "__rect('.rzan-bar')");
    await pg.mouse.click(rv.x + rv.w * 0.9, rv.y + rv.h / 2); await wait(pg, 100); const barB = await ev(pg, "__rect('.rzan-bar')");
    const cov = parseInt(await ev(pg, "document.querySelectorAll('.rzan-size input')[1].value"), 10);
    check(cov >= 75 && Math.abs(barA.x - barB.x) < 1 && (await ev(pg, "document.querySelectorAll('.rzan-size input')[1].title")).includes(cov + '%'), `${T}: the blank-page slider works by mouse (${cov}%) and does not drag the toolbar`);
    await ev(pg, SET(1, 0)); check(await ev(pg, PAPER) === 'rgba(0, 0, 0, 0)', `${T}: back at 0% the page shows through again`);
    // the highlighters: see-through, one thickness, the same strength all along the line, also while it is still being drawn
    await ev(pg, SET(0, 3)); await pg.click('.rzan-c[data-c="magenta"]');
    const fixed = await ev(pg, "document.querySelectorAll('.rzan-size input')[0].disabled");
    await pg.mouse.move(700, 640); await pg.mouse.down(); await pg.mouse.move(1000, 640, { steps: 24 });
    const xs = [730, 790, 850, 910, 970], held = []; for (const x of xs) held.push(await ev(pg, `__px(${x}, 640)`));
    await pg.mouse.up(); await wait(pg, 60);
    const done = []; for (const x of xs) done.push(await ev(pg, `__px(${x}, 640)`));
    const all = held.concat(done), al = all.map(p => p[3]);
    check(all.every(p => glaze(p, MAGENTA)) && Math.max(...al) - Math.min(...al) <= 3, `${T}: the magenta highlighter is see-through and even along the line, while drawn and after (${held[2]} / ${done[2]})`);
    th = await ev(pg, '__thick(850, 600, 680, 40)'); check(fixed && th >= 18.5 && th <= 21.5, `${T}: the highlighter has its own thickness, about 20 px (${th}); the thickness slider is switched off for it (${fixed})`);
    await pg.click('.rzan-c[data-c="cyan"]'); await stroke(pg, 760, 600, 760, 700);
    const cross = await ev(pg, '__px(760, 640)'), alone = await ev(pg, '__px(760, 690)');
    check(glaze(alone, CYAN) && cross[3] >= 150 && cross[3] <= 175, `${T}: the cyan highlighter; where two highlighter lines cross the colour is stronger (${alone} / ${cross})`);
    await pg.click('.rzan-c[data-c="green"]'); const free = await ev(pg, "document.querySelectorAll('.rzan-size input')[0].disabled");
    await pg.click('.rzan-b[data-act="eraser"]'); await pg.mouse.click(900, 641); await wait(pg, 60);
    check(free === false && (await ev(pg, '__px(970, 640)'))[3] === 0 && glaze(await ev(pg, '__px(760, 690)'), CYAN), `${T}: a pen has the slider back; the eraser removes a highlighter line whole`);
    // the Undo button does what Ctrl/Cmd+Z does
    await pg.click(UNDO); await wait(pg, 60);
    check(glaze(await ev(pg, '__px(970, 640)'), MAGENTA), `${T}: the Undo button brings back the erased highlighter line`);
    const n1 = await ev(pg, '__count()'); await pg.click('.rzan-c[data-c="blue"]'); await stroke(pg, 800, 300, 1000, 300); const drawn = await ev(pg, '__count()'); await pg.click(UNDO); await wait(pg, 60);
    check(drawn > n1 && await ev(pg, '__count()') === n1 && await ev(pg, CAN_UNDO), `${T}: the Undo button takes back the last line`);
    // the laser pointer: seen while pointing and a moment after, then gone by itself; never part of the ink
    await pg.click('.rzan-b[data-act="laser"]'); const n2 = await ev(pg, '__count()'); const histBefore = await ev(pg, 'window.RZAnnotate.isOn() && ' + CAN_UNDO);
    const las = await ev(pg, `[document.querySelector('.rzan-b[data-act="laser"]').getAttribute('aria-pressed'), document.querySelectorAll('.rzan-size input')[0].disabled]`);
    await pg.mouse.move(800, 250); await pg.mouse.down(); await pg.mouse.move(1100, 250, { steps: 16 }); const lheld = await ev(pg, '__px(950, 250)');
    await pg.mouse.move(450, 380, { steps: 6 }); await pg.mouse.move(450, 420, { steps: 4 }); await pg.mouse.up(); await wait(pg, 300); const after = await ev(pg, '__px(950, 250)');
    const red = p => p[3] > 150 && p[0] > 200 && p[1] < 120 && p[2] < 120;
    check(las[0] === 'true' && las[1] === true && red(lheld) && red(after), `${T}: the laser pointer's line shows while pointing and just after (${lheld} / ${after})`);
    await wait(pg, 1800);
    check((await ev(pg, '__px(950, 250)'))[3] === 0 && await ev(pg, '__count()') === n2 && near(await ev(pg, '__px(450, 400)'), RED) && near(await ev(pg, '__px(340, 440)'), BLUE),
      `${T}: the laser line fades by itself and leaves the ink exactly as it was (${await ev(pg, '__px(950, 250)')}, ${await ev(pg, '__count()')} vs ${n2})`);
    check(await ev(pg, CAN_UNDO) === histBefore, `${T}: a laser line is not something to undo`);
    await pg.click('.rzan-c[data-c="green"]'); check(await ev(pg, `document.querySelector('.rzan-b[data-act="laser"]').getAttribute('aria-pressed')`) === 'false', `${T}: choosing a pen leaves the laser pointer`);
    await pg.click('.rzan-c[data-c="red"]');
    check(await ev(pg, `document.querySelector('.rzan-b[data-act="eraser"]').getAttribute('aria-pressed')`) === 'false', `${T}: choosing a colour goes back to the pen`);
    // off and on again; the ink stays on what it was written on
    await toggle(pg);
    check(await ev(pg, "!__rect('.rzan-cv').shown && !__rect('.rzan-tools').shown && document.elementFromPoint(700, 450).className !== 'rzan-cv'"), `${T}: off again: canvas hidden, page on top`);
    await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 150); await wait(pg, 300); const y1 = await ev(pg, 'scrollY');
    check(y1 === y0 + 150, `${T}: off again: the page scrolls (${y0} -> ${y1})`);
    await toggle(pg);
    check(near(await ev(pg, '__px(340, 250)'), RED) && near(await ev(pg, '__px(340, 290)'), BLUE) && (await ev(pg, '__px(340, 270)'))[3] === 0, `${T}: the ink is kept, and moved with the page it was written on (${await ev(pg, '__px(340, 250)')})`);
    await pg.keyboard.press('Escape'); await wait(pg, 100);
    check(await ev(pg, 'window.RZAnnotate.isOn()') === false, `${T}: Esc turns annotation off`);
    if (part){
      // each view, and each slide, keeps its own ink
      await pg.click('#t-slides'); await wait(pg, 400);
      await ev(pg, "document.querySelector('.sl.on, .slide.on').scrollIntoView({ block: 'center' })"); await wait(pg, 200); await toggle(pg);   // the whole slide on screen
      check(await ev(pg, '__count()') === 0 && !(await ev(pg, CAN_UNDO)), `${T}: the Slides view starts with no ink of the Notes, and nothing to undo`);
      let fr = await ev(pg, "__rect('.sl.on, .slide.on')"); let cx = fr.x + fr.w / 2, cy = fr.y + fr.h / 2;
      await pg.click('.rzan-c[data-c="blue"]'); let s0 = await ev(pg, '__slide()'); await stroke(pg, cx - 80, cy, cx + 80, cy);
      await pg.mouse.click(cx + 150, cy + 60); await pg.mouse.wheel(0, 300); await wait(pg, 200);
      check(await ev(pg, '__slide()') === s0 && near(await ev(pg, `__px(${cx}, ${cy})`), BLUE), `${T}: writing, clicking and the wheel on a slide do not turn it`);
      await toggle(pg); await pg.click(await first(pg, '#svnext', '#snext', '[data-sl="next"]'));   /* the Research primer's slide bar */ await wait(pg, 250); await toggle(pg);
      check(await ev(pg, '__slide()') === s0 + 1 && await ev(pg, '__count()') === 0, `${T}: the next slide has no ink of the one before`);
      await toggle(pg); await pg.click(await first(pg, '#svprev', '#sprev', '[data-sl="prev"]')); await wait(pg, 250); await toggle(pg);
      fr = await ev(pg, "__rect('.sl.on, .slide.on')"); cx = fr.x + fr.w / 2; cy = fr.y + fr.h / 2;
      check(near(await ev(pg, `__px(${cx}, ${cy})`), BLUE), `${T}: back on the slide, its ink is there again`);
      // with a slide on screen the arrow and Page keys turn it while annotation stays on, and each slide shows its own ink
      const seen = [];
      for (const k of ['ArrowRight', 'ArrowLeft', 'PageDown', 'PageUp']){ await pg.keyboard.press(k); await wait(pg, 200); seen.push([await ev(pg, '__slide()') - s0, await ev(pg, '__count()') > 0, await ev(pg, 'window.RZAnnotate.isOn()')]); }
      check(J(seen) === J([[1, false, true], [0, true, true], [1, false, true], [0, true, true]]) && near(await ev(pg, `__px(${cx}, ${cy})`), BLUE), `${T}: the arrow and Page keys turn the slide with annotation on, and the ink follows the slide (${J(seen)})`);
      await pg.click('.rzan-c[data-c="blue"]'); await pg.keyboard.press('Space'); await wait(pg, 150);
      check(await ev(pg, '__slide()') === s0 && await ev(pg, 'window.RZAnnotate.isOn()'), `${T}: Space on a toolbar button stays with the toolbar: the slide does not turn`);
      await pg.click('.rzan-b[data-act="clear"]'); await wait(pg, 60);
      check(await ev(pg, '__count()') === 0, `${T}: Clear all clears the screen`);
      await toggle(pg); await pg.click('#t-notes'); await wait(pg, 300); await ev(pg, `window.scrollTo(0, ${y1})`); await wait(pg, 200); await toggle(pg);
      check(near(await ev(pg, '__px(340, 250)'), RED), `${T}: Clear all on the slide left the ink of the Notes alone`);
      // the slide viewer in full screen takes the toolbar with it
      const fullb = await first(pg, '#svfull', '#sfull');
      await toggle(pg); await pg.click('#t-slides'); await wait(pg, 300); await pg.click(fullb); await wait(pg, 500);
      const fsx = await ev(pg, "({ el: document.fullscreenElement ? (document.fullscreenElement.id || document.fullscreenElement.tagName.toLowerCase() + '.' + String(document.fullscreenElement.className).split(' ')[0]) : null, inside: !!document.fullscreenElement && document.fullscreenElement.contains(document.querySelector('.rzan')), bar: __rect('.rzan-bar'), vw: innerWidth, vh: innerHeight })");
      if (fsx.el){
        check(fsx.inside && fsx.bar.shown && fsx.bar.r <= fsx.vw && fsx.bar.b <= fsx.vh && fsx.bar.x >= 0, `${T}: full screen: the toolbar is inside #${fsx.el} and on screen (${J(fsx)})`);
        await toggle(pg); check(await ev(pg, '__count()') === 0, `${T}: full screen starts with no ink`);
        const mx = fsx.vw / 2, my = fsx.vh / 2; s0 = await ev(pg, '__slide()'); await stroke(pg, mx - 100, my, mx + 100, my); await pg.mouse.click(mx + 200, my + 100); await wait(pg, 150);
        check(near(await ev(pg, `__px(${mx}, ${my})`), BLUE) && await ev(pg, '__slide()') === s0, `${T}: full screen: writing works and does not turn the slide`);
        await pg.keyboard.press('ArrowRight'); await wait(pg, 250); const fwd = [await ev(pg, '__slide()') - s0, await ev(pg, '__count()')];
        await pg.keyboard.press('ArrowLeft'); await wait(pg, 250);
        check(fwd[0] === 1 && fwd[1] === 0 && await ev(pg, '__slide()') === s0 && near(await ev(pg, `__px(${mx}, ${my})`), BLUE) && await ev(pg, '!!document.fullscreenElement'), `${T}: full screen: the arrow keys turn the slide with annotation on (${J(fwd)})`);
        await toggle(pg); await ev(pg, 'document.exitFullscreen()'); await wait(pg, 500);
        check(await ev(pg, "document.querySelector('.rzan').parentNode === document.body && __rect('.rzan-bar').shown"), `${T}: leaving full screen brings the toolbar back to the page`);
        await toggle(pg); check(await ev(pg, '__count()') === 0, `${T}: the full-screen ink is not shown on the windowed slide`); await toggle(pg);
      } else console.log(`note ${T}: this browser gave no full screen; that part was not tested`);
      await pg.click('#t-notes'); await wait(pg, 300);
    }
    // dragging the toolbar; a drag is not a click; the place and the pen are remembered
    let b0 = await ev(pg, "__rect('.rzan-toggle')");
    await pg.mouse.move(b0.x + 18, b0.y + 18); await pg.mouse.down(); await pg.mouse.move(b0.x - 282, b0.y - 182, { steps: 10 }); await pg.mouse.up(); await wait(pg, 450);
    let b1 = await ev(pg, "__rect('.rzan-toggle')");
    check(Math.abs((b0.x - b1.x) - 300) <= 4 && Math.abs((b0.y - b1.y) - 200) <= 4 && await ev(pg, 'window.RZAnnotate.isOn()') === false, `${T}: the pencil button can be dragged, and a drag does not switch it on (${b0.x.toFixed(0)},${b0.y.toFixed(0)} -> ${b1.x.toFixed(0)},${b1.y.toFixed(0)})`);
    await toggle(pg); const g = await ev(pg, "__rect('.rzan-grip')");
    await pg.mouse.move(g.x + 8, g.y + 18); await pg.mouse.down(); await pg.mouse.move(g.x + 8 + 2000, g.y + 18 + 2000, { steps: 8 }); await pg.mouse.up(); await wait(pg, 450);
    let bb = await ev(pg, "__rect('.rzan-bar')");
    check(bb.x >= 0 && bb.y >= 0 && bb.r <= 1400 && bb.b <= 900 && bb.r >= 1380, `${T}: dragged past the corner, the toolbar stops at the edge (${J(bb)})`);
    await pg.mouse.move(g.x + 8, g.y + 18); await toggle(pg);
    b0 = await ev(pg, "__rect('.rzan-toggle')"); await pg.mouse.move(b0.x + 18, b0.y + 18); await pg.mouse.down(); await pg.mouse.move(b0.x - 400, b0.y - 300, { steps: 8 }); await pg.mouse.up(); await wait(pg, 450);
    b1 = await ev(pg, "__rect('.rzan-toggle')"); await pg.click('.rzan-toggle'); await pg.click('.rzan-c[data-c="yellow"]'); await ev(pg, SET(1, 100)); await toggle(pg);
    await pg.reload(); await wait(pg, 700);
    const b2 = await ev(pg, "__rect('.rzan-toggle')"); await toggle(pg);
    check(Math.abs(b2.x - b1.x) <= 2 && Math.abs(b2.y - b1.y) <= 2 && await ev(pg, `document.querySelector('.rzan-c[data-c="yellow"]').getAttribute('aria-pressed')`) === 'true' && await ev(pg, '__count()') === 0 && await ev(pg, PAPER) === 'rgba(0, 0, 0, 0)',
      `${T}: after a reload the toolbar's place and the pen are kept, and no ink is stored (${b1.x.toFixed(0)},${b1.y.toFixed(0)} -> ${b2.x.toFixed(0)},${b2.y.toFixed(0)})`);
    await toggle(pg); await pg.setViewportSize({ width: 700, height: 500 }); await wait(pg, 300); bb = await ev(pg, "__rect('.rzan-bar')");
    check(bb.x >= 0 && bb.y >= 0 && bb.r <= 700 && bb.b <= 500, `${T}: a smaller window keeps the toolbar on screen (${J(bb)})`);
    await pg.setViewportSize({ width: 1400, height: 900 }); await ev(pg, "localStorage.removeItem('rz-annotate')"); await pg.reload(); await wait(pg, 700);
    // theme, language, print
    const PANEL = "(() => { const d = document.createElement('div'); d.style.background = 'var(--panel)'; document.body.appendChild(d); const c = getComputedStyle(d).backgroundColor; d.remove(); return c; })()";
    const panel = await ev(pg, PANEL);
    const look = `({ bg: getComputedStyle(document.querySelector('.rzan-bar')).backgroundColor, ink: document.querySelector('.rzan-c[data-c="ink"]').title, sw: getComputedStyle(document.querySelector('.rzan-c[data-c="ink"] i')).backgroundColor, theme: document.documentElement.getAttribute('data-theme') })`;
    const light = await ev(pg, look);
    await pg.click('#btn-theme'); await wait(pg, 150);
    const dark = await ev(pg, look), panelD = await ev(pg, PANEL);
    check(light.bg === panel && dark.bg === panelD && panel !== panelD, `${T}: the toolbar takes the page's panel colour in both themes (${light.bg} / ${dark.bg})`);
    const inks = [light.ink, dark.ink].join('|');   /* the page may open in Malay (the Research primer does) */
    check(new Set([light.ink, dark.ink]).size === 2 && (/Black pen/.test(inks) && /White pen/.test(inks) || /Pen hitam/.test(inks) && /Pen putih/.test(inks)) && [light.sw, dark.sw].includes('rgb(17, 17, 17)') && [light.sw, dark.sw].includes('rgb(255, 255, 255)'), `${T}: the black pen is white on the dark theme (${light.ink} / ${dark.ink})`);
    await pg.click('.rzan-toggle'); await ev(pg, SET(1, 100)); const pd = await ev(pg, PAPER);
    check(pd === (dark.theme === 'dark' ? 'rgb(22, 24, 28)' : 'rgb(255, 255, 255)'), `${T}: the blank page is dark on the dark theme and white on the light one (${pd}, theme ${dark.theme})`);
    await ev(pg, SET(1, 0)); await pg.click('.rzan-toggle');
    await toggle(pg); await pg.click('.rzan-c[data-c="ink"]'); await stroke(pg, 300, 300, 500, 300);
    const isDark = dark.theme === 'dark';
    check(near(await ev(pg, '__px(400, 300)'), isDark ? WHITE : BLACK), `${T}: that pen writes ${isDark ? 'white' : 'black'} now (${await ev(pg, '__px(400, 300)')})`); await toggle(pg);
    await pg.click('#btn-theme'); await pg.click('#btn-lang'); await wait(pg, 150);
    const ms = await ev(pg, `[document.querySelector('.rzan-toggle').title, document.querySelector('.rzan-b[data-act="eraser"]').title, document.querySelector('.rzan-b[data-act="clear"]').title, document.querySelector('.rzan-bar').getAttribute('aria-label')]`);
    await pg.click('#btn-lang'); await wait(pg, 150); const en = await ev(pg, `[document.querySelector('.rzan-toggle').title, document.querySelector('.rzan-b[data-act="eraser"]').title]`);
    const both = new Set([J(ms.slice(0, 2)), J(en)]);
    check(both.size === 2 && both.has(J(['Tulis pada skrin', 'Pemadam: sentuh satu garisan untuk memadam seluruh garisan itu'])) && both.has(J(['Write on the screen', 'Eraser: touch a line to remove the whole line'])), `${T}: labels in Malay and English (${J(ms)} / ${J(en)})`);
    await pg.emulateMedia({ media: 'print' }); check(await ev(pg, "getComputedStyle(document.querySelector('.rzan')).display") === 'none', `${T}: nothing of it in print`); await pg.emulateMedia({ media: 'screen' });
    // the exercise timer sits in the same corner: the pencil moves above it
    if (await pg.locator('.tpill').count()){                          // shown here by hand; the engine hides it again at its next tick, so read at once
      const [a, c] = await ev(pg, "(async () => { const t = document.querySelector('.tpill'); t.hidden = false; if (!t.textContent) t.textContent = '00:42'; await new Promise(r => setTimeout(r, 60)); const o = [__rect('.rzan-bar'), __rect('.tpill')]; t.hidden = true; return o; })()");
      if (c.shown) check(a.b <= c.y || a.x >= c.r || a.r <= c.x, `${T}: the pencil button stays clear of the exercise timer (${J(a)} / ${J(c)})`);
      else console.log(`note ${T}: the exercise timer was not on screen (another view, or hidden again by the page); that check was not made`);
    }
    check(!errs.length, `${T}: no page errors ${errs.slice(0, 2)}`); console.log(`${T}: done`); await ctx.close();

    // ================= tablet: touch and pen =================
    ({ ctx, pg, errs } = await openPage(b, 820, 1180, true, 2)); T = 'tablet';
    const cdp = await ctx.newCDPSession(pg);
    const touch = (kind, pts) => cdp.send('Input.dispatchTouchEvent', { type: kind, touchPoints: pts.map(([x, y], i) => ({ x, y, id: i })) });
    const touchLine = async (x0, y0, x1, y1, n = 12) => { await touch('touchStart', [[x0, y0]]); for (let i = 1; i <= n; i++) await touch('touchMove', [[x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n]]); await touch('touchEnd', []); await wait(pg, 80); };
    const pen = (kind, x, y, down = true) => cdp.send('Input.dispatchMouseEvent', { type: kind, x, y, button: kind !== 'mouseMoved' || down ? 'left' : 'none', buttons: down ? 1 : 0, clickCount: 1, pointerType: 'pen' });
    const penLine = async (x0, y0, x1, y1, n = 12, lift = true) => { await pen('mousePressed', x0, y0); for (let i = 1; i <= n; i++) await pen('mouseMoved', x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); if (lift){ await pen('mouseReleased', x1, y1, false); await wait(pg, 80); } };
    const tap = async (sel, dx = 18, dy = 18) => { const r = await ev(pg, `__rect('${sel.replace(/'/g, "\\'")}')`); await pg.touchscreen.tap(r.x + dx, r.y + dy); };
    let a = await ev(pg, "__rect('.rzan-bar')"), fab = await ev(pg, "__rect('.rjfab')");
    if (fab && fab.shown) check(a.b <= fab.y && a.r <= 820 && a.b <= 1180, `${T}: the pencil button sits above the Dr RJ button, not on it (${J(a)} / ${J(fab)})`);
    else check(820 - a.r <= 20 && 1180 - a.b <= 20, `${T}: the pencil button is in the bottom right corner (${J(a)})`);
    await tap('.rzan-toggle'); await wait(pg, 200);
    cv = await ev(pg, "({ on: window.RZAnnotate.isOn(), w: __cv().width, cw: __rect('.rzan-cv').w })");
    check(cv.on && Math.abs(cv.w - 2 * cv.cw) <= 2, `${T}: a tap switches it on; the canvas is drawn at 2x (${J(cv)})`);
    const ty0 = await ev(pg, 'scrollY'); await tap('.rzan-c[data-c="red"]', 15, 18);
    await touchLine(200, 500, 500, 700);
    check(near(await ev(pg, '__px(350, 600)'), RED) && await ev(pg, 'scrollY') === ty0, `${T}: a finger draws, and the page does not scroll under it (${await ev(pg, '__px(350, 600)')})`);
    await tap('.rzan-c[data-c="blue"]', 15, 18); await wait(pg, 800);
    await penLine(200, 300, 500, 300);
    check(near(await ev(pg, '__px(350, 300)'), BLUE), `${T}: a pen draws (${await ev(pg, '__px(350, 300)')})`);
    // the palm: a touch while the pen is writing, or just after it, leaves no mark
    await penLine(200, 380, 400, 380, 12, false); await touchLine(600, 800, 700, 800); await pen('mouseReleased', 400, 380, false); await wait(pg, 60);
    check(near(await ev(pg, '__px(300, 380)'), BLUE) && (await ev(pg, '__px(650, 800)'))[3] === 0, `${T}: a touch while the pen is down is ignored`);
    await touchLine(600, 850, 700, 850);
    check((await ev(pg, '__px(650, 850)'))[3] === 0, `${T}: a touch just after the pen is ignored`);
    await wait(pg, 800); await touchLine(600, 900, 700, 900);
    check(near(await ev(pg, '__px(650, 900)'), BLUE), `${T}: a moment later the finger draws again`);
    await wait(pg, 800); await touch('touchStart', [[600, 950]]); await touch('touchMove', [[640, 950]]); await penLine(200, 450, 400, 450); await touch('touchEnd', []); await wait(pg, 80);
    check((await ev(pg, '__px(620, 950)'))[3] === 0 && near(await ev(pg, '__px(300, 450)'), BLUE), `${T}: a palm that lands first gives way to the pen, and its mark is removed`);
    await wait(pg, 800); await tap('.rzan-c[data-c="cyan"]', 14, 18); await touchLine(150, 1000, 450, 1000);
    check(glaze(await ev(pg, '__px(300, 1000)'), CYAN) && glaze(await ev(pg, '__px(200, 1000)'), CYAN), `${T}: a finger highlights in cyan (${await ev(pg, '__px(300, 1000)')})`);
    await tap('.rzan-b[data-act="undo"]'); await wait(pg, 100);
    check((await ev(pg, '__px(300, 1000)'))[3] === 0 && near(await ev(pg, '__px(350, 300)'), BLUE), `${T}: a tap on Undo takes back the last line only`);
    await tap('.rzan-b[data-act="laser"]'); const nb = await ev(pg, '__count()'); await touchLine(150, 965, 420, 965); const shownL = await ev(pg, '__px(300, 965)');
    await wait(pg, 1900);
    check(shownL[3] > 150 && shownL[0] > 200 && (await ev(pg, '__px(300, 965)'))[3] === 0 && await ev(pg, '__count()') === nb, `${T}: a finger points with the laser, and the line goes by itself (${shownL})`);
    await tap('.rzan-c[data-c="blue"]', 14, 18);
    // a tap where a page control is does nothing; the toolbar can be dragged by touch
    if (await pg.locator('#t-slides').count()){
      const t = await ev(pg, "__rect('#t-slides')"); await wait(pg, 800); await pg.touchscreen.tap(t.x + t.w / 2, t.y + t.h / 2); await wait(pg, 150);
      check(await ev(pg, '__view()') === 'notes', `${T}: a tap where a tab is does not change the view`);
    }
    const tg = await ev(pg, "__rect('.rzan-grip')"), bb0 = await ev(pg, "__rect('.rzan-bar')");
    await touchLine(tg.x + 8, tg.y + 18, tg.x + 8 - 60, tg.y + 18 - 300, 8); await wait(pg, 400); const bb1 = await ev(pg, "__rect('.rzan-bar')");
    check(Math.abs((bb0.y - bb1.y) - 300) <= 6 && bb1.x >= 0 && bb1.r <= 820, `${T}: the toolbar is dragged by touch (${bb0.y.toFixed(0)} -> ${bb1.y.toFixed(0)})`);
    await tap('.rzan-b[data-act="eraser"]'); await wait(pg, 800);
    const was = near(await ev(pg, '__px(350, 600)'), RED); await touchLine(330, 640, 372, 558, 6);
    check(was && (await ev(pg, '__px(350, 600)'))[3] === 0 && (await ev(pg, '__px(230, 520)'))[3] === 0 && near(await ev(pg, '__px(350, 300)'), BLUE), `${T}: a finger with the eraser removes the whole line it crosses, and only that one`);
    await tap('.rzan-b[data-act="clear"]'); await wait(pg, 100);
    check(await ev(pg, '__count()') === 0, `${T}: Clear all by a tap`);
    await tap('.rzan-toggle'); await wait(pg, 200);
    await touch('touchStart', [[400, 700]]); for (let i = 1; i <= 8; i++) await touch('touchMove', [[400, 700 - 40 * i]]);
    await touch('touchEnd', []); await wait(pg, 500);
    check(await ev(pg, 'window.RZAnnotate.isOn()') === false && await ev(pg, 'scrollY') > ty0, `${T}: off again, a swipe scrolls the page (${ty0} -> ${await ev(pg, 'scrollY')})`);
    check(!errs.length, `${T}: no page errors ${errs.slice(0, 2)}`); console.log(`${T}: done`); await ctx.close();

    // ================= phone =================
    ({ ctx, pg, errs } = await openPage(b, 400, 800, true, 2)); T = 'phone';
    a = await ev(pg, "__rect('.rzan-bar')"); fab = await ev(pg, "__rect('.rjfab')");
    if (fab && fab.shown) check(a.b <= fab.y && a.r <= 400, `${T}: the pencil button sits above the Dr RJ button (${J(a)} / ${J(fab)})`);
    check(await ev(pg, 'document.documentElement.scrollWidth - innerWidth') <= 0, `${T}: no sideways scroll`);
    const tb = await ev(pg, "__rect('.rzan-toggle')"); await pg.touchscreen.tap(tb.x + 18, tb.y + 18); await wait(pg, 200);
    const a2 = await ev(pg, "__rect('.rzan-bar')"), tb2 = await ev(pg, "__rect('.rzan-toggle')");
    const inside = await ev(pg, "[...document.querySelectorAll('.rzan-bar button, .rzan-bar input')].every(e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight; })");
    check(a2.x >= 0 && a2.r <= 400 && inside && Math.abs(tb2.x - tb.x) <= 1 && Math.abs(tb2.y - tb.y) <= 1, `${T}: the open toolbar fits the screen and the pencil button stays where it was (${J(a2)})`);
    check(await ev(pg, 'document.documentElement.scrollWidth - innerWidth') <= 0 && !errs.length, `${T}: still no sideways scroll, no page errors ${errs.slice(0, 2)}`); console.log(`${T}: done`); await ctx.close();
  } catch (e) { fails.push('the test stopped: ' + (e && e.stack || e)); console.log('FAIL the test stopped: ' + (e && e.stack || e)); }
  await b.close(); srv.close();
  console.log(`\n${npass} checks passed, ${fails.length} failed`); process.exit(fails.length ? 1 : 0);
})();
