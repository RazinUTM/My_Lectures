// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Column Lab, tab 7: the viewer of the 3D model (a column in its storey).

   What: draws the model that labs/column.html describes: the column, the beams framing in at both floors,
   a footing when the bottom end is a base, the bars and links, a cut section, and on top of the picture the
   dimension lines, the labels and the idealised buckled shape. The user turns it (drag), moves it (two
   fingers, or Shift + drag) and zooms it (pinch, Ctrl + wheel, the buttons).

   How to call it (column.html does, the first time tab 7 is opened):
     import('./column3d.js').then(mod => { const v = mod.createViewer(stageElement); v.update(model); });
   The model is plain numbers and label texts; its fields are listed at build() below. Lengths are in mm.

   Why it is like this: every formula, number and word stays in column.html, with the rest of the course
   method, so this file only draws. The solids go through three.js (WebGL, self-hosted in ./vendor); the
   dimension lines, labels and buckled shape are an SVG and HTML layer placed by projecting 3D points, so
   they stay sharp, follow the page's fonts and themes, and are never hidden behind the concrete. The camera
   is orthographic in every view: an elevation, a plan and a section are then true to scale, and turning the
   model from one to the other does not change the projection.

   Axes: the column stands along three.js Y. The section axis y of the notes runs along X (h is measured
   along it) and the section axis z along Z (b is measured along it). Bending about z bends the column in
   the X–Y plane, where the beams "about z" lie. */
import * as THREE from './vendor/three-0.185.1/three.module.min.js';

const DEG = Math.PI / 180, NS = 'http://www.w3.org/2000/svg';
const PRESET = {'3d': {th: 34 * DEG, ph: 66 * DEG}, elev: {th: 0, ph: 90 * DEG}, plan: {th: 0, ph: 0.0006}, sect: {th: 0, ph: 0.0006}};
const TURN = {z: 0, y: -90 * DEG};          // turns the plane of bending about that axis to face the viewer, side 1 on the right
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

function S(tag, attrs, parent){ const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }

/* The idealised buckled shape of one axis. c = {l, l0, a, braced}: clear height, effective length, and the
   height a of the (lower) point of contraflexure above the bottom of the clear height.
   Braced:   v = s(x) minus the chord through its ends, s(x) = sin(π(x − a)/l0): zero at both ends, zero
             moment at x = a and x = a + l0, which are l0 apart.
   Unbraced: v = s(x) − s(0): no shear, the top free to sway, zero moment at x = a; the next point of zero
             moment is l0 away, outside the column, on the continuation of the curve.
   Returns the curve over the column, its continuation (unbraced), the points of zero moment, all as
   [x, v] with v scaled so that its largest value over the column is 1. */
export function modeShape(c, n = 56){
  const {l, l0, a, braced} = c, s = x => Math.sin(Math.PI * (x - a) / l0);
  const v = braced ? x => s(x) - (s(0) * (1 - x / l) + s(l) * x / l) : x => s(x) - s(0);
  let vmax = 1e-9; for (let i = 0; i <= n; i++) vmax = Math.max(vmax, Math.abs(v(i / n * l)));
  const P = x => [x, v(x) / vmax], pts = []; for (let i = 0; i <= n; i++) pts.push(P(i / n * l));
  if (braced) return {pts, ext: [], zero: [P(a), P(a + l0)], cut: false};
  const far = a >= l / 2 ? a - l0 : a + l0, lim = far < 0 ? Math.max(far, -l) : Math.min(far, 2 * l), from = far < 0 ? 0 : l, ext = [];
  for (let i = 0; i <= n; i++) ext.push(P(from + i / n * (lim - from)));
  return {pts, ext, zero: [P(a), P(lim)], cut: Math.abs(lim - far) > 1e-6};
}

