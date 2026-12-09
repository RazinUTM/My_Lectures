#!/usr/bin/env node
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Functional test of the mini-Explorers inside the Notes of Unit 14 (web/src/mini.js on ../../shared/mini.js) and of the
   shape of its notes sections (folded calculations, two or three quick checks).
     cd My_Lectures && python3 -m http.server 8765 &
     node SEAA4333-RCD2/14-retaining-walls-2/web/functest_mini.cjs http://localhost:8765
   Numbers are checked against the worked numbers of the notes (Worked Example 14.1, the notes' second wall, the key,
   the water table) and against the Wall Lab (sums14 and mCalc in labs/retaining-wall.html), of which sums() and model()
   of web/src/mini.js are copies.
   Phone: 390 px, no label leaves a
   drawing, no sideways scroll, the drawing and the numbers stay in view above the last control. */
const { chromium } = require('playwright');
const BASE = (process.argv[2] || 'http://localhost:8765').replace(/\/$/, '');
const PAGE = BASE + '/SEAA4333-RCD2/14-retaining-walls-2/index.html', LAB = BASE + '/SEAA4333-RCD2/labs/retaining-wall.html';
let fails = 0, total = 0;
const ok = (c, what) => { total++; if (!c){ fails++; console.log('   FAIL ' + what); } };
const group = n => console.log('· ' + n);
const outs = (page, id) => page.evaluate(id => [...document.querySelectorAll('#' + id + ' .mo b')].map(b => b.childNodes[0].textContent.trim()), id);
const num = t => parseFloat(String(t).replace('−', '-'));
const set = (page, id, kv) => page.evaluate(([id, kv]) => { const m = document.getElementById(id).__mini; for (const k in kv) m.set(k, kv[k]); }, [id, kv]);
(async () => {
  const browser = await chromium.launch();
  try {
    group('desktop: eight figures and their numbers');
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.goto(PAGE + '#notes'); await page.waitForFunction(() => window.RZ && window.RZMini); await page.evaluate(() => RZ.show('notes')); await page.waitForTimeout(400);
    const where = await page.evaluate(() => [...document.querySelectorAll('#v-notes .mini')].map(e => e.id + ':' + e.getAttribute('data-mini') + ':' + (e.querySelectorAll('svg *').length > 5)));
    ok(where.join(' ') === 'mini-n1:u14-face:true mini-n2:u14-net:true mini-n3:u14-stem:true mini-n4:u14-base:true mini-n5:u14-crack:true mini-n6:u14-slope:true mini-n6-2:u14-key:true mini-n6-3:u14-water:true', 'one figure in each section and three in §6, drawn: ' + where.join(' '));
    const lab = await ctx.newPage(); await lab.goto(LAB); await lab.waitForFunction(() => typeof mCalc === 'function' && typeof sums14 === 'function');
    const txt = id => page.evaluate(id => document.querySelector('#' + id + ' .mout').textContent, id);
    const num2 = o => o.split(/ · | … | ≤ | > /).map(num), near = (a, b, tol) => Math.abs(a - b) <= tol;
    const mem = (base, P) => lab.evaluate(([base, P]) => { const o = mCalc(Object.assign({ mu: 0.5, qa: 200 }, base === 'FE' ? FE14 : WE14, P)), q = {}; for (const k in o) if (typeof o[k] === 'number' || typeof o[k] === 'boolean') q[k] = Number.isNaN(o[k]) ? null : o[k]; return q; }, [base, P]);
    const sm = P => lab.evaluate(P => { const o = sums14(Object.assign({ mu: 0.5, qa: 200 }, WE14, P)), q = {}; for (const k in o) if (typeof o[k] === 'number' || typeof o[k] === 'boolean') q[k] = o[k]; return q; }, P);
    let o = await outs(page, 'mini-n1'); ok(o.join(' ') === '143.9 119.1 … 88.7 Top in tension' && /24.8 to 55.2/.test(await txt('mini-n1')), '§1 Worked Example 14.1: 143.9 kN/m² down, 119.1 to 88.7 up, net 24.8 to 55.2 down, top in tension: ' + o.join(' '));
    o = await outs(page, 'mini-n2'); ok(o.join(' ') === '135.6 · 88.7 122.1 · 111.1 24.8 · 55.2' && /Nd = 381.4 kN, ed = 0.118 m/.test(await txt('mini-n2')), '§2 Worked Example 14.1: q_d 135.6 and 88.7; net 122.1 and 111.1 on the toe, 24.8 and 55.2 on the heel: ' + o.join(' '));
    let bad = [];
    for (const P of [{ a1: 0.8, a2: 2.2, w: 10 }, { a1: 0.4, a2: 3.5, w: 30 }, { a1: 1.6, a2: 1.4, w: 0 }, { a1: 1, a2: 2.6, w: 20 }]) {
      await set(page, 'mini-n2', P); o = await outs(page, 'mini-n2'); const R = await mem('WE', P), q = num2(o[0]), nt = num2(o[1]), nh = num2(o[2]);
      if (!near(q[0], R.qdmax, 0.051) || !near(q[1], R.qdmin, 0.051) || !near(nt[0], R.nte, 0.051) || !near(nt[1], R.ntf, 0.051) || !near(nh[0], R.nhf, 0.051) || !near(nh[1], R.nhe, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§2: the design pressures and the net loads are the Lab\'s (mCalc) for four bases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n3'); ok(o.join(' ') === '146.7 1017 88.7 H12 at 100' && /As,min = 526/.test(await txt('mini-n3')) && /vminbd = 155.8/.test(await txt('mini-n3')), '§3 Worked Example 14.1: 146.7 kN m/m, 1017 mm²/m (minimum 526), 88.7 ≤ 155.8 kN/m, H12 at 100: ' + o.join(' '));
    bad = [];
    for (const P of [{ h3: 4.5, t: 0.4, w: 10 }, { h3: 6, t: 0.5, w: 20 }, { h3: 3, t: 0.25, w: 0 }, { h3: 7, t: 0.7, w: 30 }]) {
      await set(page, 'mini-n3', P); o = await outs(page, 'mini-n3'); const R = await mem('WE', { h3: P.h3, t: P.t, tc: Math.min(0.24, P.t), w: P.w });
      if (!near(num(o[0]), R.M_w, 0.051) || !near(num(o[1]), R.As_w, 0.51) || !near(num(o[2]), R.V_w, 0.051)) bad.push(JSON.stringify(P) + ': ' + o.join(' ') + ' / ' + R.M_w + ' ' + R.As_w + ' ' + R.V_w);
    }
    ok(!bad.length, '§3: M_Ed, A_s and V_Ed of the stem are the Lab\'s (mCalc) for four stems: ' + bad.join(' | '));
    await set(page, 'mini-n3', { h3: 7, t: 0.25, w: 10 }); o = await outs(page, 'mini-n3'); ok(o[3] === 'Thicken the stem' && /K exceeds 0.167/.test(await txt('mini-n3')), '§3 a 250 mm stem 7 m high is refused: ' + o.join(' '));
    o = await outs(page, 'mini-n4'); ok(o.join(' ') === '37.9 526 109.1 756' && /the moment needs 263/.test(await txt('mini-n4')) && /H12 at 125 \(905\)/.test(await txt('mini-n4')) && /93.3 ≤ 155.8/.test(await txt('mini-n4')) && /88.0 ≤ 155.8/.test(await txt('mini-n4')),
      '§4 Worked Example 14.1: toe 37.9 kN m/m, minimum 526 governs (263 needed); heel 109.1 kN m/m, 756 mm²/m, H12 at 125; shears 93.3 and 88.0 ≤ 155.8: ' + o.join(' '));
    bad = [];
    for (const P of [{ a1: 0.8, a2: 2.2 }, { a1: 1.6, a2: 3.5 }, { a1: 0.6, a2: 2.0 }, { a1: 1.2, a2: 2.9 }]) {
      await set(page, 'mini-n4', P); o = await outs(page, 'mini-n4'); const R = await mem('WE', P);
      if (!near(num(o[0]), R.M_t, 0.051) || !near(num(o[1]), R.Asd_t, 0.51) || !near(num(o[2]), R.M_hl, 0.051) || !near(num(o[3]), R.Asd_hl, 0.51)) bad.push(JSON.stringify(P) + ': ' + o.join(' '));
    }
    ok(!bad.length, '§4: the moments and the steel of the toe and the heel are the Lab\'s (mCalc) for four bases: ' + bad.join(' | '));
    o = await outs(page, 'mini-n5'); ok(o.join(' ') === '754 302.6 122 Fails', '§5 heel with the notes\' H12 at 150: 754 mm²/m, 302.6 N/mm², 122 mm allowed, fails: ' + o.join(' '));
    await set(page, 'mini-n5', { sp: 125 }); o = await outs(page, 'mini-n5'); ok(o[0] === '905' && near(num(o[1]), 252.1, 0.15) && o[2] === '185' && o[3] === 'Passes', '§5 heel with H12 at 125: 252.1 N/mm² (to the rounding of the notes), 185 mm allowed, passes: ' + o.join(' '));
    await set(page, 'mini-n5', { part: 'stem', bar: 12, sp: 100 }); o = await outs(page, 'mini-n5'); ok(o[0] === '1131' && near(num(o[1]), 230.3, 0.15) && o[2] === '212' && o[3] === 'Passes', '§5 stem with H12 at 100: 230.3 N/mm², 212 mm allowed: ' + o.join(' '));
    await set(page, 'mini-n5', { part: 'toe', bar: 12, sp: 150 }); o = await outs(page, 'mini-n5'); ok(o[0] === '754' && near(num(o[1]), 105.3, 0.15) && o[2] === '300' && o[3] === 'Passes', '§5 toe with H12 at 150: 105.3 N/mm², 300 mm allowed: ' + o.join(' '));
    bad = [];
    for (const [part, g, bar, sp] of [['stem', 'w', 16, 200], ['heel', 'hl', 10, 75], ['toe', 't', 12, 300], ['heel', 'hl', 16, 250], ['stem', 'w', 12, 150]]) {
      await set(page, 'mini-n5', { part, bar, sp }); o = await outs(page, 'mini-n5'); const k = g === 'w' ? ['p_w', 's_w'] : g === 't' ? ['p_tb', 's_tb'] : ['p_hb', 's_hb'], R = await mem('WE', { [k[0]]: bar, [k[1]]: sp });
      if (!near(num(o[0]), R['Asp_' + g], 0.51) || !near(num(o[1]), R['sigs_' + g], 0.051) || !near(num(o[2]), R['smaxcr_' + g], 0.51) || (o[3] === 'Passes') !== (R['ok_As_' + g] && R['ok_cr_' + g])) bad.push(part + ' H' + bar + '-' + sp + ': ' + o.join(' ') + ' / ' + R['sigs_' + g] + ' ' + R['smaxcr_' + g]);
    }
    ok(!bad.length, '§5: A_s,prov, σ_s, the spacing allowed and the verdict are the Lab\'s (mCalc, smax73) for five arrangements: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6'); ok(o.join(' ') === '0.373 5.65 92.0 · 24.65 168.7 kN m/m' && /without it only 75.5/.test(await txt('mini-n6')), '§6 the notes\' second wall at 15°: K_a 0.373, H 5.65 m, P_h 92.0, P_v 24.65 kN, heel 168.7 kN m/m with P_v and 75.5 without: ' + o.join(' '));
    bad = [];
    for (const th of [5, 10, 15, 20]) { await set(page, 'mini-n6', { theta: th }); o = await outs(page, 'mini-n6'); const R = await mem('FE', { theta: th, pv: 1 }); if (!near(num(o[0]), R.Ka, 0.00051) || !near(num(o[1]), R.Ht, 0.0051) || !near(num(o[3]), R.M_hl, 0.051)) bad.push(th + ': ' + o.join(' ') + ' / ' + R.Ka + ' ' + R.Ht + ' ' + R.M_hl); }
    ok(!bad.length, '§6: K_a, H and the heel moment are the Lab\'s (mCalc) at four slopes: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6-2'); ok(o.join(' ') === '12.6 103.4 ≤ 132.1 100.2 ≤ 105.6 46 %', '§6 the notes\' wall with a key 0.6 m deep: H_p 12.6 kN, 103.4 ≤ 132.1, 100.2 ≤ 105.6, 46 % of the passive force: ' + o.join(' '));
    await set(page, 'mini-n6-2', { ak: 0.5 }); o = await outs(page, 'mini-n6-2'); ok(o[3] === '67 %' && /go deeper/.test(await txt('mini-n6-2')), '§6 a 0.5 m key passes on paper while needing 67 %: ' + o.join(' '));
    bad = [];
    for (const ak of [0.3, 0.6, 0.9, 1.2]) { await set(page, 'mini-n6-2', { ak }); o = await outs(page, 'mini-n6-2'); const R = await sm({ a2: 2.0, ak }); if (!near(num(o[0]), R.Hp, 0.051) || !near(num2(o[2])[1], R.Rd2T, 0.051) || !near(num(o[3]), 100 * R.mobk, 0.51)) bad.push(ak + ': ' + o.join(' ') + ' / ' + R.Hp + ' ' + R.Rd2T + ' ' + R.mobk); }
    ok(!bad.length, '§6: H_p, the resistance in Combination 2 and the share used are the Lab\'s (sums14) for four keys: ' + bad.join(' | '));
    o = await outs(page, 'mini-n6-3'); ok(o.join(' ') === '48.0 56.7 208.0 161.3 > 104.0 kN' && /in all × 1.69/.test(await txt('mini-n6-3')) && /55 % above the friction/.test(await txt('mini-n6-3')), '§6 water 1.5 m below the surface: soil 48.0, water 56.7 kN (1.69 times), 208.0 kN, sliding 161.3 > 104.0 kN: ' + o.join(' '));
    await set(page, 'mini-n6-3', { dr: 'working' }); o = await outs(page, 'mini-n6-3'); ok(o[0] === '61.8' && o[1] === '0.0' && o[2] === '258.1' && /25 % above the sliding force/.test(await txt('mini-n6-3')), '§6 drained: 61.8 kN, no water, 258.1 kN, friction 25 % above the sliding force: ' + o.join(' '));
    bad = [];
    for (const zw of [0, 1.5, 3, 4.5]) { await set(page, 'mini-n6-3', { dr: 'blocked', zw }); o = await outs(page, 'mini-n6-3'); const R = await sm({ zw, gsat: 20 }); if (!near(num(o[0]), R.Ps, 0.051) || !near(num(o[1]), R.Pw, 0.051) || !near(num(o[2]), R.VkG, 0.051) || !near(num2(o[3])[0], R.Hd, 0.051)) bad.push(zw + ': ' + o.join(' ') + ' / ' + R.Ps + ' ' + R.Pw + ' ' + R.VkG + ' ' + R.Hd); }
    ok(!bad.length, '§6: the thrusts, the weight and the sliding force are the Lab\'s (sums14) for four water tables: ' + bad.join(' | '));
    await set(page, 'mini-n5', { part: 'heel', bar: 12, sp: 150 });
    const N = await page.evaluate(() => ({ qc: [...document.querySelectorAll('#v-notes section.nsec')].map(x => x.querySelectorAll('.qc').length), ids: [...document.querySelectorAll('#v-notes .qc')].map(q => q.getAttribute('data-qc')),
      calc: [...document.querySelectorAll('#v-notes details.calc')].map(d => !d.open && d.querySelectorAll('ol.csteps li .eqwrap svg').length === d.querySelectorAll('ol.csteps li').length) }));
    ok(N.qc.every(q => q >= 2 && q <= 3) && new Set(N.ids).size === N.ids.length, 'two or three quick checks in every section: ' + N.qc.join(' '));
    ok(N.calc.length === 6 && N.calc.every(Boolean), 'the six worked calculations (§2 to §6) are folded, every step a rendered equation');
    await page.click('#btn-lang'); await page.waitForTimeout(200); ok(await page.evaluate(() => /Cuba di sini/.test(document.getElementById('mini-n3').textContent) && /Gagal/.test(document.querySelector('#mini-n5 .mout').textContent)), 'the BM button turns the figures to Malay');
    ok(!errs.length, 'no errors: ' + errs.join(' | ')); await ctx.close();

    group('phone 390 px');
    const pc = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }), pg = await pc.newPage(), pe = []; pg.on('pageerror', e => pe.push(e.message));
    await pg.goto(PAGE + '#notes'); await pg.waitForFunction(() => window.RZ && window.RZMini); await pg.evaluate(() => RZ.show('notes')); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no sideways scroll in the Notes');
    for (const id of ['mini-n1', 'mini-n2', 'mini-n3', 'mini-n4', 'mini-n5', 'mini-n6', 'mini-n6-2', 'mini-n6-3']) {
      const r = await pg.evaluate(id => { const m = document.getElementById(id), cs = m.querySelectorAll('.mctl input[type=range], .mctl .mseg'), last = cs[cs.length - 1];
        scrollTo(0, last.getBoundingClientRect().bottom + scrollY - innerHeight + 30); const f = m.querySelector('.mfig').getBoundingClientRect(), o = m.querySelector('.mout').getBoundingClientRect(), l = last.getBoundingClientRect(), nav = document.querySelector('.navwrap').getBoundingClientRect(), s = m.querySelector('svg').getBoundingClientRect();
        return { view: f.top >= nav.bottom - 1 && o.bottom <= l.top + 1 && l.bottom <= innerHeight, texts: [...m.querySelectorAll('svg text')].filter(t => { const b = t.getBoundingClientRect(); return b.left < s.left - 1 || b.right > s.right + 1 || b.top < s.top - 1 || b.bottom > s.bottom + 1; }).map(t => t.textContent),
          small: [...m.querySelectorAll('input[type=range], .mseg button')].filter(e => e.getBoundingClientRect().height < 35.5).length }; }, id);
      ok(r.view, `${id}: the drawing and the numbers are in view above the last control`); ok(!r.texts.length, `${id}: no label leaves the drawing: ${r.texts.join(' / ')}`); ok(!r.small, `${id}: controls at least 36 px high`);
    }
    ok(!pe.length, 'no errors: ' + pe.join(' | ')); await pc.close();
  } catch (e) { fails++; console.log('   FAIL the test stopped: ' + e.message); }
  await browser.close();
  console.log(`${total} checks, ${fails} failure${fails === 1 ? '' : 's'}`); process.exit(fails ? 1 : 0);
})();
