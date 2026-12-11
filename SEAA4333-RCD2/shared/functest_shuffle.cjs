#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* The options of quick checks, recall questions and multiple-choice exercises are shown in a new order on every
   visit and lettered by place (shared/course.js; the lecturer, 10 Dec 2026).
     cd My_Lectures && python3 -m http.server 8765 &
     NODE_PATH=$(npm root -g) node SEAA4333-RCD2/shared/functest_shuffle.cjs http://localhost:8765
   On every Unit page: every question keeps all its options, lettered a, b, c in the order shown; over eight visits
   the first option changes and the right answer does not always stand in one place; the right key is still marked
   right and a wrong one wrong; a feedback that names an option by letter names its new letter, in the three forms the
   Units use, "(a)", "(answer c)" and "Option C"; a "(b)" that is not an option (a load case, the perimeter A(a)) is left
   as written; lines of working to spot (.errline) keep their order. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PARTS = ['01-staircases-1', '02-staircases-2', '03-frame-analysis-1', '04-frame-analysis-2', '05-frame-analysis-3', '06-frame-analysis-4', '07-columns-1', '08-columns-2', '09-columns-3', '10-foundations-1', '11-foundations-2', '12-foundations-3', '13-retaining-walls-1', '14-retaining-walls-2'];
/* feedbacks that name options as "(a)", with the keys they name in the order they appear (English text) */
const REFS = { '06-frame-analysis-4': { n1b: ['a', 'c'], a4: ['a'], a6: ['b', 'c', 'd'] }, '09-columns-3': { a5: ['d'] }, '10-foundations-1': { a2: ['a', 'c'] } };
/* feedbacks that name an option in another form: the pattern (English text) and the key it names */
const FORMS = { '01-staircases-1': { n6b: [/\(answer ([a-h])\)/, 'c'], a5: [/Option ([A-H]) is the rule/, 'c'] }, '07-columns-1': { a2: [/option ([A-H]) is the unbraced/, 'd'] } };
/* a "(b)" or "(a)" in a feedback that is not an option, and must read as written on every visit */
const KEEP = { '03-frame-analysis-1': { n2: 'That is case (b) of Load Set 1' }, '10-foundations-1': { n4b: 'A(a) (EC2 Eq. 6.48)' } };
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c) { fails++; console.log('   FAIL ' + what); } };
(async () => {
  const browser = await chromium.launch();
  try {
    for (const slug of PARTS) {
      const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(e.message));
      await page.route('https://fonts.googleapis.com/**', r => r.fulfill({ status: 200, contentType: 'text/css', body: '' }));
      const seen = {}, place = {}, found = new Set(); let shape = true, refs = true, forms = true, keep = true, n = 0, err = true;
      for (let v = 0; v < 8; v++) {
        await page.goto(BASE + '/SEAA4333-RCD2/' + slug + '/index.html'); await page.waitForFunction(() => window.RZ);
        const Q = await page.evaluate(() => [...document.querySelectorAll('.qc, .q[data-ans]')].map(q => { const o = [...q.querySelectorAll('.opts .opt')], fb = q.querySelector('.fb .en') || q.querySelector('.fb');
          return { id: q.getAttribute('data-qc') || q.getAttribute('data-q'), ans: q.getAttribute('data-ans'), k: o.map(x => x.getAttribute('data-k')), l: o.map(x => x.getAttribute('data-l')), nest: q.querySelectorAll('.qc, .q[data-ans]').length + Math.max(0, q.querySelectorAll('.opts').length - 1) + Math.max(0, q.querySelectorAll('.fb').length - 1), fb: fb ? fb.textContent : '', before: o.map(x => getComputedStyle(x, '::before').content.replace(/"/g, '')) }; }));
        n = Q.filter(q => q.k.length > 1).length;
        for (const q of Q) {
          if (q.nest) shape = false;      // a question inside another one shares its options and its feedback (Unit 1, n6b inside n6, until 11 Dec 2026)
          if (q.k.length < 2) continue;
          if (q.l.join('') !== 'abcdefgh'.slice(0, q.k.length) || q.before.join('') !== q.l.join('') || q.k.slice().sort().join('') !== 'abcdefgh'.slice(0, q.k.length)) shape = false;
          (seen[q.id] = seen[q.id] || new Set()).add(q.k[0]); (place[q.id] = place[q.id] || new Set()).add(q.k.indexOf(q.ans));
          const want = (REFS[slug] || {})[q.id];
          if (want) { found.add(q.id); const got = (q.fb.match(/\(([a-h])\)/g) || []).map(m => m[1]); if (got.join('') !== want.map(k => q.l[q.k.indexOf(k)]).join('')) refs = false; }
          const fm = (FORMS[slug] || {})[q.id]; if (fm) { found.add(q.id); const g = fm[0].exec(q.fb); if (!g || g[1].toLowerCase() !== q.l[q.k.indexOf(fm[1])]) forms = false; }
          const kp = (KEEP[slug] || {})[q.id]; if (kp) { found.add(q.id); if (!q.fb.includes(kp)) keep = false; }
        }
        if (v === 0) err = await page.evaluate(() => [...document.querySelectorAll('.errline')].every(e => { const k = [...e.querySelectorAll('[data-k]')].map(b => b.getAttribute('data-k')); return !e.querySelector('[data-l]'); }));
      }
      const ids = Object.keys(seen), moved = ids.filter(i => seen[i].size > 1).length, spread = ids.filter(i => place[i].size > 1).length;
      ok(shape, `${slug}: every question stands alone with one set of options and one feedback, and keeps its options, lettered a, b, c by place (${n} questions)`);
      ok(moved >= 0.9 * ids.length && spread >= 0.9 * ids.length, `${slug}: over eight visits the first option changes in ${moved} of ${ids.length} questions and the right answer moves in ${spread}`);
      const named = Object.keys(REFS[slug] || {}).concat(Object.keys(FORMS[slug] || {}), Object.keys(KEEP[slug] || {}));
      ok(refs && forms && named.every(i => found.has(i)), `${slug}: a feedback that names an option by its letter names the new letter (${named.join(', ') || 'none on this page'})`);
      ok(keep, `${slug}: a letter in brackets that is not an option reads as written`);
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