export function createViewer(stage, opts = {}){
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canvas = document.createElement('canvas'); canvas.className = 'gl3'; canvas.setAttribute('aria-hidden', 'true');
  const ov = S('svg', {class: 'ov3', 'aria-hidden': 'true'}), lb = document.createElement('div'); lb.className = 'lb3';
  stage.append(canvas, ov, lb);
  const renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x000000, 0);
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1000, 400000);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 2.1), sun = new THREE.DirectionalLight(0xffffff, 1.5);
  sun.position.set(-0.55, 0.9, 1.1); sun.target.position.set(0, 0, -1); cam.add(sun, sun.target);   // the light travels with the viewer
  const solid = new THREE.Group(), cage = new THREE.Group(), cutG = new THREE.Group();
  scene.add(hemi, cam, solid, cage, cutG);
  const clip = new THREE.Plane(V(0, -1, 0), 0);

  let M = null, view = '3d', W = 1, Hpx = 1, raf = 0, tween = null, items = [], bbox = new THREE.Box3(), boxes = [], dead = false;
  const C = {th: PRESET['3d'].th, ph: PRESET['3d'].ph, span: 8000, t: V(0, 3000, 0), auto: true};
  const mat = {};

  /* ---------- colours, from the page's CSS variables (light and dark) ---------- */
  function cssv(name, fb){ const v = getComputedStyle(stage).getPropertyValue(name).trim(); return v || fb; }
  function theme(){
    for (const k in mat) mat[k].dispose();
    const ink = cssv('--ink-2', '#47443d'), s2 = cssv('--surface-2', '#eeece6');
    const dark = new THREE.Color(cssv('--bg', '#e6e4df')).getHSL({}).l < 0.4;
    // on the dark theme the page's concrete is close to its background, so the solids are drawn a step lighter
    const edge = new THREE.Color(cssv(dark ? '--ink-3' : '--concrete-edge', '#9c978c')), conc = new THREE.Color(cssv('--concrete', '#d9d6ce'));
    if (dark) conc.lerp(new THREE.Color(cssv('--concrete-edge', '#77726a')), 0.45);
    hemi.intensity = dark ? 2.4 : 2.1; sun.intensity = dark ? 1.8 : 1.5;
    mat.conc = new THREE.MeshLambertMaterial({color: conc, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1});
    mat.ghost = new THREE.MeshLambertMaterial({color: conc, transparent: true, opacity: dark ? 0.34 : 0.3, depthWrite: false});
    mat.other = new THREE.MeshLambertMaterial({color: conc, transparent: true, opacity: 0.55, depthWrite: false});
    mat.foot = new THREE.MeshLambertMaterial({color: conc.clone().lerp(edge, 0.3), polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1});
    mat.edge = new THREE.LineBasicMaterial({color: edge});
    mat.steel = new THREE.MeshLambertMaterial({color: ink});
    mat.link = new THREE.MeshLambertMaterial({color: new THREE.Color(ink).lerp(conc, 0.25)});
    mat.cap = new THREE.MeshBasicMaterial({color: s2});
    mat.capedge = new THREE.LineBasicMaterial({color: ink});
    mat.flat = new THREE.MeshBasicMaterial({color: ink});
    if (M) build();
  }

  /* ---------- the solids ---------- */
  function wipe(g){ for (const o of [...g.children]){ g.remove(o); if (o.geometry) o.geometry.dispose(); if (o.dispose) o.dispose(); } }
  function addBox(g, x0, x1, y0, y1, z0, z1, m){
    if (!(x1 > x0 && y1 > y0 && z1 > z0)) return;
    const geo = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), me = new THREE.Mesh(geo, m);
    me.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); g.add(me);
    const ed = new THREE.LineSegments(new THREE.EdgesGeometry(geo), mat.edge); ed.position.copy(me.position); g.add(ed);
    bbox.expandByPoint(V(x0, y0, z0)).expandByPoint(V(x1, y1, z1)); boxes.push([x0, x1, y0, y1, z0, z1]);
  }
  const stubOf = L => clamp(250 * L, 1200, 2000);       // a beam is drawn for a quarter of its span, 1.2 to 2.0 m
  /* The model: {shape 'rect'|'circ', b, h (the diameter when circular), H, base 'same'|'fixed'|'pinned', axis 'z'|'y',
     bz and by {w, d, L1, L2} (the beams about z run along y, the beams about y along z; a span of 0 is no beam),
     ax {z, y} each {ok, l, l0, a, braced, mech}, lay {dims, bars, shape},
     det {cn, lk, phi, pos [[y, z]], ties [[[y, z], [y, z]]], lev [heights of the links], zone, top},
     cut (the height of the section), txt {...} the label texts (HTML)}. geo() gives the sizes drawn. */
  function geo(){
    const m = M, circ = m.shape === 'circ', b = circ ? m.h : m.b, h = m.h, H = m.H;
    const on = B => B.w > 0 && B.d > 0 && (B.L1 > 0 || B.L2 > 0), dz = on(m.bz) ? m.bz.d : 0, dy = on(m.by) ? m.by.d : 0, dmax = Math.max(dz, dy);
    const stub = clamp(0.18 * H, 500, 900), tf = 450;
    return {circ, b, h, H, dz, dy, dmax, stub, tf, half: {z: h / 2, y: b / 2}, yTop: H + stub, yBot: m.base === 'same' ? -(dmax + stub) : 0,
            Lf: Math.max(3 * h, 1400), Bf: Math.max(3 * b, 1400),
            side: {z: m.bz.L1 > 0 || !(m.bz.L2 > 0) ? 1 : -1, y: m.by.L1 > 0 || !(m.by.L2 > 0) ? 1 : -1}};
  }
  function build(){
    const m = M, g = geo(), {circ, b, h, H} = g;
    wipe(solid); wipe(cage); wipe(cutG); bbox.makeEmpty(); boxes = [];
    const see = m.lay.bars || m.lay.shape;
    // column
    if (circ){
      const len = g.yTop - g.yBot, cg = new THREE.CylinderGeometry(h / 2, h / 2, len, 56), me = new THREE.Mesh(cg, see ? mat.ghost : mat.conc);
      me.position.y = (g.yTop + g.yBot) / 2; solid.add(me);
      const ed = new THREE.LineSegments(new THREE.EdgesGeometry(cg, 30), mat.edge); ed.position.copy(me.position); solid.add(ed);
      bbox.expandByPoint(V(-h / 2, g.yBot, -h / 2)).expandByPoint(V(h / 2, g.yTop, h / 2));
    } else addBox(solid, -h / 2, h / 2, g.yBot, g.yTop, -b / 2, b / 2, see ? mat.ghost : mat.conc);
    // beams: the plane in view solid, the other one lighter
    const levels = m.base === 'same' ? [H, 0] : [H];
    for (const A of ['z', 'y']){
      const B = A === 'z' ? m.bz : m.by, d = A === 'z' ? g.dz : g.dy; if (!d) continue;
      const c = g.half[A], e = g.circ ? Math.sqrt(Math.max(0, c * c - B.w * B.w / 4)) : c;     // a round column: stop at the chord where the beam's faces meet it
      const lo = B.L2 > 0 ? -(c + stubOf(B.L2)) : -e, hi = B.L1 > 0 ? c + stubOf(B.L1) : e, mm = A === m.axis ? mat.conc : mat.other;
      for (const top of levels){ if (A === 'z') addBox(solid, lo, hi, top - d, top, -B.w / 2, B.w / 2, mm); else addBox(solid, -B.w / 2, B.w / 2, top - d, top, lo, hi, mm); }
    }
    if (m.base !== 'same') addBox(solid, -g.Lf / 2, g.Lf / 2, -g.tf, 0, -g.Bf / 2, g.Bf / 2, mat.foot);
    // bars and links
    const D = m.det, lk = D.lk, hx = h / 2 - D.cn - lk / 2, hz = b / 2 - D.cn - lk / 2, I4 = new THREE.Matrix4(), q = new THREE.Quaternion(), one = V(1, 1, 1);
    if (m.lay.bars && D.pos.length){
      const y0 = g.yBot + 40, y1 = g.yTop - 40, bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.5, 0.5, 1, 14), mat.steel, D.pos.length);
      D.pos.forEach((p, i) => { I4.compose(V(p[0], (y0 + y1) / 2, p[1]), q, V(D.phi, y1 - y0, D.phi)); bars.setMatrixAt(i, I4); });
      cage.add(bars);
      if (circ && hx > 0){
        const ring = new THREE.TorusGeometry(hx, lk / 2, 6, 48); ring.rotateX(Math.PI / 2);
        const links = new THREE.InstancedMesh(ring, mat.link, D.lev.length);
        D.lev.forEach((y, i) => { I4.compose(V(0, y, 0), q, one); links.setMatrixAt(i, I4); }); cage.add(links);
      } else if (hx > 0 && hz > 0){
        const per = 4 + D.ties.length, links = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat.link, D.lev.length * per);
        D.lev.forEach((y, i) => { let k = i * per;
          for (const sgn of [-1, 1]){
            I4.compose(V(0, y, sgn * hz), q, V(2 * hx + lk, lk, lk)); links.setMatrixAt(k++, I4);
            I4.compose(V(sgn * hx, y, 0), q, V(lk, lk, 2 * hz + lk)); links.setMatrixAt(k++, I4); }
          for (const t of D.ties){ const dx = t[1][0] - t[0][0], dzz = t[1][1] - t[0][1];
            I4.compose(V((t[0][0] + t[1][0]) / 2, y + lk, (t[0][1] + t[1][1]) / 2), q, V(Math.abs(dx) + D.phi + lk, lk, Math.abs(dzz) + D.phi + lk).max(V(lk, lk, lk))); links.setMatrixAt(k++, I4); } });
        cage.add(links);
      }
    }
    // the cut section, drawn flat just below the cutting plane: concrete, link, ties, bars
    const y = m.cut, flat = (geom, mt, lift) => { geom.rotateX(-Math.PI / 2); const me = new THREE.Mesh(geom, mt); me.position.y = y - lift; cutG.add(me); return me; };
    if (circ){
      flat(new THREE.CircleGeometry(h / 2, 64), mat.cap, 6);
      if (hx > 0) flat(new THREE.RingGeometry(hx - lk / 2, hx + lk / 2, 64), mat.link, 4);
    } else {
      flat(new THREE.PlaneGeometry(h, b), mat.cap, 6);
      if (hx > 0 && hz > 0){
        const rr = (w2, h2, r) => { const s = new THREE.Shape(); r = Math.min(r, w2, h2); s.moveTo(-w2 + r, -h2); s.lineTo(w2 - r, -h2); s.absarc(w2 - r, -h2 + r, r, -Math.PI / 2, 0); s.lineTo(w2, h2 - r); s.absarc(w2 - r, h2 - r, r, 0, Math.PI / 2); s.lineTo(-w2 + r, h2); s.absarc(-w2 + r, h2 - r, r, Math.PI / 2, Math.PI); s.lineTo(-w2, -h2 + r); s.absarc(-w2 + r, -h2 + r, r, Math.PI, 1.5 * Math.PI); return s; };
        const r0 = D.phi / 2 + lk, outer = rr(hx + lk / 2, hz + lk / 2, r0), inner = rr(hx - lk / 2, hz - lk / 2, Math.max(1, r0 - lk)); outer.holes.push(inner);
        flat(new THREE.ShapeGeometry(outer, 8), mat.link, 4);
        for (const t of D.ties){ const dx = Math.abs(t[1][0] - t[0][0]), dzz = Math.abs(t[1][1] - t[0][1]);
          const me = flat(new THREE.PlaneGeometry(Math.max(lk, dx + D.phi + lk), Math.max(lk, dzz + D.phi + lk)), mat.link, 3); me.position.x = (t[0][0] + t[1][0]) / 2; me.position.z = (t[0][1] + t[1][1]) / 2; }
      }
    }
    const outline = circ ? new THREE.EdgesGeometry(new THREE.CircleGeometry(h / 2, 64)) : new THREE.EdgesGeometry(new THREE.PlaneGeometry(h, b));
    outline.rotateX(-Math.PI / 2); const ol = new THREE.LineSegments(outline, mat.capedge); ol.position.y = y - 5; cutG.add(ol);
    for (const p of D.pos){ const me = flat(new THREE.CircleGeometry(D.phi / 2, 20), mat.flat, 2); me.position.x = p[0]; me.position.z = p[1]; }
    applyView(); annotate();
  }
  function applyView(){
    const cut = view === 'sect';
    renderer.clippingPlanes = cut ? [clip] : []; if (M) clip.constant = M.cut;
    cutG.visible = cut; cage.visible = !cut || !!(M && M.lay.bars);
  }

  /* ---------- the layer on top: dimension lines, the buckled shape, labels ---------- */
  function annotate(){
    ov.textContent = ''; lb.textContent = ''; items = [];
    const m = M, g = geo(), {b, h, H} = g, T = m.txt, sel = m.axis, in3 = view === '3d' || view === 'elev';
    const U = {z: V(1, 0, 0), y: V(0, 0, 1)};
    const at = (A, r, y) => U[A].clone().multiplyScalar(r).setY(y);          // a point in the plane of bending about A: r along the beams, y up
    const line = (a, bb, cls) => items.push({k: 'line', a, b: bb, el: S('path', {class: cls}, ov)});
    const poly = (pts, cls) => items.push({k: 'poly', pts, el: S('path', {class: cls}, ov)});
    const dot = (p, cls) => items.push({k: 'dot', p, el: S('circle', {class: cls, r: 4.5}, ov)});
    /* a label at a 3D point, moved by dx, dy pixels; al = 1 starts the text at the point, −1 ends it there, otherwise it is centred */
    const lab = (p, html, cls, dx, dy, al) => { if (!html) return; const e = document.createElement('div'); e.className = 'l3 ' + (cls || ''); e.innerHTML = html; lb.appendChild(e); items.push({k: 'lab', p, el: e, dx: dx || 0, dy: dy || 0, al: al > 0 ? '0' : al < 0 ? '-100%' : '-50%'}); };
    /* a dimension: extension lines p→a and q→b, the dimension line a→b with a tick at each end, the text at its middle */
    const dim = (p, q, a, bb, html, cls, o) => { items.push({k: 'dim', p, q, a, b: bb, open: o && o.open, el: S('path', {class: 'dm ' + (cls || '')}, ov)}); lab(a.clone().lerp(bb, o && o.t != null ? o.t : 0.5), html, 'dl ' + (cls || '') + (in3 ? ' mv' : ''), o && o.dx, o && o.dy); };   /* vertical in 3D and elevation: the text may slide along its line */

    if (in3){
      const A = sel, c = g.half[A], sd = g.side[A], ax = m.ax[A], B = A === 'z' ? m.bz : m.by, d = A === 'z' ? g.dz : g.dy;
      if (m.lay.dims){
        for (const A2 of view === '3d' && !m.lay.shape ? ['z', 'y'] : [sel]){ const a2 = m.ax[A2], c2 = g.half[A2], s2 = g.side[A2]; if (!a2.ok) continue;
          dim(at(A2, s2 * c2, 0), at(A2, s2 * c2, a2.l), at(A2, s2 * (c2 + 380), 0), at(A2, s2 * (c2 + 380), a2.l), T.l[A2], A2 === sel ? '' : 'mute', {t: A2 === sel ? 0.42 : 0.3}); }
        dim(at(A, sd * c, 0), at(A, sd * c, H), at(A, sd * (c + 830), 0), at(A, sd * (c + 830), H), T.H, '', {t: 0.72});
        lab(at(A, sd * (c + 420), H + 190), T.k2, 'kk');
        lab(m.base === 'same' ? at(A, sd * (c + 420), -(d + 190)) : at(A, sd * (c + 420), -(g.tf + 170)), T.k1, 'kk');
        [[1, B.L1], [-1, B.L2]].forEach(([s, L], i) => { if (d && L > 0) lab(at(A, s * (c + stubOf(L) * 0.55), H - d), T.beam[A][i], 'bm p2', 0, 15, s); });      // under the beam, reading outwards
      }
      /* heights the general link-spacing label keeps away from: the l label, the l0 label and the points of zero moment */
      const avoid = [], ms0 = m.lay.shape && ax.ok && !ax.mech ? modeShape(ax, 8) : null;
      const l0t = !ms0 ? 0.5 : ax.braced ? 0.5 : clamp((0.3 * ax.l - ms0.zero[0][0]) / ((ms0.zero[1][0] - ms0.zero[0][0]) || 1), 0.08, 0.92);
      if (ms0){ const z0 = ms0.zero[0][0], z1 = ms0.zero[1][0]; avoid.push(z0 + l0t * (z1 - z0), z0); if (!ms0.cut && z1 <= ax.l + 1e-6) avoid.push(z1); if (m.lay.dims) avoid.push(0.42 * ax.l); }
      if (m.lay.bars && m.det.lev.length){
        const D = m.det, r = -sd * c, r2 = -sd * (c + 210), top = D.top, lo = D.uni ? 0.12 * top : D.zone + 0.06 * top, hi = D.uni ? 0.88 * top : top - D.zone - 0.06 * top;
        let ys = clamp(top / 2, lo, hi), best = -1;
        if (avoid.length) for (const q of [0.5, 0.36, 0.64, 0.25, 0.75]){ const y = clamp(q * top, lo, hi), dmin = Math.min(...avoid.map(a => Math.abs(a - y))); if (dmin > best + 1e-6){ best = dmin; ys = y; } }
        if (!D.uni){
          dim(at(A, r, 0), at(A, r, D.zone), at(A, r2, 0), at(A, r2, D.zone), T.s6, 'mute');
          dim(at(A, r, top - D.zone), at(A, r, top), at(A, r2, top - D.zone), at(A, r2, top), T.s6, 'mute');
          lab(at(A, r2, ys), T.s, 'dl mute mv');
        } else lab(at(A, r2, ys), T.s6, 'dl mute mv');
      }
      if (m.lay.shape){
        if (ax.ok && !ax.mech){
          const ms = modeShape(ax), amp = 0.12 * ax.l, cls = ax.braced ? 'br' : 'un', P = p => at(A, -sd * amp * p[1], p[0]);
          line(at(A, 0, 0), at(A, 0, ax.l), 'cl');
          if (ms.ext.length) poly(ms.ext.map(P), 'bk ext ' + cls);
          poly(ms.pts.map(P), 'bk ' + cls);
          const z0 = ms.zero[0], z1 = ms.zero[1], rr = -sd * (Math.max(c, amp * Math.max(Math.abs(z0[1]), Math.abs(z1[1]))) + amp + 300);
          dim(P(z0), P(z1), at(A, rr, z0[0]), at(A, rr, z1[0]), T.l0, cls, {open: ms.cut, t: l0t});   // the text stays beside the column
          dot(P(z0), 'zm ' + cls); if (!ms.cut) dot(P(z1), 'zm ' + cls);
          lab(P(z0), T.zero, 'zl p2 mv', -sd * 30, -14);
        } else lab(at(A, 0, (ax.l || H) / 2), ax.mech ? T.mech : T.err, 'dl un');
      }
    }
    const top = view === 'sect' ? m.cut : g.yTop, off = view === 'sect' ? 0.3 * Math.max(b, h) + 30 : 330, arm = view === 'sect' ? 15 : 170;   /* in the section the axes stop just past the edge, short of the dimension lines */
    if (!in3 && m.lay.dims){
      dim(V(-h / 2, top, b / 2), V(h / 2, top, b / 2), V(-h / 2, top, b / 2 + off), V(h / 2, top, b / 2 + off), T.h, '');
      if (!g.circ) dim(V(-h / 2, top, -b / 2), V(-h / 2, top, b / 2), V(-h / 2 - off, top, -b / 2), V(-h / 2 - off, top, b / 2), T.b, '');
    }
    if (view === 'plan' && m.lay.dims) for (const A of ['z', 'y']){ const B = A === 'z' ? m.bz : m.by, d = A === 'z' ? g.dz : g.dy, c = g.half[A];
      [[1, B.L1], [-1, B.L2]].forEach(([s, L], i) => { if (d && L > 0) lab(at(A, s * (c + stubOf(L) * 0.62), H), T.beam[A][i] + (i === 0 || !(B.L1 > 0) ? '<br><i>' + T.about[A] + '</i>' : ''), 'bm' + (i ? ' p2' : '')); }); }
    if (view === 'sect'){
      const D = m.det, hx = h / 2 - D.cn - D.lk / 2;
      if (m.lay.dims && hx > 0){
        dim(V(h / 2 - D.cn, top, -b / 4), V(h / 2, top, -b / 4), V(h / 2 - D.cn, top, -b / 2 - off * 0.55), V(h / 2, top, -b / 2 - off * 0.55), T.cn, '', {dx: 44, dy: -15});
        if (D.pos.length){ const p = D.pos.reduce((a, c) => (c[0] + c[1] < a[0] + a[1] ? c : a)), e = V(-h / 2 - off * 0.75, top, -b / 2 - off * 0.7); line(V(p[0], top, p[1]), e, 'ld'); lab(e, T.bars, 'dl mv', -20, -8); }
        const e2 = V(h / 2 + off * 0.8, top, b / 2 + off * 0.2); line(V(hx, top, b / 8), e2, 'ld'); lab(e2, T.links, 'dl mv', 34, 12);
      }
    }
    // the section axes y and z, through the centroid
    line(V(0, top, 0), V(g.half.z + arm, top, 0), 'axn'); lab(V(g.half.z + arm, top, 0), 'y', 'axl mv', 9, 0);
    line(V(0, top, 0), V(0, top, g.half.y + arm), 'axn'); lab(V(0, top, g.half.y + arm), 'z', 'axl mv', 0, 9);
    if (m.base === 'pinned' && in3) dot(V(0, 0, 0), 'pin');
    measure(); invalidate();
  }
  const pv = new THREE.Vector3();
  function px(p){ pv.copy(p).project(cam); return [(pv.x + 1) / 2 * W, (1 - pv.y) / 2 * Hpx]; }
  const f1 = n => n.toFixed(1);
  function measure(){ for (const it of items) if (it.k === 'lab'){ it.w = it.el.offsetWidth; it.h = it.el.offsetHeight; it.mv = it.el.classList.contains('mv'); } }
  /* A label marked mv (the link spacing, M = 0, the axes, the section's bars and links) moves up or down, in steps of its own height,
     until it covers no other label; the dimension texts stay where their lines are. */
  function settleLabels(){
    const L = items.filter(it => it.k === 'lab' && it.w), r = it => { const s = px(it.p), x = s[0] + it.dx - it.w * (it.al === '0' ? 0 : it.al === '-100%' ? 1 : 0.5), y = s[1] + it.dy - it.h / 2; return [x, y, x + it.w, y + it.h]; };
    const hit = (a, b) => a[0] < b[2] - 1 && b[0] < a[2] - 1 && a[1] < b[3] - 1 && b[1] < a[3] - 1, placed = [];
    for (const it of L){ it.ny = 0; if (!it.mv) placed.push(r(it)); }
    for (const it of L){ if (!it.mv) continue; const q = r(it);
      for (const k of [0, 1, -1, 2, -2, 3, -3, 4, -4]){ const d = k * (it.h + 3), t = [q[0], q[1] + d, q[2], q[3] + d]; if (!placed.some(p => hit(p, t))){ it.ny = d; break; } }
      placed.push([q[0], q[1] + it.ny, q[2], q[3] + it.ny]); }
  }
  function place(){
    settleLabels();
    for (const it of items){
      if (it.k === 'line'){ const a = px(it.a), b = px(it.b); it.el.setAttribute('d', `M${f1(a[0])},${f1(a[1])}L${f1(b[0])},${f1(b[1])}`); }
      else if (it.k === 'poly'){ let d = ''; it.pts.forEach((p, i) => { const s = px(p); d += (i ? 'L' : 'M') + f1(s[0]) + ',' + f1(s[1]); }); it.el.setAttribute('d', d); }
      else if (it.k === 'dot'){ const s = px(it.p); it.el.setAttribute('cx', f1(s[0])); it.el.setAttribute('cy', f1(s[1])); }
      else if (it.k === 'lab'){ const s = px(it.p); it.el.style.transform = `translate(${f1(s[0] + it.dx)}px,${f1(s[1] + it.dy + (it.ny || 0))}px) translate(${it.al},-50%)`; }
      else if (it.k === 'dim'){
        const p = px(it.p), q = px(it.q), a = px(it.a), b = px(it.b), seg = (u, v, t0, t1) => `M${f1(u[0] + (v[0] - u[0]) * t0)},${f1(u[1] + (v[1] - u[1]) * t0)}L${f1(u[0] + (v[0] - u[0]) * t1)},${f1(u[1] + (v[1] - u[1]) * t1)}`;
        let dx = b[0] - a[0], dy = b[1] - a[1]; const L = Math.hypot(dx, dy) || 1; dx /= L; dy /= L;
        const tick = s => { const tx = (dx - dy) * 5, ty = (dy + dx) * 5; return `M${f1(s[0] - tx)},${f1(s[1] - ty)}L${f1(s[0] + tx)},${f1(s[1] + ty)}`; };
        const head = s => `M${f1(s[0] - dx * 9 - dy * 4)},${f1(s[1] - dy * 9 + dx * 4)}L${f1(s[0])},${f1(s[1])}L${f1(s[0] - dx * 9 + dy * 4)},${f1(s[1] - dy * 9 - dx * 4)}`;
        it.el.setAttribute('d', seg(p, a, 0.12, 1.06) + (it.open ? '' : seg(q, b, 0.12, 1.06)) + seg(a, b, 0, 1) + tick(a) + (it.open ? head(b) : tick(b)));
      }
    }
  }

  /* ---------- camera ---------- */
  function axes(){ const sp = Math.sin(C.ph), dir = V(sp * Math.sin(C.th), Math.cos(C.ph), sp * Math.cos(C.th)), right = V(Math.cos(C.th), 0, -Math.sin(C.th)), up = right.clone().cross(dir).negate(); return {dir, right, up}; }
  function setCam(){
    const asp = W / Hpx, a = axes();
    cam.left = -C.span * asp / 2; cam.right = C.span * asp / 2; cam.top = C.span / 2; cam.bottom = -C.span / 2;
    cam.position.copy(C.t).addScaledVector(a.dir, 150000); cam.up.copy(a.up); cam.lookAt(C.t); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
  }
  function target(){            // what the view should hold: the whole model, or the section
    const g = geo(), bx = new THREE.Box3();
    if (view === 'sect'){ const e = 0.62 * Math.max(g.b, g.h) + 60; bx.set(V(-g.h / 2 - e, M.cut, -g.b / 2 - e), V(g.h / 2 + e, M.cut, g.b / 2 + e)); return bx; }
    bx.copy(bbox);
    if (view !== 'plan'){ const A = M.axis, c = g.half[A], ax = M.ax[A], sd = g.side[A], e = A === 'z' ? V(1, 0, 0) : V(0, 0, 1);
      if (M.lay.dims) bx.expandByPoint(e.clone().multiplyScalar(sd * (c + 900)).setY(0));
      if (M.lay.shape && ax.ok && !ax.mech){ const ms = modeShape(ax, 12), amp = 0.12 * ax.l;
        bx.expandByPoint(e.clone().multiplyScalar(-sd * (c + 2 * amp + 420)).setY(0));
        for (const p of ms.ext) bx.expandByPoint(e.clone().multiplyScalar(-sd * amp * p[1]).setY(p[0])); } }
    return bx;
  }
  function fitGeo(){
    if (!M) return; const bx = target(), a = axes(), ctr = bx.getCenter(V(0, 0, 0)); let eu = 0, er = 0;
    for (let i = 0; i < 8; i++){ const p = V(i & 1 ? bx.max.x : bx.min.x, i & 2 ? bx.max.y : bx.min.y, i & 4 ? bx.max.z : bx.min.z).sub(ctr); eu = Math.max(eu, Math.abs(p.dot(a.up))); er = Math.max(er, Math.abs(p.dot(a.right))); }
    const padX = Math.min(64, W * 0.13), padY = Math.min(46, Hpx * 0.1);
    return {t: ctr, span: Math.max(2 * eu * Hpx / (Hpx - 2 * padY), 2 * er * Hpx / (W - 2 * padX), 400)};
  }
  /* The labels are text of a fixed size in pixels, so a fit of the geometry alone can leave them outside the stage
     (a narrow phone, a plan with no beams). The view is widened and moved until every label shown is inside. */
  function fitNow(){
    const f = fitGeo(); if (!f) return f;
    const keep = {span: C.span, t: C.t.clone()}, m = 8, bx = target();
    for (let it = 0; it < 6; it++){
      C.span = f.span; C.t.copy(f.t); setCam();
      let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, over = false;
      const add = (l, r, t, b) => { x0 = Math.min(x0, l); x1 = Math.max(x1, r); y0 = Math.min(y0, t); y1 = Math.max(y1, b); };
      for (let i = 0; i < 8; i++){ const s = px(V(i & 1 ? bx.max.x : bx.min.x, i & 2 ? bx.max.y : bx.min.y, i & 4 ? bx.max.z : bx.min.z)); add(s[0], s[0], s[1], s[1]); }
      for (const i of items){ if (i.k !== 'lab') continue; const w = i.el.offsetWidth, h = i.el.offsetHeight; if (!w) continue;
        const s = px(i.p), cx = s[0] + i.dx, cy = s[1] + i.dy, l = cx - w * (i.al === '0' ? 0 : i.al === '-100%' ? 1 : 0.5);
        if (l < m || l + w > W - m || cy - h / 2 < m || cy + h / 2 > Hpx - m) over = true; add(l, l + w, cy - h / 2, cy + h / 2); }
      if (!over || !(x1 > x0)) break;
      const a = axes(), k = C.span / Hpx;            // move the centre to the middle of everything, then widen just enough
      f.t = f.t.clone().addScaledVector(a.right, ((x0 + x1) / 2 - W / 2) * k).addScaledVector(a.up, -((y0 + y1) / 2 - Hpx / 2) * k);
      f.span *= Math.max(1.02, Math.min(3, Math.max((x1 - x0) / (W - 2 * m), (y1 - y0) / (Hpx - 2 * m))));
    }
    C.span = keep.span; C.t.copy(keep.t); setCam();
    return f;
  }
  function refit(){
    if (tween){      // the model changed while the view was turning: aim the turn at the new fit
      const th = C.th, ph = C.ph; C.th = tween.a.th + tween.d.th; C.ph = tween.a.ph + tween.d.ph; const f = fitNow(); C.th = th; C.ph = ph;
      if (f){ tween.b = f; tween.d.span = f.span - tween.a.span; } }
    else { const f = fitNow(); if (f){ C.t.copy(f.t); C.span = f.span; } }
    invalidate();
  }
  function invalidate(){ if (!raf && !dead) raf = requestAnimationFrame(frame); }
  function frame(now){
    raf = 0; if (dead || !M) return;
    if (tween){ const k = Math.min(1, (now - tween.t0) / tween.ms), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      C.th = tween.a.th + tween.d.th * e; C.ph = tween.a.ph + tween.d.ph * e; C.span = tween.a.span + tween.d.span * e; C.t.lerpVectors(tween.a.t, tween.b.t, e);
      if (k >= 1) tween = null; else invalidate(); }
    setCam(); renderer.render(scene, cam); place();
  }
  function go(th, ph, instant){        // turn to a direction and fit; the turn takes the short way round
    const keep = {th: C.th, ph: C.ph, span: C.span, t: C.t.clone()};
    C.th = th; C.ph = ph; const f = fitNow() || {t: keep.t, span: keep.span};
    let dth = th - keep.th; dth = Math.atan2(Math.sin(dth), Math.cos(dth));
    if (instant || reduce){ C.t.copy(f.t); C.span = f.span; tween = null; }
    else { Object.assign(C, {th: keep.th, ph: keep.ph, span: keep.span}); C.t.copy(keep.t);
      tween = {t0: performance.now(), ms: 420, a: keep, b: f, d: {th: dth, ph: ph - keep.ph, span: f.span - keep.span}}; }
    C.auto = true; invalidate();
  }
  function setView(name, instant){
    if (!PRESET[name]) name = '3d';
    view = name; if (!M) return; applyView(); annotate();
    const p = PRESET[name], turn = name === 'plan' || name === 'sect' ? 0 : TURN[M.axis];
    go(p.th + turn, p.ph, instant);
  }
  function resize(){
    const w = Math.max(1, Math.round(stage.clientWidth)), h = Math.max(1, Math.round(stage.clientHeight)); if (w === W && h === Hpx && renderer.domElement.width) return;
    W = w; Hpx = h; renderer.setSize(W, Hpx, false); ov.setAttribute('viewBox', `0 0 ${W} ${Hpx}`); ov.setAttribute('width', W); ov.setAttribute('height', Hpx);
    stage.classList.toggle('nar', W < 460); measure();
    if (C.auto) refit(); else invalidate();
  }

  /* ---------- pointer, wheel and keys ---------- */
  const ptr = new Map(); let pinch = null;
  function land(){ if (!tween) return; C.th = tween.a.th + tween.d.th; C.ph = tween.a.ph + tween.d.ph; C.span = tween.b.span; C.t.copy(tween.b.t); tween = null; }   // finish a turn at once
  function pan(dx, dy){ land(); const a = axes(), k = C.span / Hpx; C.t.addScaledVector(a.right, -dx * k).addScaledVector(a.up, dy * k); C.auto = false; invalidate(); }
  function zoom(f, cx, cy){
    land(); const s = clamp(C.span * f, 150, 120000), r = s / C.span;
    if (cx != null){ const a = axes(), k = C.span / Hpx, ox = (cx - W / 2) * k, oy = -(cy - Hpx / 2) * k; C.t.addScaledVector(a.right, ox * (1 - r)).addScaledVector(a.up, oy * (1 - r)); }
    C.span = s; C.auto = false; invalidate();
  }
  function turn(dth, dph){ land(); C.th += dth; C.ph = clamp(C.ph + dph, 0.0006, Math.PI - 0.0006); tween = null; invalidate(); if (opts.onTurn) opts.onTurn(); }
  function down(e){ if (e.target.closest && e.target.closest('button,a,input')) return; stage.setPointerCapture && stage.setPointerCapture(e.pointerId); ptr.set(e.pointerId, {x: e.clientX, y: e.clientY, pan: e.button === 1 || e.button === 2 || e.shiftKey}); pinch = null; }
  function move(e){
    const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
    if (ptr.size === 1){ if (p.pan) pan(dx, dy); else turn(-dx * 0.0075, -dy * 0.0075); }
    else if (ptr.size === 2){ const [a, b] = [...ptr.values()], d = Math.hypot(a.x - b.x, a.y - b.y), r = stage.getBoundingClientRect(), cx = (a.x + b.x) / 2 - r.left, cy = (a.y + b.y) / 2 - r.top;
      if (pinch){ if (d > 0 && pinch.d > 0) zoom(pinch.d / d, cx, cy); pan(cx - pinch.cx, cy - pinch.cy); } pinch = {d, cx, cy}; }
    e.preventDefault();
  }
  function upp(e){ ptr.delete(e.pointerId); pinch = null; }
  function wheel(e){     // plain wheel scrolls the page; Ctrl or ⌘ + wheel (and a trackpad pinch) zooms; in full screen the wheel zooms
    if (!(e.ctrlKey || e.metaKey || (opts.wheelZoom && opts.wheelZoom()))) return;
    e.preventDefault(); const r = stage.getBoundingClientRect(); zoom(Math.exp(clamp(e.deltaY, -60, 60) * (e.ctrlKey ? 0.012 : 0.004)), e.clientX - r.left, e.clientY - r.top);
  }
  function key(e){
    const k = e.key, st = 8 * DEG;
    if (k === 'ArrowLeft') turn(-st, 0); else if (k === 'ArrowRight') turn(st, 0); else if (k === 'ArrowUp') turn(0, -st); else if (k === 'ArrowDown') turn(0, st);
    else if (k === '+' || k === '=') zoom(1 / 1.2); else if (k === '-' || k === '_') zoom(1.2); else if (k === '0') { C.auto = true; refit(); } else return;
    e.preventDefault();
  }
  stage.addEventListener('pointerdown', down); stage.addEventListener('pointermove', move); stage.addEventListener('pointerup', upp); stage.addEventListener('pointercancel', upp);
  stage.addEventListener('wheel', wheel, {passive: false}); stage.addEventListener('keydown', key);
  stage.addEventListener('contextmenu', e => e.preventDefault());
  stage.addEventListener('dblclick', () => { C.auto = true; refit(); });
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); });
  canvas.addEventListener('webglcontextrestored', () => { theme(); });
  const ro = 'ResizeObserver' in window ? new ResizeObserver(resize) : null; if (ro) ro.observe(stage); else window.addEventListener('resize', resize);

  theme(); resize();
  return {
    update(model){ const first = !M, ax = M && M.axis; M = model; build(); if (first) setView(view, true); else if (ax !== model.axis && view !== 'plan' && view !== 'sect') go((tween ? tween.a.th + tween.d.th : C.th) + TURN[model.axis] - TURN[ax], tween ? tween.a.ph + tween.d.ph : C.ph); /* from where a running turn was heading */ else if (C.auto) refit(); else invalidate(); },
    setView, theme, resize,
    zoom(f){ zoom(f); }, fit(){ C.auto = true; refit(); },
    get view(){ return view; },
    state(){ return {view, th: C.th, ph: C.ph, span: C.span, items: items.length, W, H: Hpx, boxes: boxes.map(b => b.slice())}; },
    dispose(){ dead = true; if (ro) ro.disconnect(); cancelAnimationFrame(raf); wipe(solid); wipe(cage); wipe(cutG); for (const k in mat) mat[k].dispose(); renderer.dispose(); canvas.remove(); ov.remove(); lb.remove(); }
  };
}
