/* FEM by Hand: worked solutions — the page engine.
   One file, no framework. The book's content arrives as data (window.BOOK, written by tools/build.mjs from content/*.md);
   mathematics is typeset in the browser by KaTeX (MIT, vendored); the figures are the book's own drawings as SVG.
   Views (hash routes): #home, #ch-N, #ch-N-know|exam|ex|sq|pp|key, #ex-C-N, #sq-C-a, #pp-C-N, #formulas, #types, #about.
   Stored in this browser only: preferences under "seaa4243-prefs" (shared with the course pages) and progress under
   "seaa4243-byhand-v1". Nothing is sent anywhere.
   SPDX-License-Identifier: MIT · Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  'use strict';
  var B = window.BOOK, D = document, H = D.documentElement;
  var $ = function (s, r) { return (r || D).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var strip = function (h) { return String(h || '').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/\s+/g, ' ').trim(); };

  /* ---------- strings of the interface: [English, Bahasa Melayu]. The book's content stays in English. ---------- */
  var S = {
    'crumb.students': ['For My Students', 'Untuk Pelajar Saya'],
    'brand': ['SEAA 4243 · Faculty of Civil Engineering, UTM', 'SEAA 4243 · Fakulti Kejuruteraan Awam, UTM'],
    'h1': ['FEM by Hand: Worked Solutions', 'FEM by Hand: Worked Solutions'],
    'sub': ['Every worked example, short question and practice problem of the companion book, step by step.', 'Setiap worked example, soalan pendek dan practice problem dalam buku pendamping, langkah demi langkah.'],
    'nav.home': ['Overview', 'Gambaran'], 'nav.formulas': ['Formula sheet', 'Formula sheet'], 'nav.types': ['Question types', 'Jenis soalan'], 'nav.about': ['How to use', 'Cara guna'],
    'nav.ch': ['Chapter', 'Bab'], 'ch': ['Chapter', 'Bab'],
    'pref.lang': ['Bahasa', 'Language'], 'pref.theme.dark': ['Dark theme', 'Tema gelap'], 'pref.theme.light': ['Light theme', 'Tema cerah'],
    'pref.font.tip': ['Text size {pct}% (click: {next}%)', 'Saiz teks {pct}% (klik: {next}%)'], 'pref.info': ['About this screen', 'Tentang skrin ini'],
    'tb.read': ['Read', 'Baca'], 'tb.try': ['Try first', 'Cuba dulu'], 'tb.mode': ['Mode', 'Mod'], 'tb.view': ['Level of detail', 'Tahap perincian'],
    'tb.detailed': ['Detailed', 'Terperinci'], 'tb.compact': ['Compact', 'Ringkas'], 'tb.formulas': ['Formulas', 'Formula'], 'tb.print': ['Print or save as PDF', 'Cetak atau simpan sebagai PDF'],
    'tb.prev': ['Previous', 'Sebelum'], 'tb.next': ['Next', 'Seterusnya'],
    'sec.know': ['What you must know', 'Apa yang mesti anda tahu'], 'sec.exam': ['How this chapter is examined', 'Cara bab ini diuji'], 'sec.ex': ['Worked examples', 'Worked examples'],
    'sec.sq': ['Short questions', 'Soalan pendek'], 'sec.pp': ['Practice problems', 'Practice problems'], 'sec.key': ['Key takeaways', 'Key takeaways'], 'sec.intro': ['Chapter overview', 'Gambaran bab'],
    'sec.know.d': ['The theory in one or two pages: the equations and the sign conventions the examples use.', 'Teori dalam satu atau dua halaman: persamaan dan sign convention yang digunakan dalam contoh.'],
    'sec.exam.d': ['The question types of this chapter and what the marks are given for.', 'Jenis soalan bab ini dan untuk apa markah diberi.'],
    'sec.ex.d': ['Full solutions on a calculation sheet: reference, working, result.', 'Penyelesaian penuh atas calculation sheet: rujukan, jalan kerja, keputusan.'],
    'sec.sq.d': ['Explain-type questions with model answers. Answer first, then compare.', 'Soalan jenis terangkan dengan model answer. Jawab dahulu, kemudian banding.'],
    'sec.pp.d': ['Problems to solve on your own. Type your answers to check them.', 'Masalah untuk diselesaikan sendiri. Taip jawapan anda untuk disemak.'],
    'sec.key.d': ['What to carry out of the chapter.', 'Apa yang perlu dibawa keluar daripada bab ini.'],
    'panel.contents': ['Chapter contents', 'Kandungan bab'], 'panel.steps': ['Steps of this solution', 'Langkah penyelesaian ini'], 'panel.figure': ['Figure of the problem', 'Rajah masalah'],
    'panel.score': ['Checked answers: {a} of {b}', 'Jawapan disemak betul: {a} daripada {b}'],
    'sheet.ref': ['Ref.', 'Ruj.'], 'sheet.calc': ['Calculations', 'Pengiraan'], 'sheet.out': ['Output', 'Keputusan'],
    'row.picture': ['Physical picture', 'Physical picture'], 'row.plan': ['Plan', 'Plan'], 'row.interp': ['Interpretation', 'Interpretation'], 'row.step': ['Step', 'Step'],
    'sid.picture': ['Picture', 'Picture'], 'sid.plan': ['Plan', 'Plan'], 'sid.interp': ['Meaning', 'Makna'], 'sid.other': ['Note', 'Nota'],
    'ex.eyebrow': ['Worked example', 'Worked example'], 'ex.examtype': ['Exam type', 'Jenis soalan'], 'ex.done': ['Done', 'Selesai'], 'ex.mark': ['Mark as done', 'Tanda selesai'], 'ex.unmark': ['Done ✓ (click to undo)', 'Selesai ✓ (klik untuk batal)'],
    'ex.pages': ['Book pages {p}', 'Halaman buku {p}'], 'ex.problem': ['Problem', 'Soalan'],
    'try.lead': ['Work this step on paper first. Then check your numbers, or reveal the step.', 'Buat langkah ini atas kertas dahulu. Kemudian semak nombor anda, atau dedahkan langkah ini.'],
    'try.lead0': ['Work this step on paper first, then reveal it to compare.', 'Buat langkah ini atas kertas dahulu, kemudian dedahkan untuk membanding.'],
    'try.check': ['Check', 'Semak'], 'try.reveal': ['Reveal this step', 'Dedahkan langkah ini'], 'try.yours': ['Your value', 'Nilai anda'],
    'try.bar': ['{a} of {b} steps revealed', '{a} daripada {b} langkah didedahkan'], 'try.next': ['Reveal next step', 'Dedahkan langkah seterusnya'], 'try.all': ['Reveal all', 'Dedahkan semua'], 'try.reset': ['Hide all again', 'Sembunyikan semula'],
    'fb.ok': ['Correct', 'Betul'], 'fb.no': ['Not yet', 'Belum tepat'], 'fb.sign': ['The size is right; check the sign.', 'Magnitud betul; semak tanda.'],
    'fb.units': ['The digits are right; check the units (a power of ten).', 'Digit betul; semak unit (kuasa sepuluh).'], 'fb.nan': ['Type a number, e.g. 12.5 or 1.2e-3', 'Taip nombor, cth. 12.5 atau 1.2e-3'],
    'fb.book': ['The book gives {v}', 'Buku memberi {v}'], 'fb.close': ['Close: check your rounding.', 'Hampir: semak pembundaran anda.'],
    'sq.ph': ['Write your answer here in two or three sentences first (this box is not saved).', 'Tulis jawapan anda di sini dalam dua atau tiga ayat dahulu (kotak ini tidak disimpan).'],
    'sq.show': ['Show the model answer', 'Tunjuk model answer'], 'sq.hide': ['Hide the model answer', 'Sembunyikan model answer'], 'sq.model': ['Model answer', 'Model answer'],
    'sq.rate': ['Compare with your answer:', 'Bandingkan dengan jawapan anda:'], 'sq.ok': ['I had it', 'Saya dapat'], 'sq.part': ['Partly', 'Sebahagian'], 'sq.no': ['Not yet', 'Belum'],
    'sq.showall': ['Show all model answers', 'Tunjuk semua model answer'], 'sq.hideall': ['Hide all model answers', 'Sembunyikan semua model answer'],
    'pp.check': ['Check my answers', 'Semak jawapan saya'], 'pp.show': ['Show the book\u2019s answers', 'Tunjuk jawapan buku'], 'pp.hide': ['Hide the book\u2019s answers', 'Sembunyikan jawapan buku'],
    'pp.answers': ['Answers.', 'Answers.'], 'pp.solved': ['I have solved it', 'Saya sudah selesaikan'], 'pp.score': ['{a} of {b} correct', '{a} daripada {b} betul'],
    'pp.hint': ['Solve on paper, then type your final values. A value within {t}% of the book\u2019s counts as correct.', 'Selesaikan atas kertas, kemudian taip nilai akhir anda. Nilai dalam lingkungan {t}% daripada nilai buku dikira betul.'],
    'ov.h': ['All the book\u2019s questions, solved step by step', 'Semua soalan dalam buku, diselesaikan langkah demi langkah'],
    'ov.lead': ['Ten chapters, {ex} worked examples, {sq} short questions and {pp} practice problems from the companion book “Finite Element Method: Solving Problems by Hand, Step by Step”. Each solution is laid out as a calculation sheet: reference, working, result, with the book\u2019s side notes beside the step they belong to.',
      'Sepuluh bab, {ex} worked examples, {sq} soalan pendek dan {pp} practice problems daripada buku pendamping “Finite Element Method: Solving Problems by Hand, Step by Step”. Setiap penyelesaian disusun sebagai calculation sheet: rujukan, jalan kerja, keputusan, dengan side notes buku di sebelah langkah yang berkaitan.'],
    'ov.route': ['A good way to study a solution', 'Cara yang baik untuk belajar satu penyelesaian'],
    'ov.r1': ['Read the problem', 'Baca soalan'], 'ov.r2': ['Switch to Try first', 'Tukar ke Cuba dulu'], 'ov.r3': ['Work each step on paper', 'Buat setiap langkah atas kertas'], 'ov.r4': ['Check, then reveal', 'Semak, kemudian dedahkan'], 'ov.r5': ['Read the side notes', 'Baca side notes'], 'ov.r6': ['Do the practice problem', 'Buat practice problem'],
    'ov.continue': ['Continue', 'Sambung'], 'ov.start': ['Start with Example 1.1', 'Mula dengan Example 1.1'], 'ov.progress': ['Your progress', 'Kemajuan anda'],
    'ov.pnote': ['Kept in this browser only. It is your own record, not a mark.', 'Disimpan dalam pelayar ini sahaja. Ia rekod anda sendiri, bukan markah.'], 'ov.reset': ['Reset progress', 'Set semula kemajuan'], 'ov.resetq': ['Click again to clear all ticks and typed answers', 'Klik sekali lagi untuk memadam semua tanda dan jawapan'],
    'ov.search': ['Search the questions', 'Cari soalan'], 'ov.searchph': ['e.g. stepped bar, settlement, buckling load, CST', 'cth. stepped bar, settlement, buckling load, CST'],
    'ov.kind': ['Show', 'Papar'], 'ov.k.all': ['All', 'Semua'], 'ov.k.ex': ['Worked examples', 'Worked examples'], 'ov.k.sq': ['Short questions', 'Soalan pendek'], 'ov.k.pp': ['Practice problems', 'Practice problems'],
    'ov.chap': ['Chapter', 'Bab'], 'ov.type': ['Question type (Appendix B)', 'Jenis soalan (Appendix B)'], 'ov.type.any': ['Any type', 'Semua jenis'], 'ov.todo': ['Not done yet', 'Belum selesai'],
    'ov.count': ['{n} items shown', '{n} item dipaparkan'], 'ov.empty': ['Nothing matches. Clear the search or the filters.', 'Tiada padanan. Kosongkan carian atau penapis.'], 'ov.clear': ['Clear filters', 'Kosongkan penapis'],
    'ov.sqcard': ['{n} explain-type questions with model answers', '{n} soalan jenis terangkan dengan model answer'], 'ov.ppcard': ['{n} problems with answers to check', '{n} masalah dengan jawapan untuk disemak'],
    'tag.ex': ['Example', 'Example'], 'tag.sq': ['Short question', 'Soalan pendek'], 'tag.pp': ['Practice', 'Practice'], 'tag.steps': ['{n} steps', '{n} langkah'],
    'types.h': ['Index of question types', 'Indeks jenis soalan'], 'types.lead': ['Appendix B of the book: every worked example and practice problem under the type of question it answers. Name the type first, then follow its steps.', 'Appendix B buku: setiap worked example dan practice problem di bawah jenis soalan yang dijawabnya. Kenal pasti jenis soalan dahulu, kemudian ikut langkahnya.'],
    'types.type': ['Question type', 'Jenis soalan'], 'types.ex': ['Worked examples', 'Worked examples'], 'types.pp': ['Practice problems', 'Practice problems'],
    'f.h': ['Formula sheet', 'Formula sheet'], 'f.open': ['Open as a page', 'Buka sebagai halaman'], 'close': ['Close', 'Tutup'], 'fig': ['Figure', 'Figure'], 'fig.zoom': ['Enlarge {n}', 'Besarkan {n}'], 'fig.sketch': ['Drawing in the book', 'Lukisan dalam buku'],
    'fig.again': ['Shown again here for this question · from {src}', 'Dipaparkan semula di sini untuk soalan ini · daripada {src}'],
    'tip.calc.k': ['Calculator', 'Calculator'], 'tip.calc.h': ['solve it in matrix mode.', 'selesaikan dalam matrix mode.'],
    'tip.calc.b': ['The lecturer\u2019s advice: enter the coefficient matrix as MatA and the right-hand side as MatB, then compute MatA\u207b\u00b9 \u00d7 MatB. For two to four unknowns the simultaneous-equation mode gives the same. Write the system and the answers on your paper; the lines of this step are the route by hand, which shows what the calculator does.',
      'Nasihat pensyarah: masukkan coefficient matrix sebagai MatA dan right-hand side sebagai MatB, kemudian kira MatA\u207b\u00b9 \u00d7 MatB. Untuk dua hingga empat unknown, mode simultaneous equation memberi jawapan yang sama. Tulis sistem dan jawapannya di atas kertas; baris-baris dalam langkah ini ialah cara by hand, yang menunjukkan apa yang calculator buat.'],
    'about.h': ['How to use this page and the book', 'Cara guna halaman ini dan buku'], 'about.app': ['This page', 'Halaman ini'],
    'guide.h': ['About this screen', 'Tentang skrin ini'],
    'g.tabs': ['Chapter tabs', 'Tab bab'], 'g.tabs.d': ['Overview lists everything and lets you search and filter. Each chapter tab opens that chapter; the count beside it is the number of items you have finished.', 'Gambaran menyenaraikan semuanya dan membolehkan carian serta tapisan. Setiap tab bab membuka bab itu; kiraan di sebelahnya ialah bilangan item yang anda sudah selesaikan.'],
    'g.sheet': ['The calculation sheet', 'Calculation sheet'], 'g.sheet.d': ['Ref. names the step and the textbook reference; Calculations holds the working exactly as you would write it in an examination; Output holds the result of the step and the book\u2019s side notes.', 'Ruj. menamakan langkah dan rujukan textbook; Pengiraan memuatkan jalan kerja seperti yang anda tulis dalam peperiksaan; Keputusan memuatkan hasil langkah itu dan side notes buku.'],
    'g.notes': ['Side notes', 'Side notes'], 'g.notes.d': ['KEY POINT (blue), SHORTCUT (green), PITFALL (red), INSIGHT (teal), HOW TO ANSWER (purple), OTHER ROUTES (amber), TEXTBOOK (grey): the same seven kinds as in the book.', 'KEY POINT (biru), SHORTCUT (hijau), PITFALL (merah), INSIGHT (teal), HOW TO ANSWER (ungu), OTHER ROUTES (amber), TEXTBOOK (kelabu): tujuh jenis yang sama seperti dalam buku.'],
    'g.try': ['Read and Try first', 'Baca dan Cuba dulu'], 'g.try.d': ['Read shows the whole solution. Try first hides every step: work it on paper, type the values asked, press Check, then reveal the step and compare your working line by line.', 'Baca memaparkan seluruh penyelesaian. Cuba dulu menyembunyikan setiap langkah: buat atas kertas, taip nilai yang diminta, tekan Semak, kemudian dedahkan langkah itu dan bandingkan jalan kerja anda baris demi baris.'],
    'g.view': ['Detailed and Compact', 'Terperinci dan Ringkas'], 'g.view.d': ['Compact keeps the working and the results only, as in an answer scheme; Detailed adds the physical picture, the interpretation and the side notes.', 'Ringkas mengekalkan jalan kerja dan keputusan sahaja, seperti answer scheme; Terperinci menambah physical picture, interpretation dan side notes.'],
    'g.tools': ['Formulas, print, figures', 'Formula, cetak, rajah'], 'g.tools.d': ['Formulas opens the formula sheet of Appendix A beside your work. Print gives an A4 calculation sheet. Click a figure, or a figure number in the text, to enlarge it.', 'Formula membuka formula sheet Appendix A di sebelah kerja anda. Cetak memberi calculation sheet A4. Klik rajah, atau nombor rajah dalam teks, untuk membesarkannya.'],
    'g.prefs': ['Settings', 'Tetapan'], 'g.prefs.d': ['Language of the interface (BM / EN; the book\u2019s content stays in English), light or dark theme, text size (AA: four sizes in turn), the QR code of this page, and this guide (ⓘ).', 'Bahasa antara muka (BM / EN; kandungan buku kekal dalam bahasa Inggeris), tema cerah atau gelap, saiz teks (AA: empat saiz bergilir), kod QR halaman ini, dan panduan ini (ⓘ).'],
    'g.keys': ['Keys', 'Kekunci'], 'g.keys.d': ['In a solution: N reveals the next step (Try first), ← and → go to the previous and next example, F opens the formula sheet, Esc closes a panel.', 'Dalam penyelesaian: N mendedahkan langkah seterusnya (Cuba dulu), ← dan → ke contoh sebelum dan seterusnya, F membuka formula sheet, Esc menutup panel.'],
    'draft': ['Draft', 'Deraf'], 'draft.note': ['Built from the draft of the book ({v}). The solutions follow the book line by line; if a number here differs from your copy of the book, tell your lecturer.', 'Dibina daripada deraf buku ({v}). Penyelesaian mengikut buku baris demi baris; jika ada nombor di sini yang berbeza daripada salinan buku anda, maklumkan kepada pensyarah.'],
    'foot.lect': ['SEAA 4243 Finite Element Method · Faculty of Civil Engineering, Universiti Teknologi Malaysia. Lecturer: Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin.', 'SEAA 4243 Finite Element Method · Fakulti Kejuruteraan Awam, Universiti Teknologi Malaysia. Pensyarah: Prof. Madya Ts. Dr. Ahmad Razin Zainal Abidin.'],
    'foot.book': ['The problems, solutions, side notes and figures are those of the book “Finite Element Method: Solving Problems by Hand, Step by Step” by Ahmad Razin Zainal Abidin, Yip Bao Fang and Airil Yasreen Mohd Yassin, shown here with the authors\u2019 consent for the students of SEAA 4243. They remain the authors\u2019 work and are not under the open licence below.',
      'Soalan, penyelesaian, side notes dan rajah adalah daripada buku “Finite Element Method: Solving Problems by Hand, Step by Step” oleh Ahmad Razin Zainal Abidin, Yip Bao Fang dan Airil Yasreen Mohd Yassin, dipaparkan di sini dengan izin pengarang untuk pelajar SEAA 4243. Semuanya kekal karya pengarang dan tidak tertakluk kepada lesen terbuka di bawah.'],
    'foot.store': ['Nothing you type leaves this browser: ticks and answers are stored here only. Mathematics is typeset with KaTeX (MIT).', 'Tiada apa yang anda taip keluar dari pelayar ini: tanda dan jawapan disimpan di sini sahaja. Matematik diset huruf dengan KaTeX (MIT).'],
    'foot.copy': ['© 2026 Ahmad Razin Zainal Abidin, co-authors and Universiti Teknologi Malaysia (Faculty of Civil Engineering). The page design and its code: MIT. See the ', '© 2026 Ahmad Razin Zainal Abidin, pengarang bersama dan Universiti Teknologi Malaysia (Fakulti Kejuruteraan Awam). Reka bentuk halaman dan kodnya: MIT. Lihat '],
    'foot.lic': ['licence', 'lesen'],
    'none': ['This part of the book is not on the page yet.', 'Bahagian buku ini belum ada di halaman.']
  };

  /* ---------- preferences (rz-settings-buttons) ---------- */
  var PREFS = 'seaa4243-prefs', STORE = 'seaa4243-byhand-v1', FONT_STEPS = [0.9, 1, 1.15, 1.3];
  function ld(k) { try { return JSON.parse(localStorage.getItem(k) || 'null') || {}; } catch (e) { return {}; } }
  function sv(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  var P = (function () { var p = ld(PREFS); return { lang: p.lang === 'en' || p.lang === 'ms' ? p.lang : 'ms', theme: p.theme === 'light' || p.theme === 'dark' ? p.theme : '', font: +p.font || 1 }; })();
  function savePrefs() { var p = ld(PREFS); p.lang = P.lang; p.theme = P.theme; p.font = P.font; sv(PREFS, p); }
  function t(k, o) { var e = S[k]; var s = e ? e[P.lang === 'ms' ? 1 : 0] : k; if (o) for (var x in o) s = s.split('{' + x + '}').join(o[x]); return s; }
  function isDark() { return P.theme ? P.theme === 'dark' : !!(window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches); }
  function fontStep(f) { var k = 0; FONT_STEPS.forEach(function (v, i) { if (Math.abs(v - f) < Math.abs(FONT_STEPS[k] - f)) k = i; }); return k; }
  function nextFont(f, dir) {
    if (dir > 0) { var up = FONT_STEPS.filter(function (v) { return v > f + 1e-6; })[0]; return up !== undefined ? up : FONT_STEPS[0]; }
    var dn = FONT_STEPS.filter(function (v) { return v < f - 1e-6; }).pop(); return dn !== undefined ? dn : FONT_STEPS[FONT_STEPS.length - 1];
  }
  var SUN = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>';
  function applyPrefs() {
    H.setAttribute('data-lang', P.lang); H.lang = P.lang === 'ms' ? 'ms' : 'en';
    if (P.theme) H.setAttribute('data-theme', P.theme); else H.removeAttribute('data-theme');
    H.style.setProperty('--font-scale', String(P.font));
    var tb = $('#btn-theme'); if (tb) { tb.innerHTML = isDark() ? SUN : MOON; tb.title = t(isDark() ? 'pref.theme.light' : 'pref.theme.dark'); tb.setAttribute('aria-label', tb.title); }
    var lb = $('#btn-lang'); if (lb) { lb.textContent = P.lang === 'ms' ? 'EN' : 'BM'; lb.title = t('pref.lang'); lb.setAttribute('aria-label', P.lang === 'ms' ? 'Language: English' : 'Bahasa: Melayu'); }
    var fb = $('#btn-font'); if (fb) { var k = fontStep(P.font); $$('.lvl i', fb).forEach(function (d, i) { d.classList.toggle('on', i <= k); });
      fb.title = t('pref.font.tip', { pct: Math.round(P.font * 100), next: Math.round(nextFont(P.font, 1) * 100) }); fb.setAttribute('aria-label', fb.title); }
    var ib = $('#btn-info'); if (ib) { ib.title = t('pref.info'); ib.setAttribute('aria-label', ib.title); }
    $$('[data-t]').forEach(function (e) { e.textContent = t(e.getAttribute('data-t')); });
    $$('[data-t-title]').forEach(function (e) { var s = t(e.getAttribute('data-t-title')); e.title = s; e.setAttribute('aria-label', s); });
  }

  /* ---------- progress ---------- */
  var PR = (function () { var p = ld(STORE); return { ex: p.ex || {}, sq: p.sq || {}, pp: p.pp || {}, mode: p.mode === 'try' ? 'try' : 'read', view: p.view === 'compact' ? 'compact' : 'detailed', last: p.last || '' }; })();
  function savePR() { sv(STORE, PR); }
  function exS(id) { return PR.ex[id] || (PR.ex[id] = { done: false, open: {}, ask: {} }); }
  function ppS(id) { return PR.pp[id] || (PR.pp[id] = { done: false, ask: {} }); }

  /* ---------- the book as lists ---------- */
  var CH = B.chapters, EX = [], SQ = [], PP = [], byId = {};
  CH.forEach(function (c) {
    (c.examples || []).forEach(function (e) { e.chT = c.title; EX.push(e); byId[e.id] = e; });
    ((c.short && c.short.items) || []).forEach(function (q) { SQ.push(q); byId[q.id] = q; });
    ((c.practice && c.practice.items) || []).forEach(function (q) { PP.push(q); byId[q.id] = q; });
  });
  function chOf(n) { for (var i = 0; i < CH.length; i++) if (CH[i].n === n) return CH[i]; return null; }
  function doneOf(it) { return it.kind === 'example' ? !!(PR.ex[it.id] && PR.ex[it.id].done) : it.kind === 'short' ? PR.sq[it.id] === 'ok' : !!(PR.pp[it.id] && PR.pp[it.id].done); }
  function chCount(c) { var a = 0, b = 0; [c.examples || [], (c.short && c.short.items) || [], (c.practice && c.practice.items) || []].forEach(function (L) { L.forEach(function (x) { b++; if (doneOf(x)) a++; }); }); return [a, b]; }
  var TYPE_OF = {};   // item id -> [type index]
  var TYPES = []; (B.types || []).forEach(function (g) { g.items.forEach(function (it) { var k = TYPES.length; TYPES.push({ group: g.group, type: it.plain, ids: it.ids }); it.ids.forEach(function (id) { (TYPE_OF[id] = TYPE_OF[id] || []).push(k); }); }); });

  /* ---------- mathematics and figures ---------- */
  var MACROS = B.macros || {}, figN = 0;
  function figSvg(num, cls) {
    var f = B.figs[num]; if (!f) return '';
    var pre = 'f' + num.replace('.', '_') + '_', svg = f.svg.split(pre).join('k' + (++figN) + '_');
    return svg.replace('<svg ', '<svg class="' + (cls || '') + '" role="img" aria-label="' + esc(figName(num)) + '" ');
  }
  /* The figure of a question. Many questions of the book build on an earlier one ("the bar of Example 1.2", "the element of Example 9.2
     (Figure 9.3)") and print no figure of their own. So that nobody has to leave the question to see what it is about, such a question shows
     the figure again under its statement: the figures the statement cites, else the figure of the example or problem it refers to first.
     It is the book's figure with the book's caption, and a line says where it comes from. */
  function stmtOf(it) { return it.rows ? it.problem || '' : it.html || it.q || ''; }
  function figsIn(html, attr) { var o = [], re = new RegExp(attr + '="([^"]+)"', 'g'), m; while ((m = re.exec(html))) if (B.figs[m[1]] && o.indexOf(m[1]) < 0) o.push(m[1]); return o; }
  function stmtFigs(it, depth) {   // {own: figures the statement prints, again: figures to show again}
    var html = stmtOf(it), own = figsIn(html, 'data-fig'); if (own.length) return { own: own, again: [] };
    var again = figsIn(html, 'data-figref'), m = /href="#((?:ex|pp)-\d+-\d+)"/.exec(html), ref = m && byId[m[1]];
    if (!again.length && ref && ref !== it && (depth || 0) < 4) { var r = stmtFigs(ref, (depth || 0) + 1); again = r.own.concat(r.again); }
    return { own: [], again: again };
  }
  var FIGSRC = null;
  function figSrc(num) {   // where the book prints the figure: an example, a practice problem or the text of a chapter
    if (!FIGSRC) {
      FIGSRC = {};
      EX.forEach(function (e) { e.figs.forEach(function (n) { if (!FIGSRC[n]) FIGSRC[n] = '<a class="xr" href="#' + e.id + '">Example ' + e.num + '</a>'; }); });
      PP.forEach(function (q) { figsIn(q.html || '', 'data-fig').forEach(function (n) { if (!FIGSRC[n]) FIGSRC[n] = '<a class="xr" href="#' + q.id + '">Practice Problem ' + q.num + '</a>'; }); });
    }
    return FIGSRC[num] || '<a class="xr" href="#ch-' + num.split('.')[0] + '">' + esc(t('ch')) + ' ' + num.split('.')[0] + '</a>';
  }
  function againHtml(it) { return stmtFigs(it).again.map(function (n) { return '<figure class="fig again" data-fig="' + n + '"></figure>'; }).join(''); }
  /* the figure to pin beside a solution: the one of its statement (its own or the one shown again), else the first numbered figure of its steps */
  function problemFig(ex) {
    var f = stmtFigs(ex), all = f.own.concat(f.again, ex.figs), i;
    for (i = 0; i < all.length; i++) if (!isSketch(all[i]) && B.figs[all[i]]) return all[i];
    return '';
  }
  function isSketch(num) { return /^S/.test(num); }   // a drawing of the book without a figure number
  function figName(num) { return isSketch(num) ? t('fig.sketch') : t('fig') + ' ' + num; }
  function figCap(num) { var f = B.figs[num]; return (isSketch(num) ? '' : '<b>' + t('fig') + ' ' + num + '</b>&ensp;') + (f ? f.caption : ''); }

  /* ---------- calculations set downwards ----------
     The book runs a calculation on inside the line of a paragraph. On the sheet every sentence of a calculation takes a line of its own.
     A chain a = b = c is cut into pieces "= b", "= c" that the browser sets side by side while they fit and under one another, in line
     with the first "=", when they do not: the same rule gives short lines on a phone and fuller ones on a wide screen. A display of the
     book that is a chain or an aligned block is set the same way, so that it never runs out of a narrow screen. Only line breaks are
     added: no word and no symbol changes. */
  var CHAIN = { '=': 1, '\\approx': 1, '\\simeq': 1, '\\equiv': 1 }, ARROW = { '\\Rightarrow': 1, '\\Longrightarrow': 1, '\\implies': 1, '\\Leftrightarrow': 1 }, QUAD = { '\\quad': 1, '\\qquad': 1 };
  function texTok(tex, i) { return /^\\(?:[a-zA-Z]+|[\s\S])?/.exec(tex.slice(i))[0]; }
  function scanTex(tex) {   // the relations, arrows and wide spaces at the top level of a formula; null if it is set in rows already or its brackets do not balance
    var out = [], d = 0, i = 0, m, c;
    while (i < tex.length) {
      c = tex.charAt(i);
      if (c === '\\') {
        m = texTok(tex, i);
        if (m === '\\begin' || m === '\\{') d++; else if (m === '\\end' || m === '\\}') d--;
        else if (d === 0) { if (m === '\\\\' || m === '\\tag') return null; if (CHAIN[m] || ARROW[m] || QUAD[m]) out.push({ i: i, n: m.length, k: CHAIN[m] ? 'rel' : ARROW[m] ? 'arrow' : 'quad' }); }
        if (d < 0) return null; i += m.length; continue;
      }
      if (c === '{' || c === '(' || c === '[') d++; else if (c === '}' || c === ')' || c === ']') d--;
      else if (d === 0) { if (c === '=') out.push({ i: i, n: 1, k: 'rel' }); else if (c === '&') return null; }
      if (d < 0) return null; i++;
    }
    return d === 0 ? out : null;
  }
  function topSplit(tex, rows) {   // an aligned block cut into its rows (at \\) or a row into its cells (at &), at the top level only
    var out = [], d = 0, i = 0, a = 0, m, c, sp;
    while (i < tex.length) {
      c = tex.charAt(i);
      if (c === '\\') {
        m = texTok(tex, i);
        if (m === '\\begin' || m === '\\{') d++; else if (m === '\\end' || m === '\\}') d--;
        else if (m === '\\\\' && d === 0 && rows) { out.push(tex.slice(a, i)); i += 2; sp = /^\s*\[[^\]]*\]/.exec(tex.slice(i)); if (sp) i += sp[0].length; a = i; continue; }
        i += m.length; continue;
      }
      if (c === '{' || c === '(' || c === '[') d++; else if (c === '}' || c === ')' || c === ']') d--;
      else if (c === '&' && d === 0 && !rows) { out.push(tex.slice(a, i)); a = i + 1; }
      i++;
    }
    out.push(tex.slice(a)); return out;
  }
  function texSegs(tex) {   // the formula cut at its arrows and wide spaces: [{pre, body, rels: [offsets in body]}]
    var marks = scanTex(tex); if (!marks) return null;
    var segs = [], a = 0, pre = '';
    function push(e) { var body = tex.slice(a, e), rels = []; if (!body.trim()) return; marks.forEach(function (k) { if (k.k === 'rel' && k.i >= a && k.i < e) rels.push(k.i - a); }); segs.push({ pre: pre, body: body, rels: rels }); pre = ''; }
    marks.forEach(function (k) { if (k.k === 'rel') return; push(k.i); a = k.i + k.n; if (k.k === 'arrow') pre = tex.substr(k.i, k.n) + '\\ '; });
    push(tex.length); if (pre && segs.length) segs[segs.length - 1].body += ' ' + pre.replace(/\\ $/, '');
    return segs;
  }
  function isEq(tex) { var m = scanTex(tex); return !!m && m.some(function (k) { return k.k === 'rel'; }); }
  function texOk(tex, pre) { try { window.katex.renderToString((pre || '') + tex, { displayMode: false, throwOnError: true, strict: 'ignore', macros: MACROS, trust: false }); return true; } catch (e) { return false; } }
  function whole(tex, pre) { return scanTex(tex) !== null && texOk(tex, pre); }
  function chunks(g, from, out) { for (var j = from; j < g.rels.length; j++) out.push('{}' + g.body.slice(g.rels[j], j + 1 < g.rels.length ? g.rels[j + 1] : g.body.length)); }
  function upto2(g) { return g.body.slice(0, g.rels.length > 1 ? g.rels[1] : g.body.length); }
  function clean(a) { return a.map(bare).filter(Boolean); }
  /* a formula of the running text as its left side and its pieces: "a = b = c" gives {lhs: 'a', pcs: ['{}= b', '{}= c']}; null when it has no relation */
  function texPieces(tex, pre) {
    var segs = texSegs(tex); if (!segs || !segs.length || !segs[0].rels.length) return null;
    var lhs = '', pcs = [];
    segs.forEach(function (g, s) {
      if (!g.rels.length) { pcs.push(g.pre + g.body); return; }
      if (s === 0) { lhs = bare(g.body.slice(0, g.rels[0])); chunks(g, 0, pcs); } else { pcs.push(g.pre + upto2(g)); chunks(g, 1, pcs); }
    });
    pcs = clean(pcs);
    if ((lhs && !texOk(lhs, pre)) || !pcs.length || pcs.some(function (x) { return !texOk(x, pre); })) return null;
    return { lhs: lhs, pcs: pcs };
  }
  function rhsPieces(tex) {   // the right-hand cell of an aligned row, "= b = c" or "\Rightarrow c = d", as pieces
    var segs = texSegs(tex), pcs = []; if (!segs) return [tex.trim()];
    segs.forEach(function (g, s) {
      if (!g.rels.length) { pcs.push(g.pre + g.body); return; }
      if (s === 0 && !g.body.slice(0, g.rels[0]).trim()) chunks(g, 0, pcs); else { pcs.push(g.pre + upto2(g)); chunks(g, 1, pcs); }
    });
    return clean(pcs);
  }
  /* a display as rows {lhs, pcs} or {full}: a line "a = b = c, \quad d = e" gives one row for each formula; an aligned or gathered block
     of the book gives its own rows, each pair of cells "left & = right" one row. null when a part of it is not a whole formula. */
  function bare(x) { return x.replace(/^(?:\s+|\\qquad(?![a-zA-Z])|\\quad(?![a-zA-Z])|\\ )+/, '').replace(/(?:\s+|\\qquad|\\quad|\\ )+$/, ''); }
  function lineRows(tex, rows) {
    var segs = texSegs(tex), cur = null; if (!segs) return false;
    segs.forEach(function (g) {
      if (!g.rels.length) { var x = bare(g.pre + g.body); if (!x) return; if (cur && cur.pcs) cur.pcs.push(x); else { cur = { full: x }; rows.push(cur); } return; }
      if (cur && cur.pcs && g.pre) { cur.pcs.push(g.pre + upto2(g)); chunks(g, 1, cur.pcs); return; }
      cur = { lhs: bare(g.pre + g.body.slice(0, g.rels[0])), pcs: [] }; chunks(g, 0, cur.pcs); rows.push(cur);
    });
    return true;
  }
  function displayRows(tex) {
    var m = /^\s*\\begin\{(aligned|gathered)\}([\s\S]*)\\end\{\1\}\s*([.,;:]?)\s*$/.exec(tex), rows = [], ok = true, D2 = '\\displaystyle ';
    if (m) {
      topSplit(m[2], true).forEach(function (r) {
        if (!r.trim() || !ok) return; var c = m[1] === 'aligned' ? topSplit(r, false) : [r], k, a, b, last;
        if (c.length === 1) { ok = lineRows(c[0], rows); return; }
        for (k = 0; k < c.length; k += 2) {
          a = bare(c[k]); b = k + 1 < c.length ? bare(c[k + 1]) : ''; last = rows[rows.length - 1];
          if (!a && !b) continue;
          if (!b) { rows.push({ full: a }); continue; }
          if (!a) { if (!isEq(b) && last && last.pcs && k) last.pcs[last.pcs.length - 1] += '\\quad ' + b; else if (/^(?:\{\}\s*)?(?:=|\\approx|\\simeq)/.test(b) && last && last.pcs) rhsPieces(b).forEach(function (x) { last.pcs.push(x); }); else ok = lineRows(b, rows) && ok; continue; }
          rows.push({ lhs: a, pcs: rhsPieces(b) });
        }
      });
      if (ok && m[3] && rows.length) { var z = rows[rows.length - 1]; if (z.full !== undefined) z.full += m[3]; else z.pcs[z.pcs.length - 1] += m[3]; }
    } else ok = lineRows(tex, rows);
    if (!ok || !rows.length) return null;
    var n = -1;
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (r.full === undefined) { r.pcs = clean(r.pcs); if (!r.pcs.length) { if (!r.lhs) return null; r.full = r.lhs; } }
      if (r.full !== undefined ? !whole(r.full, D2) : (r.lhs && !whole(r.lhs, D2)) || r.pcs.some(function (x) { return !whole(x, D2); })) return null;
      n += r.full !== undefined ? 1 : r.pcs.length;
    }
    rows.al = !!m; rows.n = n;   // n: the places where the display can be cut
    return rows;
  }
  function mk(tag, cls) { var e = D.createElement(tag); if (cls) e.className = cls; return e; }
  function im(tex, pre) { var e = D.createElement('i-m'); e.textContent = (pre || '') + tex; return e; }
  function piece(tex, pre) { var p = mk('span', 'pc'); p.appendChild(im(tex, pre)); return p; }
  function addPieces(box, pcs, pre) { var last = null; pcs.forEach(function (x) { last = piece(x, pre); box.appendChild(last); }); return last; }
  function displayBlock(el) {   // beside the display of the book, the same display as rows that can wrap; layoutEq shows one of the two
    var rows = displayRows(el.textContent), D2 = '\\displaystyle '; if (!rows) return;
    var sw = mk('div', 'eqsw' + (rows.al ? ' al' : '') + (/\\begin\{(?:[bBpvV]?matrix|array|cases)\}/.test(el.textContent) ? ' mx' : '')), b = mk('div', 'eqb' + (rows.al ? ' al' : '')); sw.setAttribute('data-n', rows.n);
    rows.forEach(function (r) {
      if (r.full !== undefined) { var f = mk('span', 'ef'); f.appendChild(im(r.full, D2)); b.appendChild(f); return; }
      var l = mk('span', 'el'), rh = mk('span', 'er'); if (r.lhs) l.appendChild(im(r.lhs, D2));
      addPieces(rh, r.pcs, D2);
      b.appendChild(l); b.appendChild(rh);
    });
    el.parentNode.replaceChild(sw, el); sw.appendChild(el); sw.appendChild(b);
  }
  var ABBR = /(?:\b(?:Eqs?|Figs?|No|vs|cf|Sec|approx|e\.g|i\.e)|\([A-Za-z0-9])$/;
  function sentences(text) {   // a text cut after the full stops (and check marks) that end a sentence: ['…. ', '…']
    var out = [], a = 0, re = /([.!?]|\u2713)\s+/g, m;
    while ((m = re.exec(text))) {
      var e = m.index + m[0].length, nx = text.charAt(e);
      if (m[1] !== '\u2713') { if (nx && !/[A-Z(\[\u201c"]/.test(nx)) continue; if (ABBR.test(text.slice(a, m.index))) continue; }
      out.push(text.slice(a, e)); a = e;
    }
    if (a < text.length) out.push(text.slice(a));
    return out;
  }
  var JOIN = /^([\s\S]*?)(\s*)\b((?:and|so|then|hence|or|thus|giving|while|where|but|with|i\.e\.)\s*)$/;
  function eqRow(items) {   // one line of a calculation: what stands before the first "=" on the left, the pieces "= …" to its right
    var k = -1, lead = 0, maths = 0, tail = 0, i, it;
    for (i = 0; i < items.length; i++) {
      it = items[i];
      if (k < 0) { if (it.pz) k = i; else if (it.t !== undefined) lead += it.t.length; else if (it.el) lead += it.el.textContent.length; else maths++; }
      else if (it.t !== undefined) tail += it.t.length; else if (it.el) tail += it.el.textContent.length; else tail += 6;
    }
    var grid = k >= 0 && lead <= 30 && maths <= 1 && tail <= 30, row = mk('span', 'cl eqn ' + (grid ? 'g' : 'flow')), lh = grid ? mk('span', 'lh') : row, rh = grid ? mk('span', 'rh') : row;
    if (grid) { row.appendChild(lh); row.appendChild(rh); }
    var last = null;   // in a grid row, what follows a piece (a unit, a comma, a few words) stays with that piece
    items.forEach(function (it, n) {
      var box = grid && n < k ? lh : grid && last ? last : rh;
      if (it.t !== undefined) { box.appendChild(D.createTextNode(it.t)); return; }
      if (it.el) { box.appendChild(it.el); return; }
      if (!it.pz) { box.appendChild(it.m); return; }
      var pcs = it.pz.pcs.slice();
      if (it.pz.lhs) { if (grid && n === k) lh.appendChild(im(it.pz.lhs)); else pcs[0] = it.pz.lhs + ' ' + pcs[0].replace(/^\{\}/, ''); }
      if (grid && last && last.lastChild.nodeType === 3 && /\s$/.test(last.lastChild.nodeValue)) rh.appendChild(D.createTextNode(' '));   // a space at the end of a piece would be lost
      last = addPieces(rh, pcs);
    });
    return row;
  }
  function stackPara(P) {
    var kids = [].slice.call(P.childNodes), i, sents = [[]], last = sents[0];
    for (i = 0; i < kids.length; i++) if (kids[i].nodeType === 1 && !/^(I-M|B|I|EM|STRONG|A|SPAN|SUB|SUP|CODE|BR)$/.test(kids[i].tagName)) return;
    function eos() { if (last.length) { last = []; sents.push(last); } }
    kids.forEach(function (n) {
      if (n.nodeType === 3) { var ps = sentences(n.nodeValue); ps.forEach(function (x, j) { last.push({ t: x }); if (j < ps.length - 1 || /(?:[.!?]|\u2713)\s+$/.test(x) && !ABBR.test(x.replace(/[.!?]\s+$/, ''))) eos(); }); }
      else if (n.tagName === 'I-M') last.push({ m: n, tex: n.textContent });
      else if (n.tagName === 'BR') eos();
      else last.push({ el: n });
    });
    if (!last.length) sents.pop();
    var any = false;
    sents.forEach(function (sn) {
      var math = 0, text = 0, big = 0, chain = false, lead = false;
      sn.forEach(function (k, j) {
        if (k.t !== undefined) text += k.t.length; else if (k.el) text += k.el.textContent.length;
        else { math += k.tex.length; k.eq = isEq(k.tex); k.pz = k.eq ? texPieces(k.tex) : null; k.lead = /^\s*(?:\{\}\s*)?(?:=|\\approx|\\simeq)/.test(k.tex); if (k.eq && k.tex.length >= 16) big++; if (k.pz && k.pz.pcs.length > 1 && k.tex.length >= 30) chain = true; if (k.lead && j) lead = true; }
      });
      sn.calc = chain || lead || big >= 2 || (big === 1 && math >= 0.6 * text);
      if (sn.calc) any = true;
    });
    if (!any) return;
    var rows = [], cur = null, items = null;
    function flush() { if (items && items.length) rows.push(eqRow(items)); items = null; }
    sents.forEach(function (sn) {
      if (!sn.calc) { flush(); if (!cur) { cur = mk('span', 'cl prose'); rows.push(cur); } sn.forEach(function (k) { cur.appendChild(k.t !== undefined ? D.createTextNode(k.t) : k.m || k.el); }); return; }
      flush(); cur = null; items = []; var prev = null, gap = null, gaps = 0;
      sn.forEach(function (k) {
        if (k.t !== undefined) { gap = { t: k.t }; gaps++; items.push(gap); return; }
        if (k.el) { gaps += 2; items.push(k); return; }
        if (k.eq && !k.lead && prev && gaps === 1 && gap.t.length <= 22 && (prev.tex.length >= 16 || k.tex.length >= 16)) {
          var g = gap.t, c = Math.max(g.lastIndexOf(','), g.lastIndexOf(';'), g.lastIndexOf(':')), m = c < 0 ? JOIN.exec(g) : null, a = c >= 0 ? g.slice(0, c + 1) : m ? m[1] : null, b = c >= 0 ? g.slice(c + 1).replace(/^\s+/, '') : m ? m[3] : '';
          if (a !== null) { gap.t = a; flush(); items = []; if (b) items.push({ t: b }); }
        }
        items.push(k);
        if (k.eq) { prev = k; gaps = 0; gap = null; } else gaps += 2;
      });
      flush();
    });
    while (P.firstChild) P.removeChild(P.firstChild);   // what is left are the pieces that were set again in the rows
    rows.forEach(function (r) { P.appendChild(r); }); P.classList.add('stk');
  }
  function stackAll(root) {
    $$('#sheet .calc .body, .ppans', root).forEach(function (box) {
      $$('p, li', box).forEach(function (P) { if (!P.closest('.ans, .note, table, .row-plan') && !P.classList.contains('stk')) stackPara(P); });
      $$('d-m:not([data-k])', box).forEach(function (el) { if (!el.closest('.note, table')) displayBlock(el); });
    });
  }
  /* the measuring pass, after the mathematics is typeset and again when the width, the fonts or the text size change.
     A chain stays on one line when the whole line is short (24 em, and it fits); otherwise each "= …" takes a line, under one another.
     A block of the book keeps its rows whole while every row fits the column. What stands before the "=" goes on a line of its own when it
     would take more than half the width (a phone). Whatever is still too wide is set smaller, down to 72%, and scrolls sideways below that. */
  function layoutEq(root) {
    var em = parseFloat(getComputedStyle(view).fontSize) || 14;
    $$('.cl.eqn.g', root).forEach(function (row) {
      var W = row.clientWidth; if (!W) return;
      var lh = row.firstChild, rh = row.lastChild, pcs = $$('.pc', rh);
      row.classList.remove('brk'); rh.classList.add('one');
      var rg = D.createRange(); rg.selectNodeContents(rh); var lw = lh.getBoundingClientRect().width, rw = rg.getBoundingClientRect().width, big = 0;
      if (lw + rw <= W + 1 && (pcs.length < 2 || lw + rw <= 24 * em)) return;   // the whole line is short: it stays one line
      pcs.forEach(function (x) { big = Math.max(big, x.getBoundingClientRect().width); });
      rh.classList.remove('one');
      if (lw > 0.5 * W || (big > W - lw && lw > 3.2 * em)) row.classList.add('brk');
    });
    $$('.eqsw', root).forEach(function (sw) {   // the display as the book sets it while it fits (and, for a chain, while it is short)
      sw.classList.remove('alt'); var W = sw.clientWidth, dm = sw.firstChild, kh = dm.querySelector('.katex-html'); if (!W || !kh) return;
      var rg = D.createRange(); rg.selectNodeContents(kh); var nat = rg.getBoundingClientRect().width;
      if (nat * (sw.classList.contains('mx') ? 0.72 : 1) > W + 1 || (!sw.classList.contains('al') && +sw.getAttribute('data-n') >= 1 && nat > 26 * em)) sw.classList.add('alt');
    });
    $$('.eqsw.alt > .eqb', root).forEach(function (b) {
      var W = b.clientWidth; if (!W) return;
      b.classList.remove('col', 'brk');
      if (b.scrollWidth <= (b.classList.contains('al') ? W : Math.min(W, 26 * em)) + 1) return;
      var l = 0, big = 0; $$('.el', b).forEach(function (x) { l = Math.max(l, x.getBoundingClientRect().width); }); $$('.pc', b).forEach(function (x) { big = Math.max(big, x.getBoundingClientRect().width); });
      b.classList.add('col');
      if (l > 0.42 * W || (big > W - l && l > 3.2 * em)) b.classList.add('brk');
    });
  }
  function fitMath(root) {
    layoutEq(root || view);
    $$('d-m, .eqb, .cl.eqn', root || view).forEach(function (el) {
      if (!el.clientWidth) return;
      el.style.fontSize = ''; el.classList.remove('wide');
      if (el.scrollWidth > el.clientWidth + 1) el.style.fontSize = Math.max(72, Math.floor(el.clientWidth / el.scrollWidth * 98)) + '%';
      var w = el.scrollWidth > el.clientWidth + 2; el.classList.toggle('wide', w); if (w) el.tabIndex = 0; else el.removeAttribute('tabindex');
    });
  }
  function typeset(root) {
    $$('i-m:not([data-k]),d-m:not([data-k])', root).forEach(function (el) {
      var tex = el.textContent; el.setAttribute('data-k', '1');
      try { window.katex.render(tex, el, { displayMode: el.tagName === 'D-M', throwOnError: false, strict: 'ignore', macros: MACROS, trust: false }); } catch (e) { el.textContent = tex; el.classList.add('katex-error'); }
    });
    markWide(root);
    $$('figure.fig[data-fig]:not([data-k])', root).forEach(function (fg) {
      var num = fg.getAttribute('data-fig'), f = B.figs[num]; fg.setAttribute('data-k', '1');
      if (!f) { fg.innerHTML = '<figcaption>[' + t('fig') + ' ' + num + ']</figcaption>'; return; }
      fg.innerHTML = '<button type="button" class="fsvg" data-zoom="' + num + '" title="' + esc(t('fig.zoom', { n: figName(num) })) + '" style="width:' + Math.round(f.w * 1.6) + 'px">' + figSvg(num, 'bookfig') + '</button><figcaption>' + figCap(num) + (fg.classList.contains('again') ? '<span class="again-note">' + t('fig.again', { src: figSrc(num) }) + '</span>' : '') + '</figcaption>';
      typeset(fg);
    });
  }
  function markWide(root) { fitMath(root); }
  function zoom(num) {
    var f = B.figs[num]; if (!f) return; var d = $('#lightbox');
    $('#lb-title').textContent = figName(num);
    $('.lb-body', d).innerHTML = '<figure style="margin:0">' + figSvg(num, 'bookfig') + '<figcaption>' + figCap(num) + '</figcaption></figure>';
    typeset(d); if (!d.open) d.showModal();
  }

  /* ---------- small builders ---------- */
  var ICON = {
    print: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 9V4h10v5"/><rect x="4" y="9" width="16" height="8" rx="1.5"/><path d="M7 14h10v6H7z"/></svg>',
    book: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4.5h10.5a3 3 0 0 1 3 3V20H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10.5"/><path d="M9 8.5h6"/></svg>',
    prev: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m14.5 6-6 6 6 6"/></svg>', next: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9.5 6 6 6-6 6"/></svg>'
  };
  function seg(label, name, opts, cur) {
    return '<div class="seg" role="group" aria-label="' + esc(label) + '">' + opts.map(function (o) { return '<button type="button" data-seg="' + name + '" data-v="' + o[0] + '" aria-pressed="' + (o[0] === cur) + '">' + esc(o[1]) + '</button>'; }).join('') + '</div>';
  }
  function askHtml(a, key, st) {
    var s = st && st[key] ? st[key] : null;
    return '<div class="ask' + (s && s.ok === true ? ' ok' : s && s.ok === false ? ' no' : '') + '" data-ask="' + key + '"><label class="al" for="a-' + key + '">' + a.label + ' =</label><input id="a-' + key + '" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" value="' + esc(s ? s.v : '') + '" aria-label="' + esc(t('try.yours')) + '"><span class="au">' + (a.unit || '') + '</span><span class="fb" aria-live="polite">' + (s && s.ok === true ? '✓ ' + esc(t('fb.ok')) : '') + '</span></div>';
  }
  function num(s) {
    s = String(s).trim().replace(/[\u2212\u2013]/g, '-').replace(/\s+/g, '').replace(/(\d),(\d{3})(?!\d)/g, '$1$2').replace(',', '.').replace(/[x×*]10\^?\(?(-?\d+)\)?/i, 'e$1');
    if (/^[-+]?\d+\/\d+$/.test(s)) { var q = s.split('/'); return +q[0] / +q[1]; }
    if (!/^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s)) return NaN;
    return parseFloat(s);
  }
  // compare a typed value with the book's: {ok, msg}
  function judge(raw, a) {
    var v = num(raw); if (isNaN(v)) return { ok: null, msg: t('fb.nan') };
    var x = a.value, tol = a.tol || 0.01, near = function (p, q, r) { return q === 0 ? Math.abs(p) <= 1e-9 : Math.abs(p - q) <= r * Math.abs(q) + 1e-12; };
    // a value typed with fewer digits than the book shows is accepted when it is the book's value rounded
    var dec = (String(raw).split(/[.,]/)[1] || '').replace(/e.*$/i, '').length, rounded = Math.abs(v - x) <= 0.5 * Math.pow(10, -dec) + 1e-12 && dec >= 1 && Math.abs(x) >= Math.pow(10, -dec);
    if (near(v, x, tol) || (rounded && near(v, x, 0.05))) return { ok: true, msg: '✓ ' + t('fb.ok') };
    if (x !== 0 && near(-v, x, tol)) return { ok: false, msg: t('fb.sign') };
    if (x !== 0 && v !== 0) { var r = Math.log10(Math.abs(v / x)), k = Math.round(r); if (k !== 0 && Math.abs(r - k) < 0.005 && v * x > 0) return { ok: false, msg: t('fb.units') }; }
    if (near(v, x, 5 * tol)) return { ok: false, msg: t('fb.close') };
    return { ok: false, msg: '✗ ' + t('fb.no') };
  }
  function checkAsks(scope, asks, st) {
    var okN = 0;
    $$('.ask', scope).forEach(function (el) {
      var key = el.getAttribute('data-ask'), a = asks[key], inp = $('input', el), fb = $('.fb', el); if (!a) return;
      if (!inp.value.trim()) { el.classList.remove('ok', 'no'); fb.textContent = ''; delete st[key]; return; }
      var j = judge(inp.value, a); st[key] = { v: inp.value, ok: j.ok };
      el.classList.toggle('ok', j.ok === true); el.classList.toggle('no', j.ok === false); fb.textContent = j.msg; if (j.ok) okN++;
    });
    return okN;
  }
  function showBook(scope, asks) {   // after a reveal: the book's value beside every field not yet right
    $$('.ask', scope).forEach(function (el) { var a = asks[el.getAttribute('data-ask')]; if (!a || el.classList.contains('ok')) return; var fb = $('.fb', el); el.classList.add('shown'); fb.innerHTML = (fb.textContent ? esc(fb.textContent) + ' · ' : '') + esc(t('fb.book', { v: a.shown })) + (a.unit ? ' ' + a.unit : ''); typeset(fb); });
  }

  /* ---------- header: tabs ---------- */
  function renderNav(cur) {
    var h = '<a class="navtab" href="#home" aria-current="' + (cur === 'home') + '">' + esc(t('nav.home')) + '</a>';
    CH.forEach(function (c) { var k = chCount(c); h += '<a class="navtab" href="#ch-' + c.n + '" aria-current="' + (cur === 'ch' + c.n) + '" title="' + esc(t('ch') + ' ' + c.n + ' · ' + strip(c.title)) + '"><span class="n">' + c.n + '</span>' + c.title + (k[1] ? '<span class="pc">' + k[0] + '/' + k[1] + '</span>' : '') + '</a>'; });
    h += '<span class="navsep" aria-hidden="true"></span>';
    [['formulas', 'nav.formulas'], ['types', 'nav.types'], ['about', 'nav.about']].forEach(function (x) { h += '<a class="navtab" href="#' + x[0] + '" aria-current="' + (cur === x[0]) + '">' + esc(t(x[1])) + '</a>'; });
    var nb = $('#navbar'); nb.innerHTML = h; typeset(nb);
    var c = $('[aria-current="true"]', nb); if (c && c.scrollIntoView) { try { nb.scrollLeft = Math.max(0, c.offsetLeft - nb.clientWidth / 2 + c.offsetWidth / 2); } catch (e) {} }
  }
  function setToolbar(mod, title, controls) {
    $('#tb-mod').innerHTML = mod; $('#tb-title').innerHTML = title;
    $('#controls').innerHTML = (controls || '') + '<span class="tb-grp"><button type="button" class="tbtn" id="tb-formulas" title="' + esc(t('f.h')) + ' (F)">' + ICON.book + '<span>' + esc(t('tb.formulas')) + '</span></button><button type="button" class="tbtn" id="tb-print"' + (window.claude ? ' hidden' : '') + ' title="' + esc(t('tb.print')) + '" aria-label="' + esc(t('tb.print')) + '">' + ICON.print + '</button></span>';
    typeset($('#toolbar'));
  }

  /* ---------- left panel ---------- */
  var SECS = ['know', 'exam', 'ex', 'sq', 'pp', 'key'];
  function secHas(c, s) { return s === 'ex' ? (c.examples || []).length : s === 'sq' ? c.short && c.short.items.length : s === 'pp' ? c.practice && c.practice.items.length : !!c[s]; }
  function renderPanel(c, cur, ex) {
    var p = $('#panel'), lay = $('#layout');
    if (!c) { p.hidden = true; lay.classList.add('single'); p.innerHTML = ''; return; }
    p.hidden = false; lay.classList.remove('single');
    var h = '<button type="button" class="ptoggle" id="ptoggle" aria-expanded="false"><span>' + esc(t('ch')) + ' ' + c.n + ' · ' + c.title + '</span><span class="pt-k">' + esc(t('panel.contents')) + ' ▾</span></button><ul class="plist" id="pchap">';
    h += '<li><a href="#ch-' + c.n + '" aria-current="' + (cur === '') + '"><span class="c">' + c.n + '</span>' + esc(t('sec.intro')) + '</a></li>';
    SECS.forEach(function (s, i) {
      if (!secHas(c, s)) return;
      var cnt = '';
      if (s === 'sq' || s === 'pp') { var L = s === 'sq' ? c.short.items : c.practice.items, a = L.filter(doneOf).length; cnt = '<span class="tk">' + a + '/' + L.length + '</span>'; }
      h += '<li><a href="#ch-' + c.n + '-' + s + '" aria-current="' + (cur === s) + '"><span class="c">' + c.n + '.' + (i + 1) + '</span>' + esc(t('sec.' + s)) + cnt + '</a></li>';
      if (s === 'ex') c.examples.forEach(function (e) { h += '<li><a href="#' + e.id + '" aria-current="' + (ex && ex.id === e.id) + '" style="padding-left:22px"><span class="c">' + e.num + '</span><span>' + e.title + '</span>' + (doneOf(e) ? '<span class="tk" aria-label="done">✓</span>' : '') + '</a></li>'; });
    });
    h += '</ul>';
    if (ex) {
      var pf = problemFig(ex);
      if (pf) h += '<div class="pfigw"><h2>' + esc(t('panel.figure')) + ' · ' + esc(figName(pf)) + '</h2><button type="button" class="pfig" data-zoom="' + pf + '" title="' + esc(t('fig.zoom', { n: figName(pf) })) + '">' + figSvg(pf, 'bookfig') + '</button></div>';
      h += '<div class="psteps"><h2>' + esc(t('panel.steps')) + '</h2><ul class="plist" id="psteps"></ul><p class="pscore" id="pscore"></p></div>';
    }
    p.innerHTML = h; typeset(p);
  }

  /* ---------- views ---------- */
  var view = $('#view'), CUR = { name: '', ex: null };
  function page(html) { view.innerHTML = html; stackAll(view); typeset(view); }
  function article(c, sec) {
    var i = SECS.indexOf(sec);
    return '<div class="print-head">SEAA 4243 · FEM by Hand · ' + esc(t('ch')) + ' ' + c.n + '</div><section class="page"><h2><span class="n">' + c.n + '.' + (i + 1) + '</span>' + esc(t('sec.' + sec)) + '</h2><div class="article txt">' + c[sec] + '</div></section>';
  }
  function exCard(e) {
    var steps = e.rows.filter(function (r) { return r.type === 'step'; }).length;
    return '<a class="ovcard' + (doneOf(e) ? ' isdone' : '') + '" href="#' + e.id + '"><span class="oc-top"><span class="oc-code">' + esc(t('tag.ex')) + ' ' + e.num + '</span>' + (doneOf(e) ? '<span class="oc-tag ok">✓ ' + esc(t('ex.done')) + '</span>' : '') + '</span><span class="oc-title">' + e.title + '</span><span class="oc-blurb">' + esc(e.blurb || '') + '</span><span class="oc-tags">' + (e.exam ? '<span class="oc-tag">' + e.exam + '</span>' : '') + '<span class="oc-tag">' + esc(t('tag.steps', { n: steps })) + '</span></span></a>';
  }
  function qCard(q) {
    return '<a class="ovcard' + (doneOf(q) ? ' isdone' : '') + '" href="#' + q.id + '"><span class="oc-top"><span class="oc-code">' + (q.kind === 'short' ? esc(t('tag.sq')) + ' ' + q.ch + '(' + q.letter + ')' : esc(t('tag.pp')) + ' ' + q.num) + '</span>' + (doneOf(q) ? '<span class="oc-tag ok">✓</span>' : '') + '</span><span class="oc-title">' + (q.kind === 'short' ? q.q : q.title || esc(t('sec.pp'))) + '</span>' + (q.kind === 'practice' ? '<span class="oc-blurb">' + esc(q.blurb || '') + '</span>' : '') + '<span class="oc-tags"><span class="oc-tag ' + (q.kind === 'short' ? 'k-sq' : 'k-pp') + '">' + esc(t(q.kind === 'short' ? 'tag.sq' : 'tag.pp')) + '</span></span></a>';
  }
  function prevNext(a, b) {
    var lab = function (x) { return x.kind === 'example' ? 'Example ' + x.num + ' · ' + x.title : x.label; };
    return '<nav class="prevnext">' + (a ? '<a href="#' + a.id + '" rel="prev"><span class="k">← ' + esc(t('tb.prev')) + '</span><span>' + lab(a) + '</span></a>' : '<span></span>') + (b ? '<a class="nx" href="#' + b.id + '" rel="next"><span class="k">' + esc(t('tb.next')) + ' →</span><span>' + lab(b) + '</span></a>' : '') + '</nav>';
  }

  // ----- chapter pages -----
  function viewChapter(n, sec, focus) {
    var c = chOf(n); if (!c) return viewHome();
    CUR = { name: 'ch' + n, ex: null, ch: c, sec: sec };
    renderNav('ch' + n); renderPanel(c, sec, null);
    var mod = esc(t('ch')) + ' ' + c.n, title = c.title + (sec ? ' · ' + esc(t('sec.' + sec)) : '');
    if (sec && !secHas(c, sec)) { setToolbar(mod, title, ''); page('<section class="page"><p>' + esc(t('none')) + '</p></section>'); return; }
    var ctr = '';
    if (!sec) {
      var k = chCount(c), h = '<section class="page"><h2><span class="n">' + esc(t('ch')) + ' ' + c.n + '</span>' + c.title + '</h2>' + (c.intro ? '<div class="article txt">' + c.intro + '</div>' : '<p>' + esc(t('none')) + '</p>') + '</section><div class="tiles">';
      SECS.forEach(function (s, i) {
        if (!secHas(c, s)) return;
        var L = s === 'ex' ? c.examples : s === 'sq' ? c.short.items : s === 'pp' ? c.practice.items : null;
        h += '<a class="tile" href="#ch-' + c.n + '-' + s + '"><span class="k">' + c.n + '.' + (i + 1) + (L ? ' · ' + L.filter(doneOf).length + '/' + L.length : '') + '</span><b>' + esc(t('sec.' + s)) + '</b><span>' + esc(t('sec.' + s + '.d')) + '</span></a>';
      });
      h += '</div>';
      var pc = chOf(n - 1), nc = chOf(n + 1);
      h += prevNext(pc && { id: 'ch-' + pc.n, label: t('ch') + ' ' + pc.n + ' · ' + pc.title }, nc && { id: 'ch-' + nc.n, label: t('ch') + ' ' + nc.n + ' · ' + nc.title });
      setToolbar(mod, title, ''); page(h); return;
    }
    if (sec === 'know' || sec === 'exam' || sec === 'key') { setToolbar(mod, title, ''); page(c[sec] ? article(c, sec) + secNav(c, sec) : '<section class="page"><p>' + esc(t('none')) + '</p></section>'); return; }
    if (sec === 'ex') {
      setToolbar(mod, title, '');
      page('<section class="page"><h2><span class="n">' + c.n + '.3</span>' + esc(t('sec.ex')) + '</h2><p class="ov-count">' + esc(t('sec.ex.d')) + '</p><div class="ov-grid" style="margin-top:12px">' + c.examples.map(exCard).join('') + '</div></section>' + secNav(c, sec)); return;
    }
    if (sec === 'sq') {
      var items = c.short.items;
      ctr = '<button type="button" class="tbtn" id="sq-all" data-on="0">' + esc(t('sq.showall')) + '</button>';
      setToolbar(mod, title, ctr);
      page('<div class="print-head">SEAA 4243 · FEM by Hand · ' + esc(t('ch')) + ' ' + c.n + ' · Short questions</div><section class="page"><h2><span class="n">' + c.n + '.4</span>' + esc(t('sec.sq')) + '</h2>' + (c.short.intro ? '<div class="article txt">' + c.short.intro + '</div>' : '') + '<p class="ov-count">' + esc(t('sec.sq.d')) + '</p></section><div class="qlist">' + items.map(function (q) {
        var r = PR.sq[q.id] || '';
        return '<article class="qcard' + (r ? ' r-' + r : '') + '" id="' + q.id + '" data-sq="' + q.id + '"><h3><span class="c">(' + q.letter + ')</span><span class="q">' + q.q + '</span></h3>' + (againHtml(q) ? '<div class="txt">' + againHtml(q) + '</div>' : '') + '<textarea aria-label="' + esc(t('sq.ph')) + '" placeholder="' + esc(t('sq.ph')) + '"></textarea><div class="acts"><button type="button" class="btn sq-show">' + esc(t('sq.show')) + '</button></div><div class="model txt" hidden><span class="ml">' + esc(t('sq.model')) + '</span>' + q.a + '</div><div class="rate" hidden><span>' + esc(t('sq.rate')) + '</span>' + [['ok', 'sq.ok'], ['part', 'sq.part'], ['no', 'sq.no']].map(function (x) { return '<button type="button" class="btn quiet' + (r === x[0] ? ' on' : '') + '" data-rate="' + x[0] + '">' + esc(t(x[1])) + '</button>'; }).join('') + '</div></article>';
      }).join('') + '</div>' + secNav(c, sec));
      focusCard(focus); return;
    }
    if (sec === 'pp') {
      setToolbar(mod, title, '');
      page('<div class="print-head">SEAA 4243 · FEM by Hand · ' + esc(t('ch')) + ' ' + c.n + ' · Practice problems</div><section class="page"><h2><span class="n">' + c.n + '.5</span>' + esc(t('sec.pp')) + '</h2>' + (c.practice.intro ? '<div class="article txt">' + c.practice.intro + '</div>' : '') + '<p class="ov-count">' + esc(t('pp.hint', { t: 1 })) + '</p></section><div class="qlist">' + c.practice.items.map(function (q) {
        var st = ppS(q.id), n = q.asks.length;
        return '<article class="qcard' + (st.done ? ' r-ok' : '') + '" id="' + q.id + '" data-pp="' + q.id + '"><h3><span class="c">' + q.num + '</span><span class="q">' + (q.title || '') + '</span></h3><div class="txt">' + q.html + againHtml(q) + '</div>' + (n ? '<div class="asks">' + q.asks.map(function (a, k) { return askHtml(a, String(k), st.ask); }).join('') + '</div>' : '') + '<div class="acts">' + (n ? '<button type="button" class="btn pen pp-check">' + esc(t('pp.check')) + '</button>' : '') + '<button type="button" class="btn ghost pp-show">' + esc(t('pp.show')) + '</button><button type="button" class="btn quiet pp-done' + (st.done ? ' on' : '') + '">' + (st.done ? '✓ ' : '') + esc(t('pp.solved')) + '</button><span class="ppscore"></span></div><div class="ppans txt" hidden><b class="lab">' + esc(t('pp.answers')) + '</b> ' + q.answers + '</div></article>';
      }).join('') + '</div>' + secNav(c, sec));
      focusCard(focus); return;
    }
  }
  function secNav(c, sec) {
    var have = SECS.filter(function (s) { return secHas(c, s); }), i = have.indexOf(sec), lab = function (s) { return { id: 'ch-' + c.n + '-' + s, label: c.n + '.' + (SECS.indexOf(s) + 1) + ' ' + t('sec.' + s) }; };
    var a = i > 0 ? lab(have[i - 1]) : { id: 'ch-' + c.n, label: t('ch') + ' ' + c.n + ' · ' + strip(c.title) }, nc = chOf(c.n + 1);
    var b = i < have.length - 1 ? lab(have[i + 1]) : nc ? { id: 'ch-' + nc.n, label: t('ch') + ' ' + nc.n + ' · ' + strip(nc.title) } : null;
    return prevNext(a, b);
  }
  function focusCard(id) {
    if (!id) return; var el = D.getElementById(id); if (!el) return;
    setTimeout(function () { el.scrollIntoView({ block: 'start' }); el.classList.add('flash'); setTimeout(function () { el.classList.remove('flash'); }, 1600); }, 30);
  }

  // ----- a worked example on the calculation sheet -----
  function lockable(r) { return r.type === 'step' || r.type === 'interp' || r.type === 'other'; }
  /* the lecturer's own advice beside every step that solves a system of equations: not a note of the book, so it is marked as his */
  function calcTip(r) {
    var ttl = strip(r.title || '');
    if (r.type !== 'step' || !/\b(solve|solution)\b/i.test(ttl) || /\b(exact|corrected)\b/i.test(ttl)) return '';
    return '<aside class="note n-calc"><span class="nt">' + esc(t('tip.calc.k')) + '</span><b class="nh">' + esc(t('tip.calc.h')) + '</b> ' + esc(t('tip.calc.b')) + '</aside>';
  }
  function viewExample(id) {
    var e = byId[id]; if (!e) return viewHome();
    var c = chOf(e.ch), st = exS(id), i = EX.indexOf(e);
    CUR = { name: 'ch' + e.ch, ex: e, ch: c };
    PR.last = id; savePR();
    renderNav('ch' + e.ch); renderPanel(c, 'ex-item', e);
    setToolbar(esc(t('ch')) + ' ' + c.n + ' · ' + c.title, 'Example ' + e.num + ' · ' + e.title,
      seg(t('tb.mode'), 'mode', [['read', t('tb.read')], ['try', t('tb.try')]], PR.mode) + seg(t('tb.view'), 'view', [['detailed', t('tb.detailed')], ['compact', t('tb.compact')]], PR.view) +
      '<span class="tb-grp"><a class="tbtn" ' + (i > 0 ? 'href="#' + EX[i - 1].id + '"' : 'aria-disabled="true" disabled') + ' title="' + esc(t('tb.prev')) + '" aria-label="' + esc(t('tb.prev')) + '">' + ICON.prev + '</a><a class="tbtn" ' + (i < EX.length - 1 ? 'href="#' + EX[i + 1].id + '"' : 'aria-disabled="true" disabled') + ' title="' + esc(t('tb.next')) + '" aria-label="' + esc(t('tb.next')) + '">' + ICON.next + '</a></span>');
    var h = '<div class="print-head">SEAA 4243 Finite Element Method · FEM by Hand · Example ' + e.num + '</div>';
    h += '<section class="casebox"><div class="cb-top"><span class="cb-eyebrow">' + esc(t('ex.eyebrow')) + ' · ' + esc(t('ch')) + ' ' + c.n + '</span>' + (e.exam ? '<span class="pill exam" title="' + esc(t('ex.examtype')) + '">' + e.exam + '</span>' : '') + e.tags.map(function (x) { return '<span class="pill">' + x + '</span>'; }).join('') + '<span class="pill done" id="donepill"' + (st.done ? '' : ' hidden') + '>✓ ' + esc(t('ex.done')) + '</span></div><h2 class="cb-title"><span class="cb-code">' + e.num + '</span>' + e.title + '</h2><div class="cb-text txt">' + e.problem + againHtml(e) + '</div>' + (e.problemNotes && e.problemNotes.length ? '<div class="pnotes">' + e.problemNotes.join('') + '</div>' : '') + '</section>';
    h += '<section class="sheet" id="sheet"><div class="sheet-head"><span>' + esc(t('sheet.ref')) + '</span><span>' + esc(t('sheet.calc')) + '</span><span>' + esc(t('sheet.out')) + '</span></div>';
    e.rows.forEach(function (r, k) {
      var sid = r.type === 'step' ? t('row.step') + ' ' + r.n : t('sid.' + r.type), ttl = r.type === 'step' || r.type === 'other' ? r.title : esc(t('row.' + r.type));
      var lk = lockable(r), try_ = '';
      if (lk) try_ = '<div class="trybox' + (r.asks.length ? '' : ' noask') + '"><div class="tl">' + esc(t(r.asks.length ? 'try.lead' : 'try.lead0')) + '</div>' + (r.asks.length ? '<div class="asks">' + r.asks.map(function (a, j) { return askHtml(a, k + '-' + j, st.ask); }).join('') + '</div>' : '') + '<div class="tacts">' + (r.asks.length ? '<button type="button" class="btn pen ck">' + esc(t('try.check')) + '</button>' : '') + '<button type="button" class="btn ghost rv">' + esc(t('try.reveal')) + '</button></div></div>';
      h += '<div class="row row-' + r.type + '" id="r' + k + '" data-i="' + k + '"' + (lk ? ' data-lk="1"' : '') + '><div class="ref"><span class="sid">' + esc(sid) + '</span>' + r.refs.join('') + '</div><div class="calc txt"><h3>' + ttl + '</h3>' + try_ + '<div class="body">' + r.html + '</div></div><div class="out">' + (r.out.length ? '<div class="res">' + r.out.map(function (o) { return '<div>' + o + '</div>'; }).join('') + '</div>' : '') + calcTip(r) + r.notes.join('') + '</div></div>';
    });
    h += '</section>';
    h += '<div class="stepbar" id="stepbar"><span id="sb-txt"></span><button type="button" class="btn pen" id="sb-next">' + esc(t('try.next')) + '</button><button type="button" class="btn quiet" id="sb-all">' + esc(t('try.all')) + '</button><button type="button" class="btn quiet" id="sb-reset">' + esc(t('try.reset')) + '</button></div>';
    h += '<div class="sheetfoot"><button type="button" class="btn' + (st.done ? ' on' : '') + '" id="ex-done">' + esc(t(st.done ? 'ex.unmark' : 'ex.mark')) + '</button><span class="ov-count">' + (e.pages ? esc(t('ex.pages', { p: e.pages })) : '') + '</span></div>';
    h += prevNext(EX[i - 1], EX[i + 1]);
    page(h);
    var ps = $('#psteps'); if (ps) { ps.innerHTML = e.rows.map(function (r, k) { return '<li><button type="button" data-row="' + k + '"><span class="c">' + (r.type === 'step' ? r.n : '·') + '</span><span>' + (r.type === 'step' || r.type === 'other' ? r.title : esc(t('row.' + r.type))) + '</span></button></li>'; }).join(''); typeset(ps); }
    applyMode();
  }
  function applyMode() {
    D.body.classList.toggle('trymode', PR.mode === 'try' && !!CUR.ex); D.body.classList.toggle('compact', PR.view === 'compact' && !!CUR.ex);
    $$('[data-seg]').forEach(function (b) { b.setAttribute('aria-pressed', String(PR[b.getAttribute('data-seg')] === b.getAttribute('data-v'))); });
    var e = CUR.ex; if (!e) return; var st = exS(e.id), rows = $$('#sheet .row[data-lk]'), open = 0;
    rows.forEach(function (r) { var k = r.getAttribute('data-i'), lock = PR.mode === 'try' && !st.open[k]; r.classList.toggle('locked', lock); if (!lock) { open++; if (PR.mode === 'try') showBook(r, askMap(e)); } });
    var sb = $('#sb-txt'); if (sb) { sb.textContent = t('try.bar', { a: open, b: rows.length }); $('#sb-next').hidden = open >= rows.length; $('#sb-all').hidden = open >= rows.length; $('#sb-reset').hidden = open === 0; }
    var total = 0, ok = 0; e.rows.forEach(function (r, k) { r.asks.forEach(function (a, j) { total++; if (st.ask[k + '-' + j] && st.ask[k + '-' + j].ok) ok++; }); });
    var sc = $('#pscore'); if (sc) sc.innerHTML = PR.mode === 'try' && total ? t('panel.score', { a: '<b>' + ok + '</b>', b: total }) : '';
    markWide($('#sheet'));
    $$('#psteps button').forEach(function (b) { var r = D.getElementById('r' + b.getAttribute('data-row')); b.parentNode.className = r && r.classList.contains('locked') ? 'st-lock' : ''; });
  }
  function askMap(e) { var m = {}; e.rows.forEach(function (r, k) { r.asks.forEach(function (a, j) { m[k + '-' + j] = a; }); }); return m; }
  function reveal(k, scroll) {
    var e = CUR.ex; if (!e) return; exS(e.id).open[k] = 1; savePR(); applyMode();
    if (scroll) { var r = D.getElementById('r' + k); if (r) r.scrollIntoView({ block: 'start' }); }
  }
  function revealNext() {
    var r = $$('#sheet .row.locked')[0]; if (r) reveal(r.getAttribute('data-i'), true);
  }

  // ----- overview -----
  var F = { q: '', kind: 'all', ch: 0, type: -1, todo: false };
  function viewHome() {
    CUR = { name: 'home', ex: null }; renderNav('home'); renderPanel(null);
    setToolbar('SEAA 4243 · Finite Element Method', esc(t('nav.home')), '');
    var done = [EX.filter(doneOf).length, SQ.filter(doneOf).length, PP.filter(doneOf).length], last = byId[PR.last], nextEx = EX.filter(function (e) { return !doneOf(e); })[0];
    var bar = function (lab, a, b) { return '<div><div style="display:flex;justify-content:space-between;font-size:13px"><span>' + esc(lab) + '</span><b>' + a + ' / ' + b + '</b></div><div class="pbar" role="progressbar" aria-valuemin="0" aria-valuemax="' + b + '" aria-valuenow="' + a + '" aria-label="' + esc(lab) + '"><i style="width:' + (b ? Math.round(100 * a / b) : 0) + '%"></i></div></div>'; };
    var h = '<div class="hero"><section class="page"><h2>' + esc(t('ov.h')) + '</h2><p>' + esc(t('ov.lead', { ex: EX.length, sq: SQ.length, pp: PP.length })) + '</p><p style="margin-top:6px"><b style="color:var(--ink)">' + esc(t('ov.route')) + '</b></p><div class="route">' + [1, 2, 3, 4, 5, 6].map(function (i) { return '<span>' + i + ' · ' + esc(t('ov.r' + i)) + '</span>'; }).join('<i>→</i>') + '</div><div class="acts" style="margin-top:8px">' +
      (last && last.kind === 'example' ? '<a class="btn" href="#' + last.id + '">' + esc(t('ov.continue')) + ': Example ' + last.num + '</a>' : EX[0] ? '<a class="btn" href="#' + EX[0].id + '">' + esc(t('ov.start')) + '</a>' : '') +
      (nextEx && last && nextEx !== last && done[0] ? '<a class="btn ghost" href="#' + nextEx.id + '">' + esc(t('ov.todo')) + ': Example ' + nextEx.num + '</a>' : '') + '<a class="btn quiet" href="#about">' + esc(t('nav.about')) + '</a></div></section>' +
      '<section class="page"><h2>' + esc(t('ov.progress')) + '</h2>' + bar(t('ov.k.ex'), done[0], EX.length) + bar(t('ov.k.sq'), done[1], SQ.length) + bar(t('ov.k.pp'), done[2], PP.length) + '<p style="font-size:12.5px">' + esc(t('ov.pnote')) + ' <button type="button" class="ovchip" id="ov-reset" style="margin-left:4px">' + esc(t('ov.reset')) + '</button></p></section></div>';
    h += '<p class="draftnote"><b>' + esc(t('draft')) + '.</b> ' + esc(t('draft.note', { v: B.meta.draft })) + '</p>';
    h += '<section class="page" style="display:grid;gap:12px"><div class="ov-head"><label class="ov-search"><span>' + esc(t('ov.search')) + '</span><input type="search" id="ov-q" autocomplete="off" spellcheck="false" placeholder="' + esc(t('ov.searchph')) + '" value="' + esc(F.q) + '"></label><label class="ov-type"><span>' + esc(t('ov.type')) + '</span><select id="ov-type"><option value="-1">' + esc(t('ov.type.any')) + '</option>' +
      (function () { var o = '', g = ''; TYPES.forEach(function (x, k) { if (x.group !== g) { if (g) o += '</optgroup>'; g = x.group; o += '<optgroup label="' + esc(g) + '">'; } o += '<option value="' + k + '"' + (F.type === k ? ' selected' : '') + '>' + esc(x.type) + ' (' + x.ids.length + ')</option>'; }); return o + (g ? '</optgroup>' : ''); })() + '</select></label></div>' +
      '<div class="ov-chips" id="ov-kind"><span class="lab">' + esc(t('ov.kind')) + '</span>' + [['all', 'ov.k.all'], ['ex', 'ov.k.ex'], ['sq', 'ov.k.sq'], ['pp', 'ov.k.pp']].map(function (x) { return '<button type="button" class="ovchip" data-kind="' + x[0] + '" aria-pressed="' + (F.kind === x[0]) + '">' + esc(t(x[1])) + '</button>'; }).join('') + '<button type="button" class="ovchip" id="ov-todo" aria-pressed="' + F.todo + '">' + esc(t('ov.todo')) + '</button></div>' +
      '<div class="ov-chips" id="ov-ch"><span class="lab">' + esc(t('ov.chap')) + '</span><button type="button" class="ovchip" data-ch="0" aria-pressed="' + (F.ch === 0) + '">' + esc(t('ov.k.all')) + '</button>' + CH.map(function (c) { return '<button type="button" class="ovchip" data-ch="' + c.n + '" aria-pressed="' + (F.ch === c.n) + '" title="' + esc(strip(c.title)) + '">' + c.n + '</button>'; }).join('') + '</div>' +
      '<p class="ov-count" id="ov-count" aria-live="polite"></p><div id="ov-list"></div></section>';
    page(h); drawList();
  }
  function textOf(it) {
    if (it._t) return it._t;
    var s = it.kind === 'example' ? 'example ' + it.num + ' ' + strip(it.title) + ' ' + strip(it.exam) + ' ' + it.tags.map(strip).join(' ') + ' ' + strip(it.problem) + ' ' + it.rows.map(function (r) { return strip(r.title); }).join(' ')
      : it.kind === 'short' ? 'short question ' + strip(it.q) : 'practice problem ' + it.num + ' ' + strip(it.title) + ' ' + strip(it.html);
    return (it._t = s.toLowerCase());
  }
  function drawList() {
    var q = F.q.toLowerCase().trim().split(/\s+/).filter(Boolean), filtering = q.length || F.type >= 0 || F.todo, n = 0, h = '';
    var match = function (it) {
      if (F.todo && doneOf(it)) return false;
      if (F.type >= 0 && TYPES[F.type].ids.indexOf(it.id) < 0) return false;
      if (q.length) { var s = textOf(it); for (var i = 0; i < q.length; i++) if (s.indexOf(q[i]) < 0) return false; }
      return true;
    };
    CH.forEach(function (c) {
      if (F.ch && F.ch !== c.n) return;
      var ex = F.kind === 'all' || F.kind === 'ex' ? (c.examples || []).filter(match) : [], sq = F.kind === 'all' || F.kind === 'sq' ? ((c.short && c.short.items) || []).filter(match) : [], pp = F.kind === 'all' || F.kind === 'pp' ? ((c.practice && c.practice.items) || []).filter(match) : [];
      if (!ex.length && !sq.length && !pp.length) return;
      var cards = ex.map(exCard).join(''), sum = F.kind === 'all' && !filtering;
      if (sum) {
        if (sq.length) cards += '<a class="ovcard" href="#ch-' + c.n + '-sq"><span class="oc-top"><span class="oc-code">' + c.n + '.4</span><span class="oc-tag">' + sq.filter(doneOf).length + '/' + sq.length + '</span></span><span class="oc-title">' + esc(t('sec.sq')) + '</span><span class="oc-blurb">' + esc(t('ov.sqcard', { n: sq.length })) + '</span><span class="oc-tags"><span class="oc-tag k-sq">' + esc(t('tag.sq')) + '</span></span></a>';
        if (pp.length) cards += '<a class="ovcard" href="#ch-' + c.n + '-pp"><span class="oc-top"><span class="oc-code">' + c.n + '.5</span><span class="oc-tag">' + pp.filter(doneOf).length + '/' + pp.length + '</span></span><span class="oc-title">' + esc(t('sec.pp')) + '</span><span class="oc-blurb">' + esc(t('ov.ppcard', { n: pp.length })) + '</span><span class="oc-tags"><span class="oc-tag k-pp">' + esc(t('tag.pp')) + '</span></span></a>';
        n += ex.length + (sq.length ? 1 : 0) + (pp.length ? 1 : 0);
      } else { cards += pp.map(qCard).join('') + sq.map(qCard).join(''); n += ex.length + sq.length + pp.length; }
      h += '<div class="ov-mod"><h3><a class="t" href="#ch-' + c.n + '"><span style="font-family:var(--mono);color:var(--accent)">' + c.n + '</span> ' + c.title + '</a><small>' + ['know', 'exam', 'key'].filter(function (s) { return secHas(c, s); }).map(function (s) { return '<a href="#ch-' + c.n + '-' + s + '">' + esc(t('sec.' + s)) + '</a>'; }).join('') + '</small></h3><div class="ov-grid">' + cards + '</div></div>';
    });
    var L = $('#ov-list'); if (!L) return;
    L.innerHTML = h || '<p class="ov-empty">' + esc(t('ov.empty')) + ' <button type="button" class="ovchip" id="ov-clear">' + esc(t('ov.clear')) + '</button></p>';
    $('#ov-count').textContent = t('ov.count', { n: n }); typeset(L);
  }

  // ----- formula sheet, question types, about -----
  function formulasHtml(curCh) {
    var f = B.formulas; if (!f || !f.sections.length) return '<p>' + esc(t('none')) + '</p>';
    return '<div class="fjump">' + f.sections.map(function (s, i) { return s.ch ? '<button type="button" class="ovchip" data-fj="' + i + '" title="' + esc(strip(s.title)) + '">' + s.ch + '</button>' : ''; }).join('') + '</div>' + f.sections.map(function (s, i) { return (s.raw === 'Intro' ? '' : '<h3 data-fs="' + i + '"' + (curCh && s.ch === curCh ? ' class="cur"' : '') + '>' + s.title + '</h3>') + '<div class="txt">' + s.html + '</div>'; }).join('');
  }
  function openFormulas() {
    var d = $('#fdrawer'), cur = CUR.ch ? CUR.ch.n : 0, body = $('.drawer-body', d);
    body.innerHTML = formulasHtml(cur); typeset(body); $('#fd-title').textContent = t('f.h'); $('#fd-page').textContent = t('f.open');
    if (!d.open) d.showModal();
    var c = $('h3.cur', body); if (c) c.scrollIntoView({ block: 'start' }); else body.scrollTop = 0;
  }
  function viewFormulas() {
    CUR = { name: 'formulas', ex: null }; renderNav('formulas'); renderPanel(null); setToolbar('Appendix A', esc(t('f.h')), '');
    page('<div class="print-head">SEAA 4243 · FEM by Hand · Formula sheet</div><section class="page"><h2><span class="n">A</span>' + esc(t('f.h')) + '</h2><div class="article drawer-like">' + formulasHtml(0) + '</div></section>');
  }
  function viewTypes() {
    CUR = { name: 'types', ex: null }; renderNav('types'); renderPanel(null); setToolbar('Appendix B', esc(t('types.h')), '');
    var h = '<section class="page"><h2><span class="n">B</span>' + esc(t('types.h')) + '</h2><p class="ov-count" style="margin-bottom:12px">' + esc(t('types.lead')) + '</p><div class="tblscroll"><table class="tbl typetbl"><thead><tr><th>' + esc(t('types.type')) + '</th><th>' + esc(t('types.ex')) + '</th><th>' + esc(t('types.pp')) + '</th></tr></thead><tbody>';
    var k = 0;
    (B.types || []).forEach(function (g) {
      h += '<tr class="grp"><td colspan="3">' + esc(g.group) + '</td></tr>';
      g.items.forEach(function (it) { h += '<tr><td><a href="#home" data-type="' + (k++) + '" title="' + esc(t('ov.type')) + '">' + it.type + '</a></td><td>' + it.ex + '</td><td>' + it.pp + '</td></tr>'; });
    });
    page(h + '</tbody></table></div></section>');
  }
  function guideHtml() { return '<dl class="guide">' + ['tabs', 'sheet', 'notes', 'try', 'view', 'tools', 'prefs', 'keys'].map(function (k) { return '<dt>' + esc(t('g.' + k)) + '</dt><dd>' + esc(t('g.' + k + '.d')) + '</dd>'; }).join('') + '</dl>'; }
  function viewAbout() {
    CUR = { name: 'about', ex: null }; renderNav('about'); renderPanel(null); setToolbar('SEAA 4243 · Finite Element Method', esc(t('about.h')), '');
    var f = B.front, h = '<section class="page"><h2>' + esc(t('about.app')) + '</h2>' + guideHtml() + '</section>';
    if (f) f.sections.forEach(function (s) { h += '<section class="page"><h2>' + s.title + '</h2><div class="article txt">' + s.html + '</div></section>'; });
    page(h);
  }

  /* ---------- router ---------- */
  function route() {
    var h = decodeURIComponent(location.hash.replace(/^#/, '')) || 'home', m;
    D.body.classList.remove('trymode', 'compact');
    $$('dialog[open]').forEach(function (d) { d.close(); });
    if ((m = h.match(/^ch-(\d+)(?:-(know|exam|ex|sq|pp|key))?$/))) viewChapter(+m[1], m[2] || '');
    else if (/^ex-\d+-\d+$/.test(h) && byId[h]) viewExample(h);
    else if ((m = h.match(/^sq-(\d+)-[a-z]+$/)) && byId[h]) viewChapter(+m[1], 'sq', h);
    else if ((m = h.match(/^pp-(\d+)-\d+$/)) && byId[h]) viewChapter(+m[1], 'pp', h);
    else if (h === 'formulas') viewFormulas(); else if (h === 'types') viewTypes(); else if (h === 'about') viewAbout(); else viewHome();
    D.title = strip($('#tb-title').innerHTML.replace(/<span class="katex-mathml">[\s\S]*?<\/span>/g, '')) + ' · FEM by Hand · SEAA 4243';
    if (!/^(sq|pp)-/.test(h)) window.scrollTo(0, 0);
  }

  /* ---------- events ---------- */
  D.addEventListener('click', function (ev) {
    var el = ev.target.closest ? ev.target : ev.target.parentNode, b;
    if ((b = el.closest('[data-zoom]'))) { zoom(b.getAttribute('data-zoom')); return; }
    if ((b = el.closest('a.xfig'))) { ev.preventDefault(); zoom(b.getAttribute('data-figref')); return; }
    if ((b = el.closest('[data-seg]'))) { PR[b.getAttribute('data-seg')] = b.getAttribute('data-v'); savePR(); applyMode(); return; }
    if ((b = el.closest('[data-close]'))) { b.closest('dialog').close(); return; }
    if (el.closest('#tb-formulas')) { openFormulas(); return; }
    if (el.closest('#tb-print')) { window.print(); return; }
    if ((b = el.closest('[data-fj]'))) { var hh = $('[data-fs="' + b.getAttribute('data-fj') + '"]', b.closest('.drawer-body, .article')); if (hh) hh.scrollIntoView({ block: 'start' }); return; }
    if ((b = el.closest('#ptoggle'))) { var po = $('#panel').classList.toggle('open'); b.setAttribute('aria-expanded', String(po)); return; }
    if ((b = el.closest('[data-row]'))) { var r = D.getElementById('r' + b.getAttribute('data-row')); if (r) r.scrollIntoView({ block: 'start' }); return; }
    // the sheet in Try-first mode
    if ((b = el.closest('.trybox .rv'))) { reveal(b.closest('.row').getAttribute('data-i')); return; }
    if ((b = el.closest('.trybox .ck'))) { var row = b.closest('.row'), e = CUR.ex; checkAsks(row, askMap(e), exS(e.id).ask); savePR(); applyMode(); return; }
    if (el.closest('#sb-next')) { revealNext(); return; }
    if (el.closest('#sb-all')) { var st = exS(CUR.ex.id); $$('#sheet .row[data-lk]').forEach(function (r2) { st.open[r2.getAttribute('data-i')] = 1; }); savePR(); applyMode(); return; }
    if (el.closest('#sb-reset')) { var s2 = exS(CUR.ex.id); s2.open = {}; s2.ask = {}; savePR(); viewExample(CUR.ex.id); return; }
    if (el.closest('#ex-done')) { var s3 = exS(CUR.ex.id); s3.done = !s3.done; savePR(); var bt = $('#ex-done'); bt.classList.toggle('on', s3.done); bt.textContent = t(s3.done ? 'ex.unmark' : 'ex.mark'); $('#donepill').hidden = !s3.done; renderNav(CUR.name); renderPanel(CUR.ch, 'ex-item', CUR.ex); viewStepsPanel(); return; }
    // short questions
    if ((b = el.closest('.sq-show'))) { var card = b.closest('.qcard'), mdl = $('.model', card), on = mdl.hidden; mdl.hidden = !on; $('.rate', card).hidden = !on; b.textContent = t(on ? 'sq.hide' : 'sq.show'); return; }
    if ((b = el.closest('[data-rate]'))) { var c2 = b.closest('.qcard'), id = c2.getAttribute('data-sq'), v = b.getAttribute('data-rate'); if (PR.sq[id] === v) delete PR.sq[id]; else PR.sq[id] = v; savePR(); c2.className = 'qcard' + (PR.sq[id] ? ' r-' + PR.sq[id] : ''); $$('[data-rate]', c2).forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-rate') === PR.sq[id]); }); renderNav(CUR.name); renderPanel(CUR.ch, 'sq', null); return; }
    if ((b = el.closest('#sq-all'))) { var on2 = b.getAttribute('data-on') !== '1'; b.setAttribute('data-on', on2 ? '1' : '0'); b.textContent = t(on2 ? 'sq.hideall' : 'sq.showall'); $$('.qcard[data-sq]').forEach(function (c3) { $('.model', c3).hidden = !on2; $('.rate', c3).hidden = !on2; $('.sq-show', c3).textContent = t(on2 ? 'sq.hide' : 'sq.show'); }); return; }
    // practice problems
    if ((b = el.closest('.pp-check'))) { ppCheck(b.closest('.qcard')); return; }
    if ((b = el.closest('.pp-show'))) { var c4 = b.closest('.qcard'), an = $('.ppans', c4), o2 = an.hidden; an.hidden = !o2; b.textContent = t(o2 ? 'pp.hide' : 'pp.show'); markWide(an); return; }
    if ((b = el.closest('.pp-done'))) { var c5 = b.closest('.qcard'), s5 = ppS(c5.getAttribute('data-pp')); s5.done = !s5.done; savePR(); ppMark(c5, s5); return; }
    // overview
    if ((b = el.closest('[data-kind]'))) { F.kind = b.getAttribute('data-kind'); $$('[data-kind]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); drawList(); return; }
    if ((b = el.closest('[data-ch]'))) { F.ch = +b.getAttribute('data-ch'); $$('[data-ch]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); }); drawList(); return; }
    if ((b = el.closest('#ov-todo'))) { F.todo = !F.todo; b.setAttribute('aria-pressed', String(F.todo)); drawList(); return; }
    if (el.closest('#ov-clear')) { F = { q: '', kind: 'all', ch: 0, type: -1, todo: false }; viewHome(); return; }
    if ((b = el.closest('#ov-reset'))) {   // asked twice on the button itself (a page inside a frame may not show a confirm box)
      if (b.getAttribute('data-sure') !== '1') { b.setAttribute('data-sure', '1'); b.textContent = t('ov.resetq'); b.style.borderColor = 'var(--fail)'; b.style.color = 'var(--fail)'; setTimeout(function () { if (b.isConnected) { b.removeAttribute('data-sure'); b.textContent = t('ov.reset'); b.style.borderColor = ''; b.style.color = ''; } }, 6000); return; }
      PR.ex = {}; PR.sq = {}; PR.pp = {}; PR.last = ''; savePR(); viewHome(); return;
    }
    if ((b = el.closest('a[data-type]'))) { F = { q: '', kind: 'all', ch: 0, type: +b.getAttribute('data-type'), todo: false }; return; }
  });
  function viewStepsPanel() { var e = CUR.ex, ps = $('#psteps'); if (!e || !ps) return; ps.innerHTML = e.rows.map(function (r, k) { return '<li><button type="button" data-row="' + k + '"><span class="c">' + (r.type === 'step' ? r.n : '·') + '</span><span>' + (r.type === 'step' || r.type === 'other' ? r.title : esc(t('row.' + r.type))) + '</span></button></li>'; }).join(''); typeset(ps); applyMode(); }
  function ppMark(card, st) { card.classList.toggle('r-ok', !!st.done); var b = $('.pp-done', card); b.classList.toggle('on', !!st.done); b.textContent = (st.done ? '✓ ' : '') + t('pp.solved'); renderNav(CUR.name); renderPanel(CUR.ch, 'pp', null); }
  function ppCheck(card) {
    var q = byId[card.getAttribute('data-pp')], st = ppS(q.id), m = {}; q.asks.forEach(function (a, k) { m[String(k)] = a; });
    var ok = checkAsks(card, m, st.ask), filled = $$('.ask input', card).filter(function (i) { return i.value.trim(); }).length;
    $('.ppscore', card).textContent = filled ? t('pp.score', { a: ok, b: q.asks.length }) : '';
    if (ok === q.asks.length && !st.done) { st.done = true; } savePR(); ppMark(card, st);
  }
  D.addEventListener('keydown', function (ev) {
    var inField = /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName);
    if (ev.key === 'Enter' && ev.target.matches && ev.target.matches('.ask input')) { var row = ev.target.closest('.row'), card = ev.target.closest('.qcard'); if (row && CUR.ex) { checkAsks(row, askMap(CUR.ex), exS(CUR.ex.id).ask); savePR(); applyMode(); } else if (card) ppCheck(card); return; }
    if (inField || ev.ctrlKey || ev.metaKey || ev.altKey || $('dialog[open]') || D.documentElement.classList.contains('rz-annotating')) return;
    if (ev.key === 'f' || ev.key === 'F') { openFormulas(); ev.preventDefault(); return; }
    if (!CUR.ex) return; var i = EX.indexOf(CUR.ex);
    if ((ev.key === 'n' || ev.key === 'N') && PR.mode === 'try') { revealNext(); ev.preventDefault(); }
    else if (ev.key === 'ArrowLeft' && i > 0) location.hash = '#' + EX[i - 1].id;
    else if (ev.key === 'ArrowRight' && i < EX.length - 1) location.hash = '#' + EX[i + 1].id;
  });
  D.addEventListener('input', function (ev) { if (ev.target.id === 'ov-q') { F.q = ev.target.value; drawList(); } });
  D.addEventListener('change', function (ev) { if (ev.target.id === 'ov-type') { F.type = +ev.target.value; drawList(); } });
  $$('dialog').forEach(function (d) { d.addEventListener('click', function (ev) { if (ev.target === d) d.close(); }); });
  $('#fd-page').addEventListener('click', function () { $('#fdrawer').close(); });

  $('#btn-theme').addEventListener('click', function () { P.theme = isDark() ? 'light' : 'dark'; savePrefs(); applyPrefs(); });
  $('#btn-lang').addEventListener('click', function () { P.lang = P.lang === 'ms' ? 'en' : 'ms'; savePrefs(); applyPrefs(); var y = window.scrollY; route(); window.scrollTo(0, y); });
  $('#btn-font').addEventListener('click', function (e) { P.font = nextFont(P.font, e.shiftKey ? -1 : 1); savePrefs(); applyPrefs(); markWide(view); });
  $('#btn-info').addEventListener('click', function () { var d = $('#guide'); $('#guide-title').textContent = t('guide.h'); $('#guide-body').innerHTML = guideHtml(); d.showModal(); });
  if (window.matchMedia) { try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyPrefs); } catch (e) {} }
  window.addEventListener('hashchange', route);
  var rzT = 0; window.addEventListener('resize', function () { clearTimeout(rzT); rzT = setTimeout(function () { markWide(view); }, 200); });
  /* the formulas change width when their fonts arrive: set the lines of the chains again */
  if (D.fonts) { if (D.fonts.ready) D.fonts.ready.then(function () { markWide(view); }); if (D.fonts.addEventListener) D.fonts.addEventListener('loadingdone', function () { clearTimeout(rzT); rzT = setTimeout(function () { markWide(view); }, 60); }); }
  window.addEventListener('beforeprint', function () { $$('.model[hidden], .ppans[hidden]').forEach(function (x) { x.setAttribute('data-ph', '1'); }); });

  /* ---------- start ---------- */
  if (B.glyphs) { var g = D.createElement('div'); g.setAttribute('aria-hidden', 'true'); g.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden'; g.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0"><defs>' + B.glyphs + '</defs></svg>'; D.body.insertBefore(g, D.body.firstChild); }
  applyPrefs(); route();
  window.FEMBYHAND = { route: route, judge: judge, num: num, version: B.meta.version };
})();
