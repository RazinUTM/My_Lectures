/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 5 (Frame Analysis III: wind on an unbraced frame, MS 1553:2002), in §3 to §6 of the
   notes (§1 and §2 set out the frames and the procedures: no variable to move):
     u5-speed  §3  terrain, importance, zone and the level -> M_z,cat, V_sit, V_des and V_des,z                 (Eqs (5.1), (5.2))
     u5-press  §4  the face the wind blows on, n_a and the terrain -> C_p,e, C_dyn and the pressures            (Eqs (5.3) to (5.5))
     u5-force  §5  B_w, n_a and the importance -> W_k at each floor, their sum and the minimum wind load        (Eq. (5.6))
     u5-low    §6  a low-rise building by Appendix A -> net pressures, p_avg and the minimum of 0.65 kN/m2     (Eq. (5.7))
     u5-imp    §6  l, m and the vertical load of a floor -> alpha_h, alpha_m, theta_i and H_i                   (Eqs (5.8), (5.9))
   The framework is ../../shared/mini.js. Starting values: the course building of Worked Example 5.1 (25 m, seven
   storeys, wind on the 51 m face) and the three-storey building of Faded Example 5.2. wind() is a copy of WM.wind
   of the Wind Lab (labs/wind.html), with its tables; web/functest_mini.cjs checks the numbers against the notes and
   against the Lab. Fixed and said on the page: storeys of 4.0 m (ground) and 3.5 m; plan 51 m x 18 m; frame ABCD
   between bays of 4 m and 5 m unless B_w is moved; in §3 the roof at 25 m; in §4 and §5 Zone I (33.5 m/s). */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  var MZ_H = [3, 5, 10, 15, 20, 30, 40, 50, 75, 100, 150, 200, 250, 300, 400, 500],
      MZ = { 1: [0.99, 1.05, 1.12, 1.16, 1.19, 1.22, 1.24, 1.25, 1.27, 1.29, 1.31, 1.32, 1.34, 1.35, 1.37, 1.38], 2: [0.85, 0.91, 1.00, 1.05, 1.08, 1.12, 1.16, 1.18, 1.22, 1.24, 1.27, 1.29, 1.31, 1.32, 1.35, 1.37],
             3: [0.75, 0.75, 0.83, 0.89, 0.94, 1.00, 1.04, 1.07, 1.12, 1.16, 1.21, 1.24, 1.27, 1.29, 1.32, 1.35], 4: [0.75, 0.75, 0.75, 0.75, 0.75, 0.80, 0.85, 0.90, 0.98, 1.03, 1.11, 1.16, 1.20, 1.23, 1.28, 1.31] },
      MZA_H = [3, 5, 10, 15], MZA = { 1: [0.99, 1.05, 1.12, 1.16], 2: [0.85, 0.91, 1.00, 1.05], 3: [0.75, 0.75, 0.83, 0.89], 4: [0.75, 0.75, 0.75, 0.75] },
      IH = { 1: [0.17, 0.16, 0.16, 0.15, 0.15, 0.14, 0.13, 0.13, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07, 0.07, 0.06], 2: [0.21, 0.20, 0.18, 0.18, 0.17, 0.16, 0.16, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10, 0.09, 0.08, 0.07],
             3: [0.27, 0.27, 0.24, 0.22, 0.21, 0.20, 0.19, 0.19, 0.18, 0.17, 0.15, 0.14, 0.13, 0.12, 0.11, 0.10], 4: [0.34, 0.34, 0.34, 0.34, 0.34, 0.34, 0.30, 0.27, 0.25, 0.23, 0.21, 0.20, 0.18, 0.17, 0.15, 0.14] },
      IMP = { 1: 0.87, 2: 1.0, 3: 1.15, 4: 1.15 }, ROM = { 1: "I", 2: "II", 3: "III" };
  function interp(xs, ys, x) { if (x <= xs[0]) return ys[0]; if (x >= xs[xs.length - 1]) return ys[ys.length - 1]; for (var i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (x - xs[i - 1]) / (xs[i] - xs[i - 1]) * (ys[i] - ys[i - 1]); return ys[ys.length - 1]; }
  function mzcat(tc, z) { return interp(MZ_H, MZ[tc], z); }
  function mzA(tc, z) { return interp(MZA_H, MZA[tc], z); }
  function cpeLee(db) { return interp([1, 2, 4], [-0.5, -0.3, -0.2], db); }
  function cdyn(h, s, b, na, Vdes, Ih, gv, xi) {
    var Lh = 1000 * Math.pow(h / 10, 0.25), Bs = 1 / (1 + Math.sqrt(36 * (h - s) * (h - s) + 64 * b * b) / Lh), f1 = 3.5 * na * h * (1 + gv * Ih) / Vdes, f2 = 4 * na * b * (1 + gv * Ih) / Vdes, S = 1 / ((1 + f1) * (1 + f2)),
        N = na * Lh * (1 + gv * Ih) / Vdes, Et = 0.47 * N / Math.pow(2 + N, 5 / 6), gR = Math.sqrt(2 * Math.log(600 * na));
    return { Lh: Lh, Bs: Bs, S: S, N: N, Et: Et, gR: gR, Ih: Ih, Cdyn: (1 + 2 * Ih * Math.sqrt(gv * gv * Bs + gR * gR * S * Et / xi)) / (1 + 2 * gv * Ih) };
  }
  /* b: {proc "anal"|"simp", Vs, icat, tcat, n (storeys), hg, ht, bw, dw, na, Lw1, Lw2}: WM.wind of the Wind Lab */
  function wind(b) {
    var n = Math.max(2, Math.min(12, b.n)), H = b.hg + (n - 1) * b.ht, lv = [], k, r = { H: H, db: b.dw / b.bw }, mzf, pwf, sp = 0, cd, key;
    for (k = n; k >= 1; k--) lv.push({ k: k, roof: k === n, z: b.hg + (k - 1) * b.ht, hT: k === n ? b.ht / 2 : k === 1 ? (b.ht + b.hg) / 2 : b.ht });
    if (b.proc === "simp") {
      r.Mzh = mzA(b.tcat, H); r.q0 = 0.613 * b.Vs * b.Vs / 1000; r.cpl = cpeLee(r.db); r.cpw = 0.8; r.Cdyn = 1; r.Iw = 1; r.pL = r.q0 * r.Mzh * r.Mzh * r.cpl;
      mzf = function (z) { return mzA(b.tcat, z); }; pwf = function (z) { var m = mzf(z); return r.q0 * m * m * 0.8; };
    } else {
      r.Mzh = mzcat(b.tcat, H); r.Vsit = b.Vs * r.Mzh; r.Iw = IMP[b.icat] || 1; r.Vdes = r.Vsit * r.Iw; r.cpl = cpeLee(r.db); r.cpw = 0.8;
      cd = b.na > 1 ? { Cdyn: 1 } : cdyn(H, 0, b.bw, b.na, r.Vdes, interp(MZ_H, IH[b.tcat], H), 3.7, 0.05); for (key in cd) r[key] = cd[key];
      r.pL = 0.613 * r.Vdes * r.Vdes * r.cpl * r.Cdyn / 1000;
      mzf = function (z) { return mzcat(b.tcat, z); }; pwf = function (z) { var v = r.Vdes * mzf(z) / r.Mzh; return 0.613 * v * v * 0.8 * r.Cdyn / 1000; };
    }
    r.levels = lv.map(function (l) { l.mz = mzf(l.z); l.pw = pwf(l.z); l.pt = l.pw - r.pL; sp += l.pt * l.hT; l.vz = r.Vdes ? r.Vdes * l.mz / r.Mzh : null; return l; });
    r.pbot = pwf(b.hg / 4) - r.pL; r.pavg = (sp + r.pbot * b.hg / 2) / H; r.kmin = Math.max(1, 0.65 / r.pavg); r.Bw = (b.Lw1 + b.Lw2) / 2;
    r.levels.forEach(function (l) { l.Wk = l.pt * r.Bw * l.hT * r.kmin; }); r.Wtot = r.levels.reduce(function (a, l) { return a + l.Wk; }, 0);
    return r;
  }
  function right(g, xTail, xTip, y, cls) { g.line(xTail, y, xTip - 2, y, cls || "acc"); g.poly([[xTip - 8, y - 4], [xTip - 1, y], [xTip - 8, y + 4]], cls || "acc"); }
  function lname(g, l) { return l.roof ? g.L(["Roof", "Bumbung"]) : g.L(["L", "A"]) + l.k; }
  /* an elevation of the frame with the force at each floor */
  function elevation(g, s, r, W, H) {
    var x0 = 118, x1 = W - 62, yt = 16, yb = H - 20, kz = (yb - yt) / r.H, m = 0, i, c;
    r.levels.forEach(function (l) { m = Math.max(m, l.Wk); });
    for (c = 0; c < 4; c++) g.line(x0 + (x1 - x0) * c / 3, yt, x0 + (x1 - x0) * c / 3, yb, "mut");
    g.line(x0 - 14, yb, x1 + 10, yb, "ink thick");
    r.levels.forEach(function (l) { var y = yb - l.z * kz; g.line(x0, y, x1, y, "ink"); right(g, x0 - 8 - 46 * l.Wk / m, x0 - 2, y); g.text(x0 - 60, y + 4, fx(l.Wk, 2), "num", "e"); g.text(x1 + 4, y + 4, lname(g, l), "mu sm"); });
    g.text(8, H - 4, "W_k (kN)", "mu sm");
  }

  /* ------------------------------------------------------------------ §3: the design wind speed */
  var HR = 25;
  RZMini.add("u5-speed", {
    title: ["From the map to the design wind speed", "Daripada peta kepada design wind speed"],
    lead: ["The course building: roof at 25 m, terrain category 3, importance category III, Zone I. Change the terrain, the importance and the zone, and move the level z up the building.",
           "Bangunan kursus: bumbung pada 25 m, terrain category 3, importance category III, Zone I. Ubah terrain, importance dan zon, dan gerakkan aras z ke atas bangunan."],
    state: { tc: 3, ic: 3, vs: 33.5, z: 4 },
    controls: [
      { k: "tc", type: "seg", label: ["Terrain category", "Terrain category"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] },
      { k: "ic", type: "seg", label: ["Importance category", "Importance category"], opts: [[1, "I"], [2, "II"], [3, "III, IV"]] },
      { k: "vs", type: "seg", label: ["Basic wind speed V<sub>s</sub>", "Basic wind speed V<sub>s</sub>"], opts: [[33.5, ["Zone I: 33.5", "Zon I: 33.5"]], [32.5, ["Zone II: 32.5", "Zon II: 32.5"]]] },
      { k: "z", type: "range", label: ["Height of the level z", "Ketinggian aras z"], min: 3, max: 25, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var Mh = mzcat(s.tc, HR), Mz = mzcat(s.tc, s.z), Vsit = s.vs * Mh, I = IMP[s.ic]; return { Mh: Mh, Mz: Mz, Vsit: Vsit, I: I, Vdes: Vsit * I, Vz: Vsit * I * Mz / Mh }; },
    out: function (s, r) {
      return [
        { sym: "M<sub>z,cat</sub>(h)", v: r.Mh, d: 3, sub: ["at the roof, h = 25 m", "di bumbung, h = 25 m"] },
        { sym: "V<sub>sit</sub>", v: r.Vsit, d: 2, unit: "m/s", sub: fx(s.vs, 1) + " × " + fx(r.Mh, 3) },
        { sym: "V<sub>des</sub>", v: r.Vdes, d: 2, unit: "m/s", sub: "I = " + fx(r.I, 2) },
        { sym: "V<sub>des,z</sub>", v: r.Vz, d: 2, unit: "m/s", sub: ["z = " + fx(s.z, 1) + " m: M<sub>z,cat</sub> = " + fx(r.Mz, 3), "z = " + fx(s.z, 1) + " m: M<sub>z,cat</sub> = " + fx(r.Mz, 3)] }
      ];
    },
    height: function (W) { return 204; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, x1 = W - 30, y0 = H - 26, y1 = 14, lo = 0.7, hi = 1.25, zm = 30, c, i, pts, zz = [3, 5, 10, 15, 20, 30];
      function X(m) { return x0 + (x1 - x0) * (m - lo) / (hi - lo); } function Y(z) { return y0 - (y0 - y1) * z / zm; }
      g.line(x0, y0, x1, y0, "mut"); g.line(x0, y0, x0, y1, "mut");
      [0.8, 1.0].forEach(function (m) { g.line(X(m), y0, X(m), y0 + 4, "mut"); g.text(X(m), y0 + 16, fx(m, 1), "mu sm", "m"); });
      [10, 20, 30].forEach(function (z) { g.line(x0 - 4, Y(z), x0, Y(z), "mut"); g.text(x0 - 7, Y(z) + 4, String(z), "mu sm", "e"); });
      g.text(x1, y0 + 16, "M z,cat", "mu sm", "e"); g.text(x0 + 4, y1 + 4, "z (m)", "mu sm");
      g.line(x0, Y(HR), x1, Y(HR), "mut dash"); g.text(x1, Y(HR) - 5, "h = 25 m", "mu sm", "e");
      for (c = 1; c <= 4; c++) { pts = [[X(mzcat(c, 0)), Y(0)]]; for (i = 0; i < zz.length; i++) pts.push([X(MZ[c][i]), Y(zz[i])]); g.poly(pts, c === s.tc ? "acc" : "mut thin"); }
      g.circle(X(r.Mh), Y(HR), 4, "ring"); g.circle(X(r.Mz), Y(s.z), 5, "dotgold"); g.text(X(r.Mz) + 9, Y(s.z) + 4, fx(r.Mz, 3), "num");
    },
    note: function (s, r) {
      return ["Terrain category " + s.tc + " at 25 m: M<sub>z,cat</sub> = " + fx(r.Mh, 3) + ", so V<sub>sit</sub> = " + fx(s.vs, 1) + " × " + fx(r.Mh, 3) + " = " + fx(r.Vsit, 2) + " m/s and V<sub>des</sub> = " + fx(r.Vsit, 2) + " × " + fx(r.I, 2) + " = " + fx(r.Vdes, 2) + " m/s at the roof. At z = " + fx(s.z, 1) + " m the speed is scaled by " + fx(r.Mz, 3) + "/" + fx(r.Mh, 3) + ": " + fx(r.Vz, 2) + " m/s. The pressure follows the square of the speed, so importance category " + ROM[s.ic] + (s.ic === 3 ? " (or IV)" : "") + " multiplies it by " + fx(r.I * r.I, 2) + ".",
              "Terrain category " + s.tc + " pada 25 m: M<sub>z,cat</sub> = " + fx(r.Mh, 3) + ", jadi V<sub>sit</sub> = " + fx(s.vs, 1) + " × " + fx(r.Mh, 3) + " = " + fx(r.Vsit, 2) + " m/s dan V<sub>des</sub> = " + fx(r.Vsit, 2) + " × " + fx(r.I, 2) + " = " + fx(r.Vdes, 2) + " m/s di bumbung. Pada z = " + fx(s.z, 1) + " m, laju diskalakan dengan " + fx(r.Mz, 3) + "/" + fx(r.Mh, 3) + ": " + fx(r.Vz, 2) + " m/s. Tekanan mengikut kuasa dua laju, jadi importance category " + ROM[s.ic] + (s.ic === 3 ? " (atau IV)" : "") + " mendarabnya dengan " + fx(r.I * r.I, 2) + "."];
    }
  });

  /* ------------------------------------------------------------------ §4: from speed to pressure */
  function course(o) { var b = { proc: "anal", Vs: 33.5, icat: 3, tcat: 3, n: 7, hg: 4.0, ht: 3.5, bw: 51, dw: 18, na: 0.2, Lw1: 4, Lw2: 5 }, k; for (k in o) b[k] = o[k]; return b; }
  RZMini.add("u5-press", {
    title: ["The pressures on the two walls", "Tekanan pada dua dinding"],
    lead: ["The course building, 51 m × 18 m on plan and 25 m high (importance III, Zone I). Choose the face the wind blows on, and change the natural frequency and the terrain.",
           "Bangunan kursus, 51 m × 18 m pada pelan dan setinggi 25 m (importance III, Zon I). Pilih muka yang ditiup angin, dan ubah natural frequency serta terrain."],
    state: { face: 51, na: 0.2, tc: 3 },
    controls: [
      { k: "face", type: "seg", label: ["Wind on the", "Angin pada"], opts: [[51, ["51 m face", "muka 51 m"]], [18, ["18 m face", "muka 18 m"]]] },
      { k: "na", type: "range", label: ["Natural frequency n<sub>a</sub>", "Natural frequency n<sub>a</sub>"], min: 0.2, max: 2, step: 0.1, unit: "Hz", d: 1 },
      { k: "tc", type: "seg", label: ["Terrain category", "Terrain category"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] }
    ],
    calc: function (s) { return wind(course({ bw: s.face, dw: s.face === 51 ? 18 : 51, na: s.na, tcat: s.tc })); },
    out: function (s, r) {
      var top = r.levels[0], bot = r.levels[r.levels.length - 1];
      return [
        { sym: ["C<sub>p,e</sub>, leeward", "C<sub>p,e</sub>, leeward"], v: r.cpl, d: 2, sub: "d/b = " + fx(r.db, 2) },
        { sym: "C<sub>dyn</sub>", v: r.Cdyn, d: 3, sub: s.na > 1 ? ["n<sub>a</sub> > 1 Hz: not wind-sensitive", "n<sub>a</sub> > 1 Hz: tidak wind-sensitive"] : ["from 6.2.1", "daripada 6.2.1"] },
        { sym: "p<sub>L</sub>", v: r.pL, d: 3, unit: "kN/m²", sub: ["suction, every level", "suction, setiap aras"] },
        { sym: ["p<sub>W</sub> − p<sub>L</sub>: roof · level 1", "p<sub>W</sub> − p<sub>L</sub>: bumbung · aras 1"], v: fx(top.pt, 3) + " · " + fx(bot.pt, 3), unit: "kN/m²", sub: ["p<sub>W</sub> at the roof " + fx(top.pw, 3), "p<sub>W</sub> di bumbung " + fx(top.pw, 3)] }
      ];
    },
    height: function (W) { return 204; },
    draw: function (g, s, r, W, H) {
      var bw = Math.min(84, W * 0.24), xa = W / 2 - bw / 2, xb = W / 2 + bw / 2, yt = 14, yb = H - 16, kz = (yb - yt) / r.H, kp = Math.min(xa - 58, 90) / 1.6, top = r.levels[0], bot = r.levels[r.levels.length - 1];
      g.rect(xa, yt, bw, yb - yt, "conc"); g.line(8, yb, W - 8, yb, "ink thick");
      r.levels.forEach(function (l) { var y = yb - l.z * kz; g.line(xa, y, xb, y, "mut"); right(g, xa - l.pw * kp - 3, xa - 1, y); right(g, xb + 3, xb + 5 - r.pL * kp, y, "ink"); });
      g.text(xa - top.pw * kp - 8, yb - top.z * kz + 4, fx(top.pw, 3), "ac", "e"); g.text(xa - bot.pw * kp - 8, yb - bot.z * kz + 4, fx(bot.pw, 3), "ac", "e");
      g.text(xb + 9 - r.pL * kp, yb - top.z * kz + 4, fx(r.pL, 3), "num"); g.text(W / 2, H - 2, "d = " + (s.face === 51 ? "18" : "51") + " m", "mu sm", "m");
      g.text(8, H - 2, g.L(["windward", "windward"]), "mu sm"); g.text(W - 8, H - 2, g.L(["leeward", "leeward"]), "mu sm", "e");
    },
    note: function (s, r) {
      var dyn = s.na > 1 ? ["With n<sub>a</sub> above 1 Hz the building is not wind-sensitive and C<sub>dyn</sub> = 1.0.", "Dengan n<sub>a</sub> melebihi 1 Hz, bangunan tidak wind-sensitive dan C<sub>dyn</sub> = 1.0."] : ["With n<sub>a</sub> = " + fx(s.na, 1) + " Hz the resonant part raises every pressure by C<sub>dyn</sub> = " + fx(r.Cdyn, 3) + ".", "Dengan n<sub>a</sub> = " + fx(s.na, 1) + " Hz, bahagian resonant menaikkan setiap tekanan dengan C<sub>dyn</sub> = " + fx(r.Cdyn, 3) + "."];
      return s.face === 51
        ? ["Wind on the 51 m face: b = 51 m, d = 18 m, d/b = " + fx(r.db, 2) + " and the leeward C<sub>p,e</sub> = " + fx(r.cpl, 2) + ". This is the wind that frame ABCD carries. The windward pressure follows V<sub>des,z</sub> up the building; the leeward suction uses the speed at the roof at every level. " + dyn[0],
           "Angin pada muka 51 m: b = 51 m, d = 18 m, d/b = " + fx(r.db, 2) + " dan C<sub>p,e</sub> leeward = " + fx(r.cpl, 2) + ". Inilah angin yang dipikul oleh frame ABCD. Tekanan windward mengikut V<sub>des,z</sub> ke atas bangunan; suction leeward menggunakan laju di bumbung pada setiap aras. " + dyn[1]]
        : ["Wind on the 18 m face: b = 18 m, d = 51 m, d/b = " + fx(r.db, 2) + ", so the leeward suction is weaker: C<sub>p,e</sub> = " + fx(r.cpl, 2) + ". This wind blows along the building and belongs to the longitudinal frames, not to frame ABCD. " + dyn[0],
           "Angin pada muka 18 m: b = 18 m, d = 51 m, d/b = " + fx(r.db, 2) + ", jadi suction leeward lebih lemah: C<sub>p,e</sub> = " + fx(r.cpl, 2) + ". Angin ini bertiup di sepanjang bangunan dan dipikul oleh frame membujur, bukan oleh frame ABCD. " + dyn[1]];
    }
  });

  /* ------------------------------------------------------------------ §5: the forces on one frame */
  RZMini.add("u5-force", {
    title: ["One force at each floor", "Satu daya pada setiap lantai"],
    lead: ["Frame ABCD of the course building under the wind on the 51 m face (terrain 3, Zone I). Change the width of wall the frame collects, the natural frequency and the importance.",
           "Frame ABCD bangunan kursus di bawah angin pada muka 51 m (terrain 3, Zon I). Ubah lebar dinding yang dikumpul oleh frame, natural frequency dan importance."],
    state: { Bw: 4.5, na: 0.2, ic: 3 },
    controls: [
      { k: "Bw", type: "range", label: ["Width collected B<sub>w</sub>", "Lebar yang dikumpul B<sub>w</sub>"], min: 3, max: 8, step: 0.5, unit: "m", d: 1 },
      { k: "na", type: "range", label: ["Natural frequency n<sub>a</sub>", "Natural frequency n<sub>a</sub>"], min: 0.2, max: 2, step: 0.1, unit: "Hz", d: 1 },
      { k: "ic", type: "seg", label: ["Importance category", "Importance category"], opts: [[1, "I"], [2, "II"], [3, "III, IV"]] }
    ],
    calc: function (s) { return wind(course({ Lw1: s.Bw, Lw2: s.Bw, na: s.na, icat: s.ic })); },
    out: function (s, r) {
      var top = r.levels[0], bot = r.levels[r.levels.length - 1], gov = r.kmin > 1;
      return [
        { sym: ["W<sub>k</sub>, roof", "W<sub>k</sub>, bumbung"], v: top.Wk, d: 2, unit: "kN", sub: fx(top.pt, 3) + " × " + fx(r.Bw, 1) + " × " + fx(top.hT, 2) },
        { sym: ["W<sub>k</sub>, level 1", "W<sub>k</sub>, aras 1"], v: bot.Wk, d: 2, unit: "kN", sub: fx(bot.pt, 3) + " × " + fx(r.Bw, 1) + " × " + fx(bot.hT, 2) },
        { sym: "ΣW<sub>k</sub>", v: r.Wtot, d: 2, unit: "kN", sub: ["seven floors", "tujuh lantai"] },
        { sym: "p<sub>avg</sub>", v: r.pavg, d: 3, unit: "kN/m²", tone: gov ? "bad" : "good", sub: gov ? ["below 0.65: every force × " + fx(r.kmin, 3), "di bawah 0.65: setiap daya × " + fx(r.kmin, 3)] : ["≥ 0.65: the minimum does not govern", "≥ 0.65: minimum tidak menguasai"] }
      ];
    },
    height: function (W) { return 214; },
    draw: elevation,
    note: function (s, r) {
      var top = r.levels[0], six = r.levels[1];
      return ["Each floor collects the net pressure on B<sub>w</sub> = " + fx(r.Bw, 1) + " m of wall and on half a storey above and below. The roof has the largest pressure (" + fx(top.pt, 3) + " kN/m²) but collects half a storey only: " + fx(top.Wk, 2) + " kN against " + fx(six.Wk, 2) + " kN at level 6. The forces add up to ΣW<sub>k</sub> = " + fx(r.Wtot, 2) + " kN, a characteristic value: Unit 6 multiplies it by the load factor of its combination.",
              "Setiap lantai mengumpul net pressure pada B<sub>w</sub> = " + fx(r.Bw, 1) + " m dinding dan pada separuh tingkat di atas dan di bawah. Bumbung mempunyai tekanan terbesar (" + fx(top.pt, 3) + " kN/m²) tetapi hanya mengumpul separuh tingkat: " + fx(top.Wk, 2) + " kN berbanding " + fx(six.Wk, 2) + " kN pada aras 6. Daya-daya itu berjumlah ΣW<sub>k</sub> = " + fx(r.Wtot, 2) + " kN, satu nilai characteristic: Unit 6 mendarabnya dengan load factor bagi combination-nya."];
    }
  });

  /* ------------------------------------------------------------------ §6: a low-rise building by Appendix A */
  RZMini.add("u5-low", {
    title: ["A low building: Appendix A and the minimum", "Bangunan rendah: Appendix A dan minimum"],
    lead: ["The three-storey building of Faded Example 5.2 on the course plan (wind on the 51 m face, B<sub>w</sub> = 4.5 m). Change the terrain, the number of storeys and the zone, and watch the minimum of 0.65 kN/m².",
           "Bangunan tiga tingkat dalam Faded Example 5.2 pada pelan kursus (angin pada muka 51 m, B<sub>w</sub> = 4.5 m). Ubah terrain, bilangan tingkat dan zon, dan perhatikan minimum 0.65 kN/m²."],
    state: { tc: 3, n: 3, vs: 33.5 },
    controls: [
      { k: "tc", type: "seg", label: ["Terrain category", "Terrain category"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] },
      { k: "n", type: "range", label: ["Storeys", "Tingkat"], min: 2, max: 4, step: 1 },
      { k: "vs", type: "seg", label: ["Basic wind speed V<sub>s</sub>", "Basic wind speed V<sub>s</sub>"], opts: [[33.5, ["Zone I: 33.5", "Zon I: 33.5"]], [32.5, ["Zone II: 32.5", "Zon II: 32.5"]]] }
    ],
    calc: function (s) { return wind({ proc: "simp", Vs: s.vs, icat: 2, tcat: s.tc, n: s.n, hg: 4.0, ht: 3.5, bw: 51, dw: 18, na: 2, Lw1: 4, Lw2: 5 }); },
    out: function (s, r) {
      var gov = r.kmin > 1;
      return [
        { sym: ["Net, roof", "Net, bumbung"], v: r.levels[0].pt, d: 3, unit: "kN/m²", sub: "h = " + fx(r.H, 1) + " m" },
        { sym: "p<sub>avg</sub>", v: r.pavg, d: 3, unit: "kN/m²", sub: gov ? ["below 0.65", "di bawah 0.65"] : ["≥ 0.65", "≥ 0.65"] },
        { sym: "0.65/p<sub>avg</sub>", v: r.kmin, d: 3, tone: gov ? "bad" : "good", sub: gov ? ["the minimum governs", "minimum menguasai"] : ["not needed: factor 1", "tidak diperlukan: faktor 1"] },
        { sym: "ΣW<sub>k</sub>", v: r.Wtot, d: 2, unit: "kN", sub: gov ? ["after the factor", "selepas faktor"] : ["as calculated", "seperti dikira"] }
      ];
    },
    height: function (W) { return 170; },
    draw: elevation,
    note: function (s, r) {
      var p = r.levels.map(function (l) { return fx(l.pt, 3); }).join(", ");
      return r.kmin > 1
        ? ["Net pressures from the roof down: " + p + " kN/m². Their average over the " + fx(r.H, 1) + " m is " + fx(r.pavg, 3) + " kN/m², below 0.65, so the minimum governs and every force is multiplied by 0.65/" + fx(r.pavg, 3) + " = " + fx(r.kmin, 3) + ". On low buildings in rough terrain the minimum often decides the wind load.",
           "Net pressure dari bumbung ke bawah: " + p + " kN/m². Puratanya sepanjang " + fx(r.H, 1) + " m ialah " + fx(r.pavg, 3) + " kN/m², di bawah 0.65, jadi minimum menguasai dan setiap daya didarab dengan 0.65/" + fx(r.pavg, 3) + " = " + fx(r.kmin, 3) + ". Pada bangunan rendah di terrain yang kasar, minimum sering menentukan wind load."]
        : ["Net pressures from the roof down: " + p + " kN/m². Their average over the " + fx(r.H, 1) + " m is " + fx(r.pavg, 3) + " kN/m², at or above 0.65: the calculated forces stand. Open terrain (category 1 or 2) lets the wind reach a low building at nearly full speed.",
           "Net pressure dari bumbung ke bawah: " + p + " kN/m². Puratanya sepanjang " + fx(r.H, 1) + " m ialah " + fx(r.pavg, 3) + " kN/m², pada atau melebihi 0.65: daya yang dikira kekal. Terrain terbuka (category 1 atau 2) membolehkan angin sampai ke bangunan rendah pada hampir laju penuh."];
    }
  });

  /* ------------------------------------------------------------------ §6: geometric imperfections (EC2 5.2) */
  RZMini.add("u5-imp", {
    title: ["The frame that is not quite plumb", "Frame yang tidak betul-betul tegak"],
    lead: ["The course frame: 25 m high, four columns, about 1350 kN entering at a floor. Change the height, the number of columns and the load.",
           "Frame kursus: setinggi 25 m, empat column, kira-kira 1350 kN masuk pada satu lantai. Ubah ketinggian, bilangan column dan load."],
    state: { l: 25, m: 4, N: 1350 },
    controls: [
      { k: "l", type: "range", label: ["Height of the frame l", "Ketinggian frame l"], min: 3, max: 60, step: 1, unit: "m" },
      { k: "m", type: "range", label: ["Columns m", "Column m"], min: 1, max: 10, step: 1 },
      { k: "N", type: "range", label: ["Vertical load of the floor N<sub>i</sub>", "Vertical load lantai N<sub>i</sub>"], min: 500, max: 3000, step: 50, unit: "kN" }
    ],
    calc: function (s) { var a0 = 2 / Math.sqrt(s.l), ah = Math.min(1, Math.max(2 / 3, a0)), am = Math.sqrt(0.5 * (1 + 1 / s.m)), th = ah * am / 200; return { a0: a0, ah: ah, am: am, th: th, H: th * s.N }; },
    out: function (s, r) {
      return [
        { sym: "α<sub>h</sub>", v: r.ah, d: 3, sub: r.a0 < 2 / 3 ? ["2/√l = " + fx(r.a0, 3) + ": raised to 2/3", "2/√l = " + fx(r.a0, 3) + ": dinaikkan kepada 2/3"] : r.a0 > 1 ? ["2/√l = " + fx(r.a0, 3) + ": limited to 1", "2/√l = " + fx(r.a0, 3) + ": dihadkan kepada 1"] : "2/√l" },
        { sym: "α<sub>m</sub>", v: r.am, d: 3, sub: "√(0.5(1 + 1/" + s.m + "))" },
        { sym: "θ<sub>i</sub>", v: "1/" + fx(1 / r.th, 0), sub: "= " + fx(r.th, 5) },
        { sym: "H<sub>i</sub> = θ<sub>i</sub>N<sub>i</sub>", v: r.H, d: 2, unit: "kN", sub: [fx(100 * r.th, 2) + " % of the vertical load", fx(100 * r.th, 2) + " % daripada vertical load"] }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var xc = W / 2 - 20, yb = H - 18, yt = 34, lean = r.th * 200 * 46, xt = xc + lean;
      g.line(xc - 60, yb, xc + 120, yb, "ink thick"); g.line(xc, yb, xc, yt, "mut dash"); g.line(xc, yb, xt, yt, "ink thick");
      g.line(xt, yt - 26, xt, yt - 4, "acc"); g.poly([[xt - 5, yt - 10], [xt, yt - 2], [xt + 5, yt - 10]], "acc"); g.text(xt + 8, yt - 14, "N_i = " + fx(s.N, 0), "ac");
      right(g, xt + 6, xt + 6 + Math.min(70, Math.max(16, r.H * 5)), yt + 14); g.text(xt + 8, yt + 34, "H_i = " + fx(r.H, 2), "num");
      g.text(xc + lean / 2 + 10, (yb + yt) / 2 + 30, "θ_i = 1/" + fx(1 / r.th, 0), "mu sm"); g.text(8, H - 3, g.L(["lean drawn 30 × larger", "condong dilukis 30 × lebih besar"]), "mu sm");
    },
    note: function (s, r) {
      return ["θ<sub>i</sub> = (1/200) × " + fx(r.ah, 3) + " × " + fx(r.am, 3) + " = 1/" + fx(1 / r.th, 0) + ". A tall frame leans less on average (α<sub>h</sub> falls with height, down to 2/3), and many columns are unlikely to lean the same way (α<sub>m</sub> falls towards 0.707). A floor that brings " + fx(s.N, 0) + " kN into the frame adds H<sub>i</sub> = " + fx(s.N, 0) + "/" + fx(1 / r.th, 0) + " = " + fx(r.H, 2) + " kN beside the wind.",
              "θ<sub>i</sub> = (1/200) × " + fx(r.ah, 3) + " × " + fx(r.am, 3) + " = 1/" + fx(1 / r.th, 0) + ". Frame yang tinggi secara purata kurang condong (α<sub>h</sub> menurun dengan ketinggian, hingga 2/3), dan banyak column tidak mungkin condong ke arah yang sama (α<sub>m</sub> menurun menghampiri 0.707). Satu lantai yang membawa " + fx(s.N, 0) + " kN ke dalam frame menambah H<sub>i</sub> = " + fx(s.N, 0) + "/" + fx(1 / r.th, 0) + " = " + fx(r.H, 2) + " kN di samping angin."];
    }
  });
})();
