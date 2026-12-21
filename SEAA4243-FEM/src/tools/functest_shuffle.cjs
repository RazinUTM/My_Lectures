#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* The options of quick checks, recall questions and multiple-choice exercises are shown in a new order on every
   visit and lettered by place (shared/course.js; the lecturer, 10 Dec 2026).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4243-FEM/src/tools/functest_shuffle.cjs http://localhost:8765
   On every part page: every question keeps all its options, lettered a, b, c in the order shown; over eight visits
   the first option changes and the right answer does not always stand in one place; the right key is still marked
   right and a wrong one wrong; a feedback that names an option by letter names its new letter; lines of working to
   spot (.errline) keep their order. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PARTS = ['01-heat-transfer-1', '02-heat-transfer-2', '03-plane-stress-1', '04-plane-stress-2', '05-plane-stress-3', '06-ansys-demo', '1d-01-bar-1', '1d-02-bar-2', '1d-03-beam', '1d-04-truss', '1d-05-frame', '1d-06-buckling', '1d-07-vibration'];
/* feedbacks that name options by letter, with the keys they name in the order they appear (English text) */
const REFS = { '02-heat-transfer-2': { q4: ['c'], a6: ['a'] }, '03-plane-stress-1': { q3: ['a', 'c'], q6: ['a'] }, '05-plane-stress-3': { q6: ['b', 'a', 'c'] } };
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c) { fails++; console.log('   FAIL ' + what); } };
(async () => {
  const browser = await chromium.launch();
  try {
    for (const slug of PARTS) {
      const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(e.message));
      await page.route('https://fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
      const seen = {}, place = {}; let shape = true, refs = true, n = 0, err = true;
      for (let v = 0; v < 8; v++) {
        await page.goto(BASE + '/SEAA4243-FEM/' + slug + '/index.html'); await page.waitForFunction(() => window.RZ);
        const Q = await page.evaluate(() => [...document.querySelectorAll('.qc, .q[data-ans]')].map(q => { const o = [...q.querySelectorAll('.opts .opt')], fb = q.querySelector('.fb .en') || q.querySelector('.fb');
          return { id: q.getAttribute('data-qc') || q.getAttribute('data-q'), ans: q.getAttribute('data-ans'), k: o.map(x => x.getAttribute('data-k')), l: o.map(x => x.getAttribute('data-l')), fb: fb ? fb.textContent : '', before: o.map(x => getComputedStyle(x, '::before').content.replace(/"/g, '')) }; }));
        n = Q.filter(q => q.k.length > 1).length;
        for (const q of Q) {
          if (q.k.length < 2) continue;
          if (q.l.join('') !== 'abcdefgh'.slice(0, q.k.length) || q.before.join('') !== q.l.join('') || q.k.slice().sort().join('') !== 'abcdefgh'.slice(0, q.k.length)) shape = false;
          (seen[q.id] = seen[q.id] || new Set()).add(q.k[0]); (place[q.id] = place[q.id] || new Set()).add(q.k.indexOf(q.ans));
          const want = (REFS[slug] || {})[q.id];
          if (want) { const got = (q.fb.match(/\(([a-h])\)/g) || []).map(m => m[1]); if (got.join('') !== want.map(k => q.l[q.k.indexOf(k)]).join('')) refs = false; }
        }
        if (v === 0) err = await page.evaluate(() => [...document.querySelectorAll('.errline')].every(e => { const k = [...e.querySelectorAll('[data-k]')].map(b => b.getAttribute('data-k')); return !e.querySelector('[data-l]'); }));
      }
      const ids = Object.keys(seen), moved = ids.filter(i => seen[i].size > 1).length, spread = ids.filter(i => place[i].size > 1).length;
      ok(shape, `${slug}: every question keeps its options, lettered a, b, c by place (${n} questions)`);
      ok(moved >= 0.9 * ids.length && spread >= 0.9 * ids.length, `${slug}: over eight visits the first option changes in ${moved} of ${ids.length} questions and the right answer moves in ${spread}`);
      ok(refs, `${slug}: a feedback that names an option by its letter names the new letter`);
      ok(err, `${slug}: lines of working to spot keep their order`);
      /* marking: the right key of the first quick check is right wherever it stands; a wrong key of the second is wrong */
      const m = await page.evaluate(() => { const qs = [...document.querySelectorAll('.qc')].filter(q => !q.getAttribute('data-done')), a = qs[0], b = qs[1]; if (!a || !b) return null;
        a.querySelector('.opt[data-k="' + a.getAttribute('data-ans') + '"]').click(); [...b.querySelectorAll('.opt')].find(o => o.getAttribute('data-k') !== b.getAttribute('data-ans')).click();
        return [a.getAttribute('data-done'), b.getAttribute('data-done'), a.querySelector('.opt[data-state="right"]').getAttribute('data-k') === a.getAttribute('data-ans'), b.querySelector('.opt[data-state="right"]').getAttribute('data-k') === b.getAttribute('data-ans')]; });
      ok(m && m[0] === 'ok' && m[1] === 'no' && m[2] && m[3], `${slug}: the right key is marked right and a wrong one wrong, wherever they stand: ${m}`);
      ok(!errs.length, `${slug}: no page errors: ${errs.join(' | ')}`);
      await ctx.close();
    }
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
