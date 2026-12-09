/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 14 (Retaining Walls II: the members), one per section of the notes and three in §6:
     u14-face   §1  the loads on the heel and the three tension faces
     u14-net    §2  design pressures under the base (STR) and the net loads on the toe and the heel   (Eqs (14.1) to (14.3))
     u14-stem   §3  the stem: M_Ed, V_Ed, A_s, the bars and the shear check                            (Eqs (14.4) to (14.7))
     u14-base   §4  the toe and the heel as cantilevers under their net loads                           (Eq. (14.8))
     u14-crack  §5  crack control by bar spacing: sigma_s against Table 7.3N                            (Eq. (14.9))
     u14-slope  §6  a sloping backfill: K_a, H, P_h, P_v and the heel moment with P_v at its tip        (Eqs (14.10), (14.11))
     u14-key    §6  a key under the base: the passive force in the two sliding combinations             (Eq. (14.12))
     u14-water  §6  water behind the wall: the thrusts, the uplift and sliding                          (Eq. (14.13))
   The framework is ../../shared/mini.js. Starting values: Worked Example 14.1 (the revised wall of Unit 13, heel 2.2 m),
   the course notes' second wall with its backfill at 15 deg (§6), the notes' wall of Unit 13 (the key). sums() and
   model() below are the Wall Lab's sums14 and mCalc (labs/retaining-wall.html), and web/functest_mini.cjs checks the
   numbers against them and against the notes. C30/37, f_yk = 500 N/mm2, cover 45 mm, H12 bars unless a figure says otherwise. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, GC = 25, GW = 9.81, FCK = 30, FYK = 500, CNOM = 45, PSI2 = 0.3, RAD = Math.PI / 180,
      T73 = [[160, 300], [200, 250], [240, 200], [280, 150], [320, 100], [360, 50]],
      WE = { h3: 4.5, h: 0.4, t: 0.4, tc: 0.24, a1: 0.8, a2: 2.2, gs: 19, phi: 35, w: 10, mu: 0.5, qa: 200, theta: 0, pv: 1, p_w: 12, s_w: 100, p_tb: 12, s_tb: 150, p_hb: 12, s_hb: 125 },
      FE = { h3: 4.5, h: 0.4, t: 0.4, tc: 0.2, a1: 0.8, a2: 2.8, gs: 16, phi: 30, w: 0, mu: 0.5, qa: 200, theta: 15, pv: 1, p_w: 12, s_w: 75, p_tb: 12, s_tb: 150, p_hb: 12, s_hb: 150 };
  function mix(base, s) { var P = {}, k; for (k in base) P[k] = base[k]; for (k in s) P[k] = s[k]; return P; }
  function KaS(phi, th) { var s, ct, cp, q; if (!th || Math.abs(th) < 1e-12) { s = Math.sin(phi * RAD); return (1 - s) / (1 + s); } ct = Math.cos(th * RAD); cp = Math.cos(phi * RAD); q = Math.sqrt(ct * ct - cp * cp); return ct * (ct - q) / (ct + q); }
  function KpOf(phi) { var s = Math.sin(phi * RAD); return (1 + s) / (1 - s); }
  function smax73(sig) { var i, a, b; if (!(sig > 160)) return 300; if (sig >= 360) return 50; for (i = 0; i < T73.length - 1; i++) { a = T73[i]; b = T73[i + 1]; if (sig >= a[0] && sig <= b[0]) return a[1] + (b[1] - a[1]) * (sig - a[0]) / (b[0] - a[0]); } return 50; }
  function barA(p, s) { return Math.PI * p * p / 4 * 1000 / s; }
  /* stability sums: level or sloping backfill, a water table (P.zw, level backfill only), a key (P.ak > 0) */
  function sums(P) {
    var o = mix(P, {}), th = P.theta || 0, slope = Math.abs(th) > 1e-12, water = P.zw != null && !slope, ak = P.ak || 0, key = ak > 0;
    var B = o.B = P.a1 + P.t + P.a2, h4 = o.h4 = slope ? P.a2 * Math.tan(th * RAD) : 0, H = o.Ht = P.h3 + h4 + P.h, Ka = o.Ka = KaS(P.phi, th), cth = o.cth = Math.cos(th * RAD), p0 = o.p0 = Ka * P.w, pH = o.pH = Ka * (P.gs * H + P.w);
    var W1 = 0.5 * (P.t - P.tc) * P.h3 * GC, x1 = P.a1 + 2 * (P.t - P.tc) / 3, W2 = P.tc * P.h3 * GC, x2 = P.a1 + (P.t - P.tc) + P.tc / 2, W3 = P.h * B * GC, x3 = B / 2, W4 = P.gs * P.h3 * P.a2, x4 = o.x4 = P.a1 + P.t + P.a2 / 2, M4 = W4 * x4;
    var W5 = 0, M5 = 0, Pv = 0, MPv = 0, Pw = 0, MPw = 0, Uw = 0, MU = 0, Wq = 0, Mq = 0, Pq = 0, MPq = 0, Ps, MPs, VkG, MrG, HkG, zw, gsat, gsub, hw, hw3, Ps1, Ps2, Ps3;
    o.slope = slope; o.water = water; o.key = key;
    if (slope) {
      W5 = 0.5 * P.gs * h4 * P.a2; M5 = W5 * (P.a1 + P.t + 2 * P.a2 / 3); o.Pr = 0.5 * pH * H; Ps = o.Ph = o.Pr * cth; Pv = o.Pr * Math.sin(th * RAD); MPs = Ps * H / 3; MPv = Pv * B;
      VkG = W1 + W2 + W3 + W4 + W5 + Pv; MrG = W1 * x1 + W2 * x2 + W3 * x3 + M4 + M5 + MPv; HkG = Ps;
    } else {
      Wq = P.w * P.a2; Mq = Wq * x4; Pq = p0 * H; MPq = Pq * H / 2;
      if (water) {
        zw = P.zw; gsat = P.gsat || 20; gsub = o.gsub = gsat - GW; hw = o.hwb = H - zw; hw3 = P.h3 - zw;
        o.pzw = Ka * (P.gs * zw + P.w); pH = o.pH = Ka * (P.gs * zw + gsub * hw + P.w); o.uH = GW * hw;
        W4 = (P.gs * zw + gsat * hw3) * P.a2; M4 = W4 * x4;
        Ps1 = 0.5 * Ka * P.gs * zw * zw; Ps2 = Ka * P.gs * zw * hw; Ps3 = 0.5 * Ka * gsub * hw * hw;
        Ps = Ps1 + Ps2 + Ps3; MPs = Ps1 * (hw + zw / 3) + Ps2 * hw / 2 + Ps3 * hw / 3;
        Pw = 0.5 * GW * hw * hw; MPw = Pw * hw / 3; Uw = 0.5 * o.uH * B; MU = Uw * 2 * B / 3; o.HkG0 = 0.5 * Ka * P.gs * H * H;
      } else { Ps = 0.5 * (pH - p0) * H; MPs = Ps * H / 3; }
      VkG = W1 + W2 + W3 + W4 - Uw; MrG = W1 * x1 + W2 * x2 + W3 * x3 + M4; HkG = Ps + Pw;
    }
    o.W4 = W4; o.W5 = W5; o.Pv = Pv; o.Pw = Pw; o.Uw = Uw; o.Wq = Wq; o.Pq = Pq; o.Ps = Ps; o.VkG = VkG; o.MrG = MrG; o.VkQ = Wq; o.MrQ = Mq; o.HkG = HkG; o.MoG = MPs + MPw + MU; o.HkQ = Pq; o.MoQ = MPq;
    o.Hd = 1.35 * HkG + 1.5 * Pq; o.Rd = P.mu * VkG; o.Kp = KpOf(P.phi); o.Hp = key ? 0.5 * o.Kp * P.gs * ak * ak : 0; o.RdT = o.Rd + o.Hp; o.ok_s1 = o.Hd <= o.RdT;
    o.phid = Math.atan(Math.tan(P.phi * RAD) / 1.25) / RAD; o.Kad = KaS(o.phid, th); o.rKa = o.Kad / Ka;
    o.Hd2 = ((HkG - Pw) + 1.3 * Pq) * o.rKa + Pw; o.Rd2 = P.mu / 1.25 * (VkG + Pv * (o.rKa - 1));
    o.Kpd = KpOf(o.phid); o.Hp2 = key ? 0.5 * o.Kpd * P.gs * ak * ak : 0; o.Rd2T = o.Rd2 + o.Hp2; o.mobk = key ? (o.Hd2 - o.Rd2) / o.Hp2 : 0; o.ok_s2 = o.Hd2 <= o.Rd2T;
    o.Nk = VkG + Wq; o.Mk = MrG + Mq - o.MoG - o.MoQ; o.B6 = B / 6; o.xk = o.Mk / o.Nk; o.ek = B / 2 - o.xk; o.qmax = o.Nk / B + 6 * o.Nk * o.ek / (B * B);
    return o;
  }
  /* the members: STR design pressures, net loads, the stem, the toe and the heel */
  function model(P) {
    var o = sums(P), B = o.B, h = P.h, a1 = P.a1, a2 = P.a2, slope = o.slope;
    o.Nd = 1.35 * o.VkG + 1.5 * o.VkQ; o.Md = 1.35 * (o.MrG - o.MoG) + 1.5 * (o.MrQ - o.MoQ); o.xd = o.Md / o.Nd; o.ed = B / 2 - o.xd;
    o.qdm = o.Nd / B; o.dqd = 6 * o.Nd * o.ed / (B * B); o.qdmax = o.qdm + o.dqd; o.qdmin = o.qdm - o.dqd;
    o.qtf = o.qdmax - (o.qdmax - o.qdmin) * a1 / B; o.qhf = o.qdmin + (o.qdmax - o.qdmin) * a2 / B;
    o.gbase = 1.35 * GC * h; o.nte = o.qdmax - o.gbase; o.ntf = o.qtf - o.gbase;
    o.ghl = 1.35 * (GC * h + P.gs * P.h3) + 1.5 * P.w; o.gh4 = slope ? 1.35 * P.gs * o.h4 : 0; o.nhf = o.ghl - o.qhf; o.nhe = o.ghl + o.gh4 - o.qdmin;
    o.Pvd = slope && P.pv !== 0 ? 1.35 * o.Pv : 0;
    o.Pqs = slope ? 0 : o.Ka * P.w * P.h3; o.Pss = 0.5 * o.Ka * P.gs * P.h3 * P.h3 * (slope ? o.cth : 1);
    o.M_w = 1.5 * o.Pqs * P.h3 / 2 + 1.35 * o.Pss * P.h3 / 3; o.V_w = 1.5 * o.Pqs + 1.35 * o.Pss;
    o.fctm = 0.3 * Math.pow(FCK, 2 / 3); o.rmin = Math.max(0.26 * o.fctm / FYK, 0.0013);
    o.M_t = o.ntf * a1 * a1 / 2 + (o.nte - o.ntf) * (a1 / 2) * (2 * a1 / 3); o.V_t = (o.ntf + o.nte) * a1 / 2;
    o.M_hl = o.nhf * a2 * a2 / 2 + (o.nhe - o.nhf) * (a2 / 2) * (2 * a2 / 3) + o.Pvd * a2; o.V_hl = (o.nhf + o.nhe) * a2 / 2 + o.Pvd;
    o.rqp_w = (PSI2 * o.Pqs * P.h3 / 2 + o.Pss * P.h3 / 3) / o.M_w; o.rqp_t = (o.VkG + PSI2 * o.VkQ) / o.Nd;
    function sect(g, M, V, hh, ph, sp, rq) {
      var d = hh - CNOM - ph / 2, K = Math.abs(M) * 1e6 / (1000 * d * d * FCK), z = Math.min(d * (0.5 + Math.sqrt(0.25 - K / 1.134)), 0.95 * d), As = Math.abs(M) * 1e6 / (0.87 * FYK * z), Asmin = o.rmin * 1000 * d, Asp = barA(ph, sp),
          k = Math.min(1 + Math.sqrt(200 / d), 2), rho = Math.min(Asp / (1000 * d), 0.02), VRdc = 0.12 * k * Math.pow(100 * rho * FCK, 1 / 3) * d, Vmn = 0.035 * Math.pow(k, 1.5) * Math.sqrt(FCK) * d, sig = FYK / 1.15 * rq * As / Asp;
      o["d_" + g] = d; o["K_" + g] = K; o["z_" + g] = z; o["As_" + g] = As; o["Asmin_" + g] = Asmin; o["Asd_" + g] = Math.max(As, Asmin); o["Asp_" + g] = Asp; o["Vmn_" + g] = Vmn; o["VRd_" + g] = Math.max(VRdc, Vmn);
      o["ok_V_" + g] = Math.abs(V) <= Math.max(VRdc, Vmn); o["sigs_" + g] = sig; o["smax_" + g] = smax73(sig); o["ok_cr_" + g] = sp <= smax73(sig); o["ok_As_" + g] = Math.max(As, Asmin) <= Asp;
    }
    sect("w", o.M_w, o.V_w, P.t * 1e3, P.p_w, P.s_w, o.rqp_w); sect("t", o.M_t, o.V_t, h * 1e3, P.p_tb, P.s_tb, o.rqp_t); sect("hl", o.M_hl, o.V_hl, h * 1e3, P.p_hb, P.s_hb, o.rqp_t);
    o.valid = o.qdmin >= 0 && o.qdmax >= 0 && isFinite(o.z_w) && isFinite(o.z_t) && isFinite(o.z_hl);
    return o;
  }
  /* the lightest bar arrangement of the usual ones that gives at least `need` mm2/m */
  function pick(need) {
    var dia = [12, 16, 20, 25], sp = [200, 175, 150, 125, 100], i, j;
    for (i = 0; i < dia.length; i++) for (j = 0; j < sp.length; j++) if (barA(dia[i], sp[j]) >= need) return { p: dia[i], s: sp[j], A: barA(dia[i], sp[j]) };
    return null;
  }
  function left(g, x0, x1, y, cls) { g.line(x0, y, x1 + 2, y, cls || "acc"); g.poly([[x1 + 9, y - 5], [x1 + 1, y], [x1 + 9, y + 5]], cls || "acc"); }
  function vert(g, x, y0, y1, cls) { var d = y1 > y0 ? 1 : -1; g.line(x, y0, x, y1 - 2 * d, cls || "ink"); g.poly([[x - 4, y1 - 8 * d], [x, y1 - d], [x + 4, y1 - 8 * d]], cls || "ink"); }
  function rowV(g, x0, x1, y0, y1, cls) { var n = Math.max(1, Math.round((x1 - x0) / 22)), i; for (i = 0; i <= n; i++) vert(g, x0 + (x1 - x0) * i / n + (i === 0 ? 2 : i === n ? -2 : 0), y0, y1, cls); }
  /* the section of the wall: X(x from the toe A), Y(z above the underside of the base) */
  function section(g, r, X, Y, top) {
    g.poly([[X(0), Y(0)], [X(r.B), Y(0)], [X(r.B), Y(r.h)], [X(r.a1 + r.t), Y(r.h)], [X(r.a1 + r.t), Y(top)], [X(r.a1 + r.t - r.tc), Y(top)], [X(r.a1), Y(r.h)], [X(0), Y(r.h)], [X(0), Y(0)]], "conc");
  }

  /* ------------------------------------------------------------------ §1: the tension faces */
  RZMini.add("u14-face", {
    title: ["Three cantilevers: which face of the heel stretches?", "Tiga cantilever: muka heel yang manakah tegang?"],
    lead: ["The wall of Worked Example 14.1 under the design loads. The thick lines are the tension faces, where the main bars go. Lower the backfill and raise the toe pressure: can the heel ever need its bars in the bottom?",
           "Wall Worked Example 14.1 di bawah design load. Garisan tebal ialah tension face, tempat bar utama diletakkan. Rendahkan backfill dan naikkan tekanan di toe: adakah heel boleh memerlukan bar di bahagian bawah?"],
    state: { h3: 4.5, w: 10, a2: 2.2 },
    controls: [
      { k: "h3", type: "range", label: ["Height of the backfill h<sub>3</sub>", "Tinggi backfill h<sub>3</sub>"], min: 2, max: 6, step: 0.1, unit: "m", d: 1 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 30, step: 1, unit: "kN/m²" },
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) { return model(mix(WE, s)); },
    out: function (s, r) {
      var topT = r.M_hl >= 0;
      return [
        { sym: ["Down on the heel", "Ke bawah pada heel"], v: r.ghl, d: 1, unit: "kN/m²", sub: ["slab + backfill + surcharge", "slab + backfill + surcharge"] },
        { sym: ["Up under the heel", "Ke atas di bawah heel"], v: fx(r.qhf, 1) + " … " + fx(r.qdmin, 1), unit: "kN/m²", sub: ["at the stem … at the end", "di stem … di hujung"] },
        { sym: ["Heel", "Heel"], v: topT ? ["Top in tension", "Bahagian atas tegang"] : ["Bottom in tension", "Bahagian bawah tegang"], tone: topT ? "good" : "bad", sub: topT ? ["net load downwards: " + fx(r.nhf, 1) + " to " + fx(r.nhe, 1) + " kN/m²", "net load ke bawah: " + fx(r.nhf, 1) + " hingga " + fx(r.nhe, 1) + " kN/m²"] : ["the ground pushes up harder than the loads press down", "tanah menolak ke atas lebih kuat daripada load yang menekan ke bawah"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 222; },
    draw: function (g, s, r, W, H) {
      var Hs = s.h3 + r.h, k = Math.min((W - 130) / Math.max(r.B, 3.2), (H - 58) / Math.max(Hs, 3.6)), x0 = 40, y0 = H - 40, X = function (x) { return x0 + x * k; }, Y = function (z) { return y0 - z * k; }, topT = r.M_hl >= 0, xs = X(r.a1 + r.t);
      g.rect(xs, Y(Hs), X(r.B) - xs, Y(r.h) - Y(Hs), "block"); section(g, r, X, Y, Hs);
      g.line(xs, Y(r.h), xs, Y(Hs), "acc"); g.line(X(0), Y(0), X(r.a1), Y(0), "acc"); g.line(xs, Y(topT ? r.h : 0), X(r.B), Y(topT ? r.h : 0), "acc");
      rowV(g, xs + 6, X(r.B) - 4, Y(r.h) - 30, Y(r.h) - 3, "ink"); rowV(g, xs + 6, X(r.B) - 4, y0 + 26, y0 + 4, "mut");
      g.text(X(r.B) + 6, Y(r.h) + 4, fx(r.ghl, 0), "num"); g.text(X(r.B) + 6, y0 + 20, fx(r.qhf, 0) + "…" + fx(r.qdmin, 0), "mu sm");
      left(g, X(r.B) + 48, X(r.B) + 4, Y(r.h + s.h3 / 3), "mut"); g.text(4, H - 4, g.L(["thick line: tension face", "garisan tebal: tension face"]), "ac sm");
    },
    note: function (s, r) {
      return r.M_hl >= 0
        ? ["The backfill, the surcharge and the slab press the heel down with " + fx(r.ghl, 1) + " kN/m²; the ground pushes up with only " + fx(r.qdmin, 1) + " to " + fx(r.qhf, 1) + " kN/m². The heel bends down like a balcony, so its top stretches: the bars go in the top. The stem stretches on its earth face and the toe on its bottom.",
           "Backfill, surcharge dan slab menekan heel ke bawah dengan " + fx(r.ghl, 1) + " kN/m²; tanah menolak ke atas hanya dengan " + fx(r.qdmin, 1) + " hingga " + fx(r.qhf, 1) + " kN/m². Heel melentur ke bawah seperti balkoni, maka bahagian atasnya tegang: bar diletakkan di atas. Stem tegang pada muka tanah dan toe pada bahagian bawah."]
        : ["Here the ground pressure under the heel exceeds the loads on it, so the heel bends upwards and its bottom stretches. That is rare under a level backfill: sketch the loads on each part before placing the bars.",
           "Di sini tekanan tanah di bawah heel melebihi load di atasnya, maka heel melentur ke atas dan bahagian bawahnya tegang. Ini jarang berlaku di bawah backfill yang rata: lakarkan load pada setiap bahagian sebelum meletakkan bar."];
    }
  });

  /* ------------------------------------------------------------------ §2: design pressures and net loads */
  RZMini.add("u14-net", {
    title: ["Design pressures and net loads on the base", "Design pressure dan net load pada base"],
    lead: ["Worked Example 14.1, STR combination. Below the base: the ground pressure q<sub>d</sub>. Above it: what presses down. The difference is the net load on each cantilever. Change the toe, the heel and the surcharge.",
           "Worked Example 14.1, STR combination. Di bawah base: tekanan tanah q<sub>d</sub>. Di atasnya: apa yang menekan ke bawah. Bezanya ialah net load pada setiap cantilever. Ubah toe, heel dan surcharge."],
    state: { a1: 0.8, a2: 2.2, w: 10 },
    controls: [
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0.4, max: 1.6, step: 0.1, unit: "m", d: 1 },
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1.4, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 30, step: 1, unit: "kN/m²" }
    ],
    calc: function (s) { return model(mix(WE, s)); },
    out: function (s, r) {
      if (!r.valid) return [{ sym: "q<sub>d</sub>", v: ["The base lifts", "Base terangkat"], tone: "bad", sub: ["the resultant leaves the middle third under the design loads", "resultant keluar dari middle third di bawah design load"] }];
      return [
        { sym: ["q<sub>d</sub>: toe · heel end", "q<sub>d</sub>: toe · hujung heel"], v: fx(r.qdmax, 1) + " · " + fx(r.qdmin, 1), unit: "kN/m²", sub: "N<sub>d</sub> = " + fx(r.Nd, 1) + " kN, e<sub>d</sub> = " + fx(r.ed, 3) + " m" },
        { sym: ["Net on the toe ↑", "Net pada toe ↑"], v: fx(r.nte, 1) + " · " + fx(r.ntf, 1), unit: "kN/m²", sub: ["end · stem; q<sub>d</sub> − " + fx(r.gbase, 1), "hujung · stem; q<sub>d</sub> − " + fx(r.gbase, 1)] },
        { sym: ["Net on the heel ↓", "Net pada heel ↓"], v: fx(r.nhf, 1) + " · " + fx(r.nhe, 1), unit: "kN/m²", sub: ["stem · end; " + fx(r.ghl, 1) + " − q<sub>d</sub>", "stem · hujung; " + fx(r.ghl, 1) + " − q<sub>d</sub>"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 210; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 70) / 5.5, 84), x0 = 34 + (5.5 - r.B) * k / 2, X = function (x) { return x0 + x * k; }, yt = 78, yb = yt + 14, top = Math.max(r.ghl, r.qdmax, 100), sc = Math.min((yt - 14) / top, (H - yb - 26) / top), xf = X(r.a1), xs = X(r.a1 + r.t);
      g.rect(X(0), yt, r.B * k, yb - yt, "conc"); g.rect(xf, 8, xs - xf, yt - 8, "colbox");
      g.rect(X(0), yt - r.gbase * sc, xf - X(0), r.gbase * sc, "block"); g.rect(xs, yt - r.ghl * sc, X(r.B) - xs, r.ghl * sc, "block");
      g.text(X(r.B) + 4, yt - r.ghl * sc + 10, fx(r.ghl, 0), "num"); g.text(X(0) - 4, yt - 4, fx(r.gbase, 1), "mu sm", "e");
      if (r.valid) {
        g.poly([[X(0), yb], [X(r.B), yb], [X(r.B), yb + r.qdmin * sc], [X(0), yb + r.qdmax * sc], [X(0), yb]], "mdiag");
        g.line(xf, yb, xf, yb + r.qtf * sc, "mut dash"); g.line(xs, yb, xs, yb + r.qhf * sc, "mut dash");
        g.text(X(0) - 4, yb + r.qdmax * sc, fx(r.qdmax, 0), "num", "e"); g.text(X(r.B) + 4, yb + r.qdmin * sc, fx(r.qdmin, 0), "num");
        g.text(xf, yb + r.qtf * sc + 14, fx(r.qtf, 0), "mu sm", "m"); g.text(xs + 2, yb + r.qhf * sc + 14, fx(r.qhf, 0), "mu sm");
      }
      g.text(X(0), H - 4, "toe", "mu sm"); g.text(X(r.B), H - 4, "heel", "mu sm", "e");
    },
    note: function (s, r) {
      if (!r.valid) return ["Under the design loads the resultant leaves the middle third: this base is too short at the toe for these loads. Lengthen the toe before designing the members.", "Di bawah design load, resultant keluar dari middle third: base ini terlalu pendek di toe untuk load ini. Panjangkan toe sebelum design setiap bahagian."];
      return ["On the toe only the slab presses down (" + fx(r.gbase, 1) + " kN/m²), so the net load is upwards and the bottom stretches. On the heel the slab, the backfill and the surcharge press down with " + fx(r.ghl, 1) + " kN/m², more than the ground pushes up: the net load is downwards, " + fx(r.nhf, 1) + " kN/m² at the stem and " + fx(r.nhe, 1) + " kN/m² at the end, and the top stretches.",
              "Pada toe, hanya slab yang menekan ke bawah (" + fx(r.gbase, 1) + " kN/m²), maka net load bertindak ke atas dan bahagian bawah tegang. Pada heel, slab, backfill dan surcharge menekan ke bawah dengan " + fx(r.ghl, 1) + " kN/m², melebihi tolakan tanah ke atas: net load bertindak ke bawah, " + fx(r.nhf, 1) + " kN/m² di stem dan " + fx(r.nhe, 1) + " kN/m² di hujung, dan bahagian atas tegang."];
    }
  });

  /* ------------------------------------------------------------------ §3: the stem */
  RZMini.add("u14-stem", {
    title: ["The stem: moment, steel and shear", "Stem: moment, steel dan shear"],
    lead: ["The stem of Worked Example 14.1 (K<sub>a</sub> = 0.271, γ = 19 kN/m³, C30/37, cover 45 mm). The moment at the root grows with the cube of the height. Change the height, the thickness at the root and the surcharge.",
           "Stem Worked Example 14.1 (K<sub>a</sub> = 0.271, γ = 19 kN/m³, C30/37, cover 45 mm). Moment di pangkal bertambah dengan kuasa tiga tinggi. Ubah tinggi, ketebalan di pangkal dan surcharge."],
    state: { h3: 4.5, t: 0.4, w: 10 },
    controls: [
      { k: "h3", type: "range", label: ["Height of the stem h<sub>s</sub>", "Tinggi stem h<sub>s</sub>"], min: 2, max: 7, step: 0.1, unit: "m", d: 1 },
      { k: "t", type: "range", label: ["Thickness at the root", "Ketebalan di pangkal"], min: 0.25, max: 0.7, step: 0.05, unit: "m", d: 2 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 30, step: 1, unit: "kN/m²" }
    ],
    calc: function (s) { var r = model(mix(WE, { h3: s.h3, t: s.t, tc: Math.min(0.24, s.t), w: s.w })); r.okK = r.K_w <= 0.167; r.bar = r.okK ? pick(r.Asd_w) : null; r.MG = 1.35 * r.Pss * s.h3 / 3; r.MQ = 1.5 * r.Pqs * s.h3 / 2; r.okV = r.V_w <= r.Vmn_w; return r; },
    out: function (s, r) {
      var ok = r.bar && r.okV;
      return [
        { sym: "M<sub>Ed</sub>", v: r.M_w, d: 1, unit: "kN m/m", sub: fx(r.MG, 1) + " + " + fx(r.MQ, 1) },
        r.okK ? { sym: "A<sub>s</sub>", v: r.As_w, d: 0, unit: "mm²/m", sub: "d = " + fx(r.d_w, 0) + ", z = " + fx(r.z_w / r.d_w, 2) + "d; A<sub>s,min</sub> = " + fx(r.Asmin_w, 0) } : { sym: "A<sub>s</sub>", v: "–", sub: "d = " + fx(r.d_w, 0) + "; K = " + fx(r.K_w, 3) + " > 0.167" },
        { sym: "V<sub>Ed</sub>", v: r.V_w, d: 1, unit: "kN/m", sub: (r.okV ? "≤ " : "> ") + "v<sub>min</sub>bd = " + fx(r.Vmn_w, 1) },
        { sym: ["Bars, earth face", "Bar, muka tanah"], v: ok ? "H" + r.bar.p + " at " + r.bar.s : ["Thicken the stem", "Tebalkan stem"], tone: ok ? "good" : "bad", sub: ok ? [fx(r.bar.A, 0) + " mm²/m, vertical", fx(r.bar.A, 0) + " mm²/m, menegak"] : !r.okK ? ["K exceeds 0.167: the section is too thin for this moment", "K melebihi 0.167: section terlalu nipis untuk moment ini"] : !r.okV ? ["the shear does not pass, and a wall has no links", "shear tidak lulus, dan wall tidak mempunyai link"] : ["too much steel for this thickness", "steel terlalu banyak untuk ketebalan ini"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var ky = (H - 40) / 7, yb = H - 22, yt = yb - s.h3 * ky, xw = W < 380 ? 96 : 130, tw = Math.max(s.t * 34, 8), kp = 54 / (0.271 * (19 * 7 + 30)), km = (W - xw - tw - 70) / Math.max(r.M_w, 200), i, pts = [[xw + tw + 18, yt]], z, M;
      g.rect(xw, yt, tw, yb - yt, "conc"); g.rect(xw - 22, yb, tw + 44, 12, "conc"); g.line(xw + tw, yt, xw + tw, yb, "acc");
      g.poly([[xw - r.p0 * kp - 2, yt], [xw - 2, yt], [xw - 2, yb], [xw - 2 - r.Ka * (19 * s.h3 + s.w) * kp, yb], [xw - r.p0 * kp - 2, yt]], "block");
      g.text(xw - 6 - r.Ka * (19 * s.h3 + s.w) * kp, yb - 4, fx(r.Ka * (19 * s.h3 + s.w), 1), "mu sm", "e");
      for (i = 0; i <= 30; i++) { z = s.h3 * i / 30; M = 1.35 * 0.5 * r.Ka * 19 * z * z * z / 3 + 1.5 * r.Ka * s.w * z * z / 2; pts.push([xw + tw + 18 + M * km, yt + z * ky]); }
      pts.push([xw + tw + 18, yb]); g.poly(pts, "mdiag"); g.line(xw + tw + 18, yt, xw + tw + 18, yb, "ink thin");
      g.text(xw + tw + 22 + r.M_w * km, yb - 2, fx(r.M_w, 1), "num"); g.text(xw + tw + 22, yt - 4, "M", "mu sm");
      g.dim(14, yt, 14, yb, "", "mut"); g.text(22, (yt + yb) / 2 + 4, fx(s.h3, 1) + " m", "mu sm");
    },
    note: function (s, r) {
      return ["The stem is fixed at the top of the base, so only the pressure on its own height bends it: h<sub>s</sub> = " + fx(s.h3, 1) + " m, not H. M<sub>Ed</sub> = 1.35 × " + fx(r.Pss, 2) + " × " + fx(s.h3 / 3, 2) + " + 1.5 × " + fx(r.Pqs, 2) + " × " + fx(s.h3 / 2, 2) + " = " + fx(r.M_w, 1) + " kN m/m. K = " + fx(r.K_w, 3) + (r.okK && r.z_w >= 0.95 * r.d_w - 1e-9 ? ", so z = 0.95d." : ".") + " A thicker root lowers the steel and raises the shear resistance.",
              "Stem terikat di bahagian atas base, maka hanya tekanan pada tingginya sendiri yang melenturkannya: h<sub>s</sub> = " + fx(s.h3, 1) + " m, bukan H. M<sub>Ed</sub> = 1.35 × " + fx(r.Pss, 2) + " × " + fx(s.h3 / 3, 2) + " + 1.5 × " + fx(r.Pqs, 2) + " × " + fx(s.h3 / 2, 2) + " = " + fx(r.M_w, 1) + " kN m/m. K = " + fx(r.K_w, 3) + (r.okK && r.z_w >= 0.95 * r.d_w - 1e-9 ? ", maka z = 0.95d." : ".") + " Pangkal yang lebih tebal mengurangkan steel dan menaikkan shear resistance."];
    }
  });

  /* ------------------------------------------------------------------ §4: the toe and the heel */
  RZMini.add("u14-base", {
    title: ["The toe and the heel: two cantilevers", "Toe dan heel: dua cantilever"],
    lead: ["Worked Example 14.1. Each part carries its net load from §2; the moment is drawn on the tension side. Change the two lengths: which part needs more than the minimum steel?",
           "Worked Example 14.1. Setiap bahagian memikul net load daripada §2; moment dilukis pada bahagian tension. Ubah kedua-dua panjang: bahagian manakah yang memerlukan lebih daripada minimum steel?"],
    state: { a1: 0.8, a2: 2.2 },
    controls: [
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1.4, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0.4, max: 1.6, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) { var r = model(mix(WE, s)); r.bt = pick(r.Asd_t); r.bh = pick(r.Asd_hl); return r; },
    out: function (s, r) {
      if (!r.valid) return [{ sym: "q<sub>d</sub>", v: ["The base lifts", "Base terangkat"], tone: "bad", sub: ["lengthen the toe first (§2)", "panjangkan toe dahulu (§2)"] }];
      return [
        { sym: ["Toe: M<sub>Ed</sub>", "Toe: M<sub>Ed</sub>"], v: r.M_t, d: 1, unit: "kN m/m", sub: "V<sub>Ed</sub> = " + fx(r.V_t, 1) + (r.V_t <= r.Vmn_t ? " ≤ " : " > ") + fx(r.Vmn_t, 1) + " kN/m" },
        { sym: ["Toe: A<sub>s</sub>, bottom", "Toe: A<sub>s</sub>, bawah"], v: r.Asd_t, d: 0, unit: "mm²/m", sub: r.As_t < r.Asmin_t ? ["A<sub>s,min</sub> governs; the moment needs " + fx(r.As_t, 0), "A<sub>s,min</sub> menentukan; moment memerlukan " + fx(r.As_t, 0)] : ["from the moment", "daripada moment"] },
        { sym: ["Heel: M<sub>Ed</sub>", "Heel: M<sub>Ed</sub>"], v: r.M_hl, d: 1, unit: "kN m/m", sub: "V<sub>Ed</sub> = " + fx(r.V_hl, 1) + (r.V_hl <= r.Vmn_hl ? " ≤ " : " > ") + fx(r.Vmn_hl, 1) + " kN/m" },
        { sym: ["Heel: A<sub>s</sub>, top", "Heel: A<sub>s</sub>, atas"], v: r.Asd_hl, d: 0, unit: "mm²/m", sub: r.As_hl < r.Asmin_hl ? ["A<sub>s,min</sub> governs; the moment needs " + fx(r.As_hl, 0), "A<sub>s,min</sub> menentukan; moment memerlukan " + fx(r.As_hl, 0)] : (r.bh ? ["H" + r.bh.p + " at " + r.bh.s + " (" + fx(r.bh.A, 0) + ") for the moment", "H" + r.bh.p + " pada " + r.bh.s + " (" + fx(r.bh.A, 0) + ") untuk moment"] : "") }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 60) / 5.5, 84), x0 = 30 + (5.5 - r.B) * k / 2, X = function (x) { return x0 + x * k; }, yc = 84, xf = X(r.a1), xs = X(r.a1 + r.t), top = Math.max(Math.abs(r.M_hl), Math.abs(r.M_t), 60), km = 46 / top, i, u, pts;
      g.rect(X(0), yc - 6, r.B * k, 12, "conc"); g.rect(xf, 12, xs - xf, yc - 18, "colbox");
      if (!r.valid) { g.text(W / 2, H - 20, g.L(["The base lifts under the design loads", "Base terangkat di bawah design load"]), "bad", "m"); return; }
      pts = [[X(0), yc + 6]]; for (i = 0; i <= 20; i++) { u = r.a1 * i / 20; pts.push([X(u), yc + 6 + (r.nte * u * u / 2 - (r.nte - r.ntf) * u * u * u / (6 * r.a1)) * km]); } pts.push([xf, yc + 6]); g.poly(pts, "mdiag");
      pts = [[X(r.B), yc - 6]]; for (i = 0; i <= 20; i++) { u = r.a2 * i / 20; pts.push([X(r.B - u), yc - 6 - (r.nhe * u * u / 2 - (r.nhe - r.nhf) * u * u * u / (6 * r.a2)) * km]); } pts.push([xs, yc - 6]); g.poly(pts, "mdiag");
      g.text(xf - 4, yc + 20 + r.M_t * km, fx(r.M_t, 1), "num", "e"); g.text(xs + 6, yc - 12 - Math.max(r.M_hl, 0) * km, fx(r.M_hl, 1), "num");
      g.text(X(0), H - 8, g.L(["toe: net ", "toe: net "]) + fx(r.nte, 0) + "…" + fx(r.ntf, 0) + " ↑", "mu sm"); g.text(X(r.B), 14, g.L(["heel: net ", "heel: net "]) + fx(r.nhf, 0) + "…" + fx(r.nhe, 0) + " ↓", "mu sm", "e");
    },
    note: function (s, r) {
      if (!r.valid) return ["The design pressures of §2 are not valid for this base: lengthen the toe.", "Design pressure §2 tidak sah untuk base ini: panjangkan toe."];
      return ["Toe: " + fx(r.ntf, 1) + " × " + fx(s.a1, 1) + "²/2 + " + fx(r.nte - r.ntf, 1) + " × " + fx(s.a1, 1) + "²/3 = " + fx(r.M_t, 1) + " kN m/m, bottom in tension. Heel: " + fx(r.nhf, 1) + " × " + fx(s.a2, 1) + "²/2 + " + fx(r.nhe - r.nhf, 1) + " × " + fx(s.a2, 1) + "²/3 = " + fx(r.M_hl, 1) + " kN m/m, top in tension. The moment grows with the square of the length, so the long heel carries far more than the short toe, although its net load is smaller.",
              "Toe: " + fx(r.ntf, 1) + " × " + fx(s.a1, 1) + "²/2 + " + fx(r.nte - r.ntf, 1) + " × " + fx(s.a1, 1) + "²/3 = " + fx(r.M_t, 1) + " kN m/m, bahagian bawah tegang. Heel: " + fx(r.nhf, 1) + " × " + fx(s.a2, 1) + "²/2 + " + fx(r.nhe - r.nhf, 1) + " × " + fx(s.a2, 1) + "²/3 = " + fx(r.M_hl, 1) + " kN m/m, bahagian atas tegang. Moment bertambah dengan kuasa dua panjang, maka heel yang panjang memikul jauh lebih banyak daripada toe yang pendek, walaupun net load-nya lebih kecil."];
    }
  });

  /* ------------------------------------------------------------------ §5: crack control by bar spacing */
  var PART = { stem: ["w", "p_w", "s_w"], toe: ["t", "p_tb", "s_tb"], heel: ["hl", "p_hb", "s_hb"] };
  RZMini.add("u14-crack", {
    title: ["Crack control: is the bar spacing close enough?", "Crack control: adakah jarak bar cukup rapat?"],
    lead: ["Worked Example 14.1, starting on the heel with the notes’ H12 at 150. The line is Table 7.3N (w<sub>k</sub> = 0.3 mm); the point must lie on or below it. Close the bars, or change the bar size.",
           "Worked Example 14.1, bermula pada heel dengan H12 pada 150 dalam nota. Garisan itu ialah Table 7.3N (w<sub>k</sub> = 0.3 mm); titik mesti berada pada atau di bawahnya. Rapatkan bar, atau tukar saiz bar."],
    state: { part: "heel", bar: 12, sp: 150 },
    controls: [
      { k: "part", type: "seg", label: ["Part", "Bahagian"], opts: [["stem", "Stem"], ["toe", "Toe"], ["heel", "Heel"]] },
      { k: "bar", type: "seg", label: ["Bar", "Bar"], opts: [[10, "H10"], [12, "H12"], [16, "H16"]] },
      { k: "sp", type: "range", label: ["Bar spacing", "Jarak bar"], min: 75, max: 300, step: 25, unit: "mm" }
    ],
    calc: function (s) {
      var g = PART[s.part], q = {}, r; q[g[1]] = s.bar; q[g[2]] = s.sp; r = model(mix(WE, q));
      return { req: r["As_" + g[0]], need: r["Asd_" + g[0]], prov: r["Asp_" + g[0]], ratio: g[0] === "w" ? r.rqp_w : r.rqp_t, sig: r["sigs_" + g[0]], smax: r["smax_" + g[0]], okA: r["ok_As_" + g[0]], okS: r["ok_cr_" + g[0]] };
    },
    out: function (s, r) {
      var ok = r.okA && r.okS;
      return [
        { sym: "A<sub>s,prov</sub>", v: r.prov, d: 0, unit: "mm²/m", sub: [(r.okA ? "≥ " : "< ") + fx(r.need, 0) + " needed", (r.okA ? "≥ " : "< ") + fx(r.need, 0) + " diperlukan"] },
        { sym: "σ<sub>s</sub>", v: r.sig, d: 1, unit: "N/mm²", sub: "434.8 × " + fx(r.ratio, 3) + " × " + fx(r.req, 0) + "/" + fx(r.prov, 0) },
        { sym: ["Spacing allowed", "Jarak dibenarkan"], v: r.smax, d: 0, unit: "mm", sub: "Table 7.3N" },
        { sym: "H" + s.bar + " at " + s.sp, v: ok ? ["Passes", "Lulus"] : ["Fails", "Gagal"], tone: ok ? "good" : "bad", sub: !r.okA ? ["not enough steel for the moment or the minimum", "steel tidak cukup untuk moment atau nilai minimum"] : r.okS ? [s.sp + " ≤ " + fx(r.smax, 0) + " mm", s.sp + " ≤ " + fx(r.smax, 0) + " mm"] : [s.sp + " > " + fx(r.smax, 0) + " mm: too wide", s.sp + " > " + fx(r.smax, 0) + " mm: terlalu jarang"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var l = 36, rt = 14, t = 12, b = 34, X = function (v) { return l + (W - l - rt) * (Math.min(Math.max(v, 80), 400) - 80) / 320; }, Y = function (v) { return H - b - (H - t - b) * v / 320; }, v, line = [[X(80), Y(300)], [X(160), Y(300)]].concat(T73.map(function (q) { return [X(q[0]), Y(q[1])]; })).concat([[X(400), Y(50)]]);
      g.poly(line.concat([[X(400), Y(0)], [X(80), Y(0)], [X(80), Y(300)]]), "zgood");
      for (v = 100; v <= 300; v += 100) { g.line(l, Y(v), W - rt, Y(v), "grid"); g.text(l - 6, Y(v) + 4, String(v), "mu sm", "e"); }
      for (v = 80; v <= 400; v += 80) { g.line(X(v), t, X(v), H - b, "grid"); g.text(X(v), H - b + 15, String(v), "mu sm", "m"); }
      g.poly(line, "acc"); g.circle(X(r.sig), Y(s.sp), 6.5, r.okS ? "dotgood" : "dotbad");
      g.text(Math.min(X(r.sig) + 10, W - rt - 60), Y(s.sp) - 9, "H" + s.bar + "-" + s.sp, r.okS ? "good" : "bad");
      g.text(W - rt, H - 5, "σs (N/mm²)", "mu sm", "e"); g.text(l + 6, H - b - 8, g.L(["spacing (mm)", "jarak (mm)"]), "mu sm");
    },
    note: function (s, r) {
      return ["σ<sub>s</sub> is the steel stress under the quasi-permanent load: f<sub>yk</sub>/1.15 times the load ratio (" + fx(r.ratio, 3) + " for the " + s.part + ") times A<sub>s,req</sub>/A<sub>s,prov</sub>. Closing the bars helps twice: more steel lowers the stress, and the lower stress allows a wider spacing than the one now provided. A bar that only just satisfies the moment usually fails here.",
              "σ<sub>s</sub> ialah steel stress di bawah quasi-permanent load: f<sub>yk</sub>/1.15 didarab nisbah load (" + fx(r.ratio, 3) + " bagi " + s.part + ") didarab A<sub>s,req</sub>/A<sub>s,prov</sub>. Merapatkan bar membantu dua kali: lebih banyak steel menurunkan stress, dan stress yang lebih rendah membenarkan jarak yang lebih besar daripada jarak yang disediakan. Bar yang hanya cukup-cukup untuk moment biasanya gagal di sini."];
    }
  });

  /* ------------------------------------------------------------------ §6: a sloping backfill */
  RZMini.add("u14-slope", {
    title: ["A sloping backfill: P<sub>v</sub> and the heel", "Backfill bercerun: P<sub>v</sub> dan heel"],
    lead: ["The course notes’ second wall (heel 2.8 m, φ = 30°, γ = 16 kN/m³). Raise the slope from level to 20°: watch K<sub>a</sub>, the height of the virtual back and the heel moment, with P<sub>v</sub> at its tip and without.",
           "Wall kedua dalam nota kursus (heel 2.8 m, φ = 30°, γ = 16 kN/m³). Naikkan cerun daripada rata kepada 20°: perhatikan K<sub>a</sub>, tinggi virtual back dan moment heel, dengan P<sub>v</sub> di hujungnya dan tanpanya."],
    state: { theta: 15 },
    controls: [{ k: "theta", type: "range", label: ["Slope of the backfill θ", "Cerun backfill θ"], min: 0, max: 20, step: 1, unit: "°" }],
    calc: function (s) { var r = model(mix(FE, { theta: s.theta, pv: 1 })); r.M0 = model(mix(FE, { theta: s.theta, pv: 0 })).M_hl; r.lvl = !(s.theta > 0); if (r.lvl) { r.Ph = r.Ps; r.Pv = 0; } return r; },
    out: function (s, r) {
      return [
        { sym: "K<sub>a</sub>", v: r.Ka, d: 3, sub: ["level: " + fx(KaS(30, 0), 3), "rata: " + fx(KaS(30, 0), 3)] },
        { sym: "H", v: r.Ht, d: 2, unit: "m", sub: "4.5 + 2.8 tan θ + 0.4" },
        { sym: "P<sub>h</sub> · P<sub>v</sub>", v: fx(r.Ph, 1) + " · " + fx(r.Pv, 2), unit: "kN/m", sub: "P cos θ · P sin θ" },
        { sym: ["Heel moment M<sub>Ed</sub>", "Moment heel M<sub>Ed</sub>"], v: fx(r.M_hl, 1) + " kN m/m", tone: r.lvl ? "good" : "bad", sub: r.lvl ? ["level backfill: no P<sub>v</sub>", "backfill rata: tiada P<sub>v</sub>"] : ["with P<sub>v</sub> at the tip; without it only " + fx(r.M0, 1), "dengan P<sub>v</sub> di hujung; tanpanya hanya " + fx(r.M0, 1)] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 222; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 120) / 5.2, (H - 34) / 7), x0 = 30, y0 = H - 22, X = function (x) { return x0 + x * k; }, Y = function (z) { return y0 - z * k; }, xs = X(r.a1 + r.t), xe = X(r.B), th = s.theta * RAD, yT = Y(r.Ht / 3), L = 46;
      g.poly([[xs, Y(r.h)], [xs, Y(r.h + r.h3)], [xe, Y(r.Ht)], [xe, Y(r.h)], [xs, Y(r.h)]], "block"); section(g, r, X, Y, r.h + r.h3);
      g.line(xe, Y(r.Ht), Math.min(xe + 50, W - 4), Y(r.Ht) - (Math.min(xe + 50, W - 4) - xe) * Math.tan(th), "mut"); g.line(xe, Y(0), xe, Y(r.Ht), "mut dash");
      g.line(xe + L * Math.cos(th), yT - L * Math.sin(th), xe + 3, yT, "acc"); g.poly([[xe + 10 * Math.cos(th - 0.5), yT - 10 * Math.sin(th - 0.5)], [xe + 2, yT], [xe + 10 * Math.cos(th + 0.5), yT - 10 * Math.sin(th + 0.5)]], "acc");
      g.text(xe + L * Math.cos(th) + 4, yT - L * Math.sin(th) + 4, "P", "ac");
      if (!r.lvl) { vert(g, xe, Y(r.h) - 34, Y(r.h) - 2, "badl"); g.text(xe + 6, Y(r.h) - 22, "Pv", "bad"); }
      g.dim(xe + 26, Y(r.Ht), xe + 26, Y(0), "", "mut"); g.text(xe + 32, Y(r.Ht * 0.72), "H = " + fx(r.Ht, 2), "mu sm");
      g.line(xs, Y(r.h), xe, Y(r.h), "acc");
    },
    note: function (s, r) {
      return r.lvl
        ? ["A level backfill: the thrust is horizontal, K<sub>a</sub> = " + fx(r.Ka, 3) + " and H = 4.9 m. Raise θ and the thrust turns parallel to the surface.", "Backfill rata: thrust mendatar, K<sub>a</sub> = " + fx(r.Ka, 3) + " dan H = 4.9 m. Naikkan θ dan thrust menjadi selari dengan permukaan."]
        : ["The thrust P = " + fx(r.Pr, 2) + " kN/m acts parallel to the surface. Its vertical part P<sub>v</sub> = " + fx(r.Pv, 2) + " kN helps the stability, but it acts on the virtual back, which is the tip of the heel: 1.35 × " + fx(r.Pv, 2) + " × 2.8 = " + fx(1.35 * r.Pv * 2.8, 1) + " kN m/m by itself. Every force in the stability table must load a member too.",
           "Thrust P = " + fx(r.Pr, 2) + " kN/m bertindak selari dengan permukaan. Bahagian menegaknya P<sub>v</sub> = " + fx(r.Pv, 2) + " kN membantu stability, tetapi ia bertindak pada virtual back, iaitu hujung heel: 1.35 × " + fx(r.Pv, 2) + " × 2.8 = " + fx(1.35 * r.Pv * 2.8, 1) + " kN m/m dengan sendirinya. Setiap daya dalam jadual stability mesti juga membebani satu bahagian."];
    }
  });

  /* ------------------------------------------------------------------ §6: the key */
  var N13 = mix(WE, { a2: 2.0 });
  RZMini.add("u14-key", {
    title: ["A key under the base", "Key di bawah base"],
    lead: ["The notes’ wall of Unit 13 (heel 2.0 m), which slides in Combination 2. Deepen the key: the passive force grows with the square of its depth. How deep before the check needs no more than half of it?",
           "Wall dalam nota Unit 13 (heel 2.0 m), yang menggelongsor dalam Combination 2. Dalamkan key: daya pasif bertambah dengan kuasa dua kedalamannya. Sedalam manakah sebelum semakan memerlukan tidak lebih daripada separuh daripadanya?"],
    state: { ak: 0.6 },
    controls: [{ k: "ak", type: "range", label: ["Depth of the key a<sub>k</sub>", "Kedalaman key a<sub>k</sub>"], min: 0, max: 1.2, step: 0.05, unit: "m", d: 2 }],
    calc: function (s) { return sums(mix(N13, { ak: s.ak })); },
    out: function (s, r) {
      var ok = r.ok_s1 && r.ok_s2, half = r.mobk <= 0.5 + 1e-9;
      return [
        { sym: "H<sub>p</sub> = ½K<sub>p</sub>γa<sub>k</sub>²", v: r.Hp, d: 1, unit: "kN", sub: "K<sub>p</sub> = " + fx(r.Kp, 2) },
        { sym: ["Combination 1", "Combination 1"], v: fx(r.Hd, 1) + (r.ok_s1 ? " ≤ " : " > ") + fx(r.RdT, 1), unit: "kN", sub: fx(r.Rd, 1) + " + " + fx(r.Hp, 1) },
        { sym: ["Combination 2", "Combination 2"], v: fx(r.Hd2, 1) + (r.ok_s2 ? " ≤ " : " > ") + fx(r.Rd2T, 1), unit: "kN", sub: fx(r.Rd2, 1) + " + " + fx(r.Hp2, 1) + " (K<sub>p,d</sub> = " + fx(r.Kpd, 3) + ")" },
        { sym: ["Passive force used", "Daya pasif digunakan"], v: s.ak > 0 ? fx(100 * r.mobk, 0) + " %" : "–", tone: ok && half ? "good" : "bad", sub: !ok ? ["the wall still slides in Combination 2", "wall masih menggelongsor dalam Combination 2"] : half ? ["both combinations pass, on no more than half of H<sub>p</sub>", "kedua-dua combination lulus, dengan tidak lebih daripada separuh H<sub>p</sub>"] : ["passes on paper, but leans on too much of H<sub>p</sub>: go deeper", "lulus di atas kertas, tetapi terlalu bergantung pada H<sub>p</sub>: dalamkan lagi"] }
      ];
    },
    height: function (W) { return 160; },
    draw: function (g, s, r, W, H) {
      var x0 = 14, x1 = W - 14, top = Math.max(r.Hd2, r.Rd2T) * 1.08, X = function (v) { return x0 + (x1 - x0) * v / top; };
      g.text(x0, 18, g.L(["Combination 2: sliding force", "Combination 2: daya sliding"]), "mu sm"); g.rect(x0, 24, X(r.Hd2) - x0, 20, "zbad"); g.text(X(r.Hd2) - 6, 39, fx(r.Hd2, 1), "num", "e");
      g.text(x0, 68, g.L(["friction + passive force of the key", "friction + daya pasif key"]), "mu sm"); g.rect(x0, 74, X(r.Rd2) - x0, 20, "zgood"); g.text(X(r.Rd2) - 6, 89, fx(r.Rd2, 1), "num", "e");
      if (r.Hp2 > 0) { g.rect(X(r.Rd2), 74, X(r.Rd2T) - X(r.Rd2), 20, "block"); if (X(r.Rd2T) - X(r.Rd2) > 34) g.text(X(r.Rd2T) - 4, 89, fx(r.Hp2, 1), "ac sm", "e"); }
      g.line(X(r.Hd2), 20, X(r.Hd2), 100, "badl dash");
      g.text(x0, 128, g.L(["key " + fx(s.ak, 2) + " m deep: passive pressure " + fx(r.Kp * 19 * s.ak, 0) + " kN/m² at its foot", "key sedalam " + fx(s.ak, 2) + " m: passive pressure " + fx(r.Kp * 19 * s.ak, 0) + " kN/m² di kakinya"]), "mu sm");
      g.text(x0, 146, g.L(["only the depth below the base is counted", "hanya kedalaman di bawah base yang dikira"]), "mu sm");
    },
    note: function (s, r) {
      return s.ak > 0
        ? ["To slide, the wall must push the soil in front of the key out of the way: K<sub>p</sub> = 1/K<sub>a</sub> = " + fx(r.Kp, 2) + ". In Combination 2 the weaker soil gives K<sub>p,d</sub> = " + fx(r.Kpd, 3) + " and H<sub>p</sub> = " + fx(r.Hp2, 1) + " kN, of which the check needs (" + fx(r.Hd2, 1) + " − " + fx(r.Rd2, 1) + ")/" + fx(r.Hp2, 1) + " = " + fx(100 * r.mobk, 0) + " %. Passive pressure needs movement to develop, so a design should not lean on all of it.",
           "Untuk menggelongsor, wall mesti menolak tanah di hadapan key: K<sub>p</sub> = 1/K<sub>a</sub> = " + fx(r.Kp, 2) + ". Dalam Combination 2, tanah yang lebih lemah memberi K<sub>p,d</sub> = " + fx(r.Kpd, 3) + " dan H<sub>p</sub> = " + fx(r.Hp2, 1) + " kN, dan semakan memerlukan (" + fx(r.Hd2, 1) + " − " + fx(r.Rd2, 1) + ")/" + fx(r.Hp2, 1) + " = " + fx(100 * r.mobk, 0) + " % daripadanya. Passive pressure memerlukan pergerakan untuk terhasil, maka sesuatu design tidak wajar bergantung pada kesemuanya."]
        : ["Without a key the wall passes combination 1 (" + fx(r.Hd, 1) + " ≤ " + fx(r.Rd, 1) + " kN) and slides in Combination 2 (" + fx(r.Hd2, 1) + " > " + fx(r.Rd2, 1) + " kN).", "Tanpa key, wall lulus combination 1 (" + fx(r.Hd, 1) + " ≤ " + fx(r.Rd, 1) + " kN) dan menggelongsor dalam Combination 2 (" + fx(r.Hd2, 1) + " > " + fx(r.Rd2, 1) + " kN)."];
    }
  });

  /* ------------------------------------------------------------------ §6: water behind the wall */
  var DRY = sums(WE);
  RZMini.add("u14-water", {
    title: ["Water behind the wall", "Air di belakang wall"],
    lead: ["The revised wall of Unit 13, which passes every check when drained. Block the drains and let the water table rise: watch the thrust, the uplift and the sliding check.",
           "Wall Unit 13 yang telah diubah, yang lulus setiap semakan apabila bersaliran. Sekat saliran dan biarkan water table naik: perhatikan thrust, uplift dan semakan sliding."],
    state: { dr: "blocked", zw: 1.5 },
    controls: [
      { k: "dr", type: "seg", label: ["Drains", "Saliran"], opts: [["working", ["Working", "Berfungsi"]], ["blocked", ["Blocked", "Tersekat"]]] },
      { k: "zw", type: "range", label: ["Water table below the surface z<sub>w</sub>", "Water table di bawah permukaan z<sub>w</sub>"], min: 0, max: 4.5, step: 0.1, unit: "m", d: 1, show: function (s) { return s.dr === "blocked"; } }
    ],
    calc: function (s) { var r = s.dr === "blocked" ? sums(mix(WE, { zw: s.zw, gsat: 20 })) : sums(WE); r.wet = s.dr === "blocked"; return r; },
    out: function (s, r) {
      return [
        { sym: ["Soil thrust", "Thrust tanah"], v: r.Ps, d: 1, unit: "kN", sub: r.wet ? ["submerged below the water table", "terendam di bawah water table"] : ["drained", "bersaliran"] },
        { sym: ["Water thrust", "Thrust air"], v: r.Pw, d: 1, unit: "kN", sub: r.wet ? ["½ × 9.81 × " + fx(r.hwb, 1) + "²; in all × " + fx(r.HkG / DRY.HkG, 2), "½ × 9.81 × " + fx(r.hwb, 1) + "²; kesemuanya × " + fx(r.HkG / DRY.HkG, 2)] : "–" },
        { sym: "ΣV<sub>k,G</sub>", v: r.VkG, d: 1, unit: "kN", sub: r.wet ? ["uplift " + fx(r.Uw, 1) + " kN", "uplift " + fx(r.Uw, 1) + " kN"] : ["no uplift", "tiada uplift"] },
        { sym: ["Sliding, combination 1", "Sliding, combination 1"], v: fx(r.Hd, 1) + (r.ok_s1 ? " ≤ " : " > ") + fx(r.Rd, 1) + " kN", tone: r.ok_s1 ? "good" : "bad", sub: r.ok_s1 ? ["friction " + fx(100 * (r.Rd / r.Hd - 1), 0) + " % above the sliding force", "friction " + fx(100 * (r.Rd / r.Hd - 1), 0) + " % melebihi daya sliding"] : ["sliding force " + fx(100 * (r.Hd / r.Rd - 1), 0) + " % above the friction", "daya sliding " + fx(100 * (r.Hd / r.Rd - 1), 0) + " % melebihi friction"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var ky = (H - 36) / 4.9, kx = (W - 150) / 80, xw = 44, yt = 14, yb = yt + 4.9 * ky, Ka = r.Ka, zw = r.wet ? s.zw : 4.9, yw = yt + zw * ky, p0 = Ka * 10, pz = Ka * (19 * zw + 10), pH = r.wet ? r.pH : Ka * (19 * 4.9 + 10), u = r.wet ? r.uH : 0, X = function (p) { return xw + p * kx; };
      g.rect(8, yt, xw - 8, yb - yt, "block"); g.line(xw, yt, xw, yb, "ink thick");
      if (r.wet) { g.rect(8, yw, xw - 8, yb - yw, "zbad"); g.line(8, yw, X(pz) + 30, yw, "badl dash"); g.text(X(pz) + 34, yw + 4, g.L(["water table", "water table"]), "bad sm"); }
      g.poly([[X(0), yt], [X(p0), yt], [X(pz), yw], [X(pH), yb], [X(0), yb], [X(0), yt]], "mdiag");
      if (r.wet) { g.poly([[X(pz), yw], [X(pH + u), yb], [X(pH), yb], [X(pz), yw]], "zbad"); g.text(X(pH + u) + 4, yb, fx(pH + u, 0), "num"); g.text(X(pH) - 4, yb - 6, fx(pH, 0), "mu sm", "e"); }
      else g.text(X(pH) + 4, yb, fx(pH, 0), "num");
      g.text(W - 4, H - 4, g.L(["pressure in kN/m²: soil, and water in red", "tekanan dalam kN/m²: tanah, dan air dalam merah"]), "mu sm", "e");
    },
    note: function (s, r) {
      return r.wet
        ? ["Below the water table the soil pushes with its submerged weight only (γ′ = " + fx(r.gsub, 2) + " kN/m³), so the soil thrust falls from " + fx(DRY.Ps, 1) + " to " + fx(r.Ps, 1) + " kN. But the water pushes with its full weight, K<sub>a</sub> does not apply to it, and it lifts the base as well: the thrust is " + fx(r.HkG / DRY.HkG, 2) + " times the drained one while the weight falls from " + fx(DRY.VkG, 1) + " to " + fx(r.VkG, 1) + " kN. A drain costs far less than the base that would hold this water.",
           "Di bawah water table, tanah hanya menolak dengan berat terendamnya (γ′ = " + fx(r.gsub, 2) + " kN/m³), maka thrust tanah turun daripada " + fx(DRY.Ps, 1) + " kepada " + fx(r.Ps, 1) + " kN. Tetapi air menolak dengan berat penuhnya, K<sub>a</sub> tidak terpakai padanya, dan ia juga mengangkat base: thrust menjadi " + fx(r.HkG / DRY.HkG, 2) + " kali thrust bersaliran manakala berat turun daripada " + fx(DRY.VkG, 1) + " kepada " + fx(r.VkG, 1) + " kN. Saliran jauh lebih murah daripada base yang mampu menahan air ini."]
        : ["Drained: the soil thrust is " + fx(r.Ps, 1) + " kN and there is no water pressure and no uplift. Sliding in combination 1: " + fx(r.Hd, 1) + " ≤ " + fx(r.Rd, 1) + " kN. Every wall in this course relies on this: weep holes and a drainage layer behind the stem.",
           "Bersaliran: thrust tanah ialah " + fx(r.Ps, 1) + " kN dan tiada tekanan air serta tiada uplift. Sliding dalam combination 1: " + fx(r.Hd, 1) + " ≤ " + fx(r.Rd, 1) + " kN. Setiap wall dalam kursus ini bergantung pada perkara ini: weep hole dan lapisan saliran di belakang stem."];
    }
  });
})();
