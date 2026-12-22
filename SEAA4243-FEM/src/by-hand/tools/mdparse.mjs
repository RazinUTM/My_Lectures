// SPDX-License-Identifier: MIT
// Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
/* Content parser for "FEM by Hand: worked solutions".
   The content files (content/**.md) are Markdown with a small fixed vocabulary; AUTHORING.md is the specification.
   parseFile(text, name) returns one object per file; all running text is returned as HTML in which mathematics
   is kept as TeX inside <i-m> (inline) and <d-m> (display) elements, typeset in the browser by KaTeX. */

export const NOTE_TYPES = { keypoint: 'KEY POINT', shortcut: 'SHORTCUT', pitfall: 'PITFALL', insight: 'INSIGHT', howto: 'HOW TO ANSWER', routes: 'OTHER ROUTES', textbook: 'TEXTBOOK' };

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export class ContentError extends Error {
  constructor(msg, line) { super(line ? `line ${line}: ${msg}` : msg); this.line = line; }
}

// ---------- cross-references in running text ----------
const SECT = { 1: 'know', 2: 'exam', 3: 'ex', 4: 'sq', 5: 'pp', 6: 'key' };
function linkRefs(text) {
  // text is already HTML-escaped and holds no markup
  const re = /\b(Examples?|Practice Problems?|Figures?|Chapters?|Sections?)(\s|&nbsp;|\u00a0)(\d+(?:\.\d+)?(?:(?:, | and |–|-| to |, and | or )\d+(?:\.\d+)?)*)/g;
  return text.replace(re, (all, kw, sp, list, off, whole) => {
    const before = whole.slice(Math.max(0, off - 12), off);
    if (/Worked\s$/.test(before) || /textbook(?:’s|'s)?\s$/.test(before)) return all;
    const k = kw.replace(/s$/, '');
    const one = (num) => {
      const [c, n] = num.split('.');
      if (k === 'Example') return n ? `<a class="xr" href="#ex-${c}-${n}">${num}</a>` : num;
      if (k === 'Practice Problem') return n ? `<a class="xr" href="#pp-${c}-${n}">${num}</a>` : num;
      if (k === 'Figure') return n ? `<a class="xr xfig" href="#" data-figref="${num}">${num}</a>` : num;
      if (k === 'Chapter') return n ? num : `<a class="xr" href="#ch-${c}">${num}</a>`;
      if (k === 'Section') return n && SECT[n] && +c >= 1 && +c <= 10 ? `<a class="xr" href="#ch-${c}-${SECT[n]}">${num}</a>` : num;
      return num;
    };
    return kw + sp + list.replace(/\d+(?:\.\d+)?/g, (m) => one(m));
  });
}

// ---------- inline markup ----------
export function inline(src, ln) {
  let out = '', buf = '';
  const flush = () => { if (buf) { out += linkRefs(esc(buf)); buf = ''; } };
  const s = String(src);
  let i = 0;
  const stack = [];   // open ** / *
  while (i < s.length) {
    const ch = s[i];
    if (ch === '\\' && i + 1 < s.length && '$*_`|#:\\'.includes(s[i + 1])) { buf += s[i + 1]; i += 2; continue; }
    if (ch === '$') {
      let j = i + 1;
      while (j < s.length && !(s[j] === '$' && s[j - 1] !== '\\')) j++;
      if (j >= s.length) throw new ContentError('unclosed $ in: ' + s.slice(i, i + 60), ln);
      const tex = s.slice(i + 1, j).trim();
      if (!tex) throw new ContentError('empty $$ in running text (display mathematics must start a line)', ln);
      flush(); out += `<i-m>${esc(tex)}</i-m>`; i = j + 1; continue;
    }
    if (ch === '`') {
      const j = s.indexOf('`', i + 1);
      if (j < 0) throw new ContentError('unclosed ` in: ' + s.slice(i, i + 60), ln);
      flush(); out += `<code>${esc(s.slice(i + 1, j))}</code>`; i = j + 1; continue;
    }
    if (ch === '*') {
      const dbl = s[i + 1] === '*';
      const tok = dbl ? '**' : '*';
      const top = stack[stack.length - 1];
      if (top === tok) { flush(); out += dbl ? '</b>' : '</i>'; stack.pop(); i += tok.length; continue; }
      // an opener must be followed by a non-space; a lone * (a product sign, a footnote mark) is text
      const nx = s[i + tok.length];
      if (nx !== undefined && nx !== ' ' && s.indexOf(tok, i + tok.length) > 0 && !stack.includes(tok)) { flush(); out += dbl ? '<b>' : '<i>'; stack.push(tok); i += tok.length; continue; }
      buf += ch; i += 1; continue;
    }
    buf += ch; i += 1;
  }
  flush();
  if (stack.length) throw new ContentError('unclosed ' + stack.join(' ') + ' in: ' + s.slice(0, 80), ln);
  return out;
}

// split a table row on | outside mathematics
function cells(line, ln) {
  const out = []; let cur = '', inM = false;
  const t = line.trim().replace(/^\|/, '').replace(/\|\s*$/, '');
  for (let i = 0; i < t.length; i++) {
    const ch = t[i];
    if (ch === '\\' && t[i + 1] === '|') { cur += inM ? '\\|' : '|'; i++; continue; }
    if (ch === '$' && t[i - 1] !== '\\') inM = !inM;
    if (ch === '|' && !inM) { out.push(cur.trim()); cur = ''; continue; }
    cur += ch;
  }
  out.push(cur.trim());
  if (inM) throw new ContentError('unclosed $ in a table row', ln);
  return out;
}

// ---------- blocks ----------
/* lines: [{s, n}] ; returns blocks:
   {t:'p',html} {t:'math',tex} {t:'table',head,align,rows} {t:'ul'|'ol',items,start} {t:'h',html}
   {t:'figure',num} {t:'ask',label,value,unit,tol} {t:'note',kind,title,blocks} {t:'answer'|'check'|'out'|'answers'|'box',blocks,title} */
export function parseBlocks(lines) {
  const B = []; let i = 0;
  const blank = (l) => !l.s.trim();
  while (i < lines.length) {
    const L = lines[i], s = L.s, tr = s.trim();
    if (!tr) { i++; continue; }
    // display mathematics
    if (tr.startsWith('$$')) {
      let body;
      if (tr.length > 4 && tr.endsWith('$$')) { body = tr.slice(2, -2); i++; }
      else {
        const acc = [tr.slice(2)]; let j = i + 1, done = false;
        for (; j < lines.length; j++) { const u = lines[j].s.trim(); if (u.endsWith('$$')) { acc.push(u.slice(0, -2)); done = true; break; } acc.push(lines[j].s); }
        if (!done) throw new ContentError('display mathematics opened with $$ is not closed', L.n);
        body = acc.join('\n'); i = j + 1;
      }
      body = body.trim();
      if (!body) throw new ContentError('empty display mathematics', L.n);
      B.push({ t: 'math', tex: body, n: L.n }); continue;
    }
    // fenced blocks
    if (tr.startsWith(':::')) {
      const head = tr.slice(3).trim();
      if (!head) throw new ContentError('":::" closes a block that was not opened', L.n);
      let j = i + 1, depth = 1; const inner = [];
      for (; j < lines.length; j++) {
        const u = lines[j].s.trim();
        if (u === ':::') { depth--; if (!depth) break; }
        else if (u.startsWith(':::')) depth++;
        inner.push(lines[j]);
      }
      if (depth) throw new ContentError('block "::: ' + head + '" is not closed with ":::"', L.n);
      const m = head.match(/^(\w+)\s*(.*)$/); const kind = m[1]; const rest = m[2].trim();
      if (kind === 'note') {
        const mm = rest.match(/^(\w+)\s*(?:\|\s*(.*))?$/);
        if (!mm || !NOTE_TYPES[mm[1]]) throw new ContentError('note type must be one of ' + Object.keys(NOTE_TYPES).join(', ') + ' (got "' + rest + '")', L.n);
        B.push({ t: 'note', kind: mm[1], title: mm[2] ? inline(mm[2], L.n) : '', blocks: parseBlocks(inner), n: L.n });
      } else if (kind === 'out') {
        // every line of an "out" block is one result line of the Output column
        const bl = []; for (const l of inner) { const u = l.s.trim(); if (!u) continue; if (u.startsWith('$$')) { if (!(u.length > 4 && u.endsWith('$$'))) throw new ContentError('display mathematics in an "out" block must be on one line', l.n); bl.push({ t: 'math', tex: u.slice(2, -2).trim(), n: l.n }); } else if (u.startsWith('::') || u.startsWith('|') || u.startsWith('#')) throw new ContentError('an "out" block holds short result lines only', l.n); else bl.push({ t: 'p', html: inline(u.replace(/^-\s+/, ''), l.n), n: l.n }); }
        if (!bl.length) throw new ContentError('empty "out" block', L.n);
        B.push({ t: 'out', title: '', blocks: bl, n: L.n });
      } else if (['answer', 'check', 'answers', 'box'].includes(kind)) {
        B.push({ t: kind, title: rest ? inline(rest.replace(/^\|\s*/, ''), L.n) : '', blocks: parseBlocks(inner), n: L.n });
      } else throw new ContentError('unknown block "::: ' + kind + '"', L.n);
      i = j + 1; continue;
    }
    // directives
    if (tr.startsWith('::')) {
      const m = tr.match(/^::(\w+)\s*(.*)$/);
      if (!m) throw new ContentError('bad directive: ' + tr, L.n);
      if (m[1] === 'figure') {
        const num = m[2].trim();
        if (!/^(\d+\.\d+|S\d+[a-z]?)$/.test(num)) throw new ContentError('::figure needs a figure number such as 2.2', L.n);
        B.push({ t: 'figure', num, n: L.n });
      } else if (m[1] === 'sketch') {
        // a drawing of the book that has no figure number: "::sketch <pdf page> | what it shows" (replaced later by the extracted drawing)
        const p = cells(m[2], L.n);
        if (p.length < 2 || !/^\d+$/.test(p[0])) throw new ContentError('::sketch needs "<pdf page number> | what the drawing shows"', L.n);
        B.push({ t: 'sketch', page: +p[0], text: inline(p[1], L.n), n: L.n });
      } else if (m[1] === 'ask') {
        const p = cells(m[2], L.n);
        if (p.length < 3) throw new ContentError('::ask needs "label | value | unit" (the unit may be "-")', L.n);
        const value = Number(p[1].replace(/\s/g, ''));
        if (!isFinite(value) || p[1].trim() === '') throw new ContentError('::ask value is not a number: "' + p[1] + '"', L.n);
        let tol = 0.01;
        if (p[3]) { const tm = p[3].match(/^([\d.]+)\s*%$/); if (!tm) throw new ContentError('::ask tolerance must look like "2%"', L.n); tol = +tm[1] / 100; }
        B.push({ t: 'ask', label: inline(p[0], L.n), value, shown: p[1].trim(), unit: p[2] === '-' ? '' : inline(p[2], L.n), tol, n: L.n });
      } else throw new ContentError('unknown directive ::' + m[1], L.n);
      i++; continue;
    }
    // sub-heading inside a section
    if (/^#{3,4}\s/.test(tr)) { B.push({ t: 'h', html: inline(tr.replace(/^#+\s*/, ''), L.n), n: L.n }); i++; continue; }
    if (/^#{1,2}\s/.test(tr)) throw new ContentError('a "#" or "##" heading cannot appear inside a block here: ' + tr, L.n);
    // table
    if (tr.startsWith('|')) {
      const rows = []; let j = i;
      for (; j < lines.length && lines[j].s.trim().startsWith('|'); j++) rows.push({ c: cells(lines[j].s, lines[j].n), n: lines[j].n });
      let head = null, align = [];
      const isSep = (r) => r.c.every((c) => /^:?-+:?$/.test(c));
      if (rows.length > 1 && isSep(rows[1])) {
        head = rows[0].c.map((c) => inline(c, rows[0].n));
        align = rows[1].c.map((c) => (c.startsWith(':') && c.endsWith(':') ? 'c' : c.endsWith(':') ? 'r' : c.startsWith(':') ? 'l' : ''));
        rows.splice(0, 2);
      } else if (rows.length && isSep(rows[0])) {
        align = rows[0].c.map((c) => (c.startsWith(':') && c.endsWith(':') ? 'c' : c.endsWith(':') ? 'r' : c.startsWith(':') ? 'l' : ''));
        rows.splice(0, 1);
      }
      const w = Math.max(head ? head.length : 0, ...rows.map((r) => r.c.length));
      B.push({ t: 'table', head, align, rows: rows.map((r) => { const c = r.c.map((x) => inline(x, r.n)); while (c.length < w) c.push(''); return c; }), n: L.n });
      i = j; continue;
    }
    // lists
    const lm = s.match(/^(\s*)(-|\d+\.|\([a-z]+\)|\([ivx]+\))\s+(.*)$/);
    if (lm && (lm[2] === '-' || /^\d+\.$/.test(lm[2]))) {
      const ordered = lm[2] !== '-'; const items = []; let j = i; let start = ordered ? parseInt(lm[2], 10) : 1;
      while (j < lines.length) {
        const m2 = lines[j].s.match(/^(\s*)(-|\d+\.)\s+(.*)$/);
        if (!m2 || (m2[2] === '-') === ordered) break;
        const acc = [m2[3]]; const n0 = lines[j].n; j++;
        while (j < lines.length && lines[j].s.trim() && /^\s{2,}\S/.test(lines[j].s) && !/^\s*(-|\d+\.)\s+/.test(lines[j].s)) { acc.push(lines[j].s.trim()); j++; }
        items.push(inline(acc.join(' '), n0));
        // a blank line between items keeps the list going if the next line is an item
        let k = j; while (k < lines.length && blank(lines[k])) k++;
        if (k < lines.length && k > j) { const m3 = lines[k].s.match(/^(\s*)(-|\d+\.)\s+(.*)$/); if (m3 && (m3[2] === '-') !== ordered) j = k; }
      }
      B.push({ t: ordered ? 'ol' : 'ul', items, start, n: L.n }); i = j; continue;
    }
    // paragraph
    const acc = []; let j = i;
    for (; j < lines.length; j++) {
      const u = lines[j].s, ut = u.trim();
      if (!ut || ut.startsWith('$$') || ut.startsWith('::') || ut.startsWith('|') || /^#{1,4}\s/.test(ut)) break;
      if (j > i && /^\s*(-|\d+\.)\s+/.test(u)) break;
      acc.push(ut);
    }
    B.push({ t: 'p', html: inline(acc.join(' '), L.n), n: L.n }); i = j;
  }
  return B;
}

// ---------- blocks → HTML ----------
export function noteHtml(b) {
  return `<aside class="note n-${b.kind}"><span class="nt">${NOTE_TYPES[b.kind]}</span>${b.title ? `<b class="nh">${b.title}${/[.?!:]$/.test(b.title.replace(/<[^>]+>/g, '')) ? '' : '.'}</b> ` : ''}${render(b.blocks, { flat: true })}</aside>`;
}
export function render(blocks, o = {}) {
  let h = '';
  for (const b of blocks) {
    switch (b.t) {
      case 'p': h += `<p>${b.html}</p>`; break;
      case 'math': h += `<d-m>${esc(b.tex)}</d-m>`; break;
      case 'h': h += `<h4>${b.html}</h4>`; break;
      case 'ul': h += `<ul>${b.items.map((x) => `<li>${x}</li>`).join('')}</ul>`; break;
      case 'ol': h += `<ol${b.start !== 1 ? ` start="${b.start}"` : ''}>${b.items.map((x) => `<li>${x}</li>`).join('')}</ol>`; break;
      case 'table': {
        const al = (k) => (b.align[k] ? ` class="a${b.align[k]}"` : '');
        h += `<div class="tblscroll"><table class="tbl">${b.head ? `<thead><tr>${b.head.map((c, k) => `<th${al(k)}>${c}</th>`).join('')}</tr></thead>` : ''}<tbody>${b.rows.map((r) => `<tr>${r.map((c, k) => `<td${al(k)}>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
        break;
      }
      case 'figure': h += `<figure class="fig" data-fig="${b.num}"></figure>`; break;
      case 'sketch': h += `<div class="box sketch" data-sketch="${b.page}"><b class="lab">Drawing in the book.</b> ${b.text}</div>`; break;
      case 'answer': h += `<div class="ans"><b class="lab" data-i18n="answer">Answer.</b> ${render(b.blocks, { flat: true })}</div>`; break;
      case 'check': h += `<div class="chk"><b class="lab" data-i18n="check">Check.</b> ${render(b.blocks, { flat: true })}</div>`; break;
      case 'box': h += `<div class="box">${b.title ? `<b class="lab">${b.title}</b> ` : ''}${render(b.blocks, { flat: true })}</div>`; break;
      case 'note': if (o.notes === 'inline') h += noteHtml(b); else if (!o.notes) throw new ContentError('a note is not allowed here', b.n); break;
      case 'out': case 'ask': case 'answers': if (!o.skip || !o.skip.includes(b.t)) throw new ContentError('"' + b.t + '" is not allowed here', b.n); break;
      default: throw new ContentError('unknown block ' + b.t, b.n);
    }
  }
  return h;
}

// ---------- files ----------
function frontMatter(text, name) {
  const lines = text.replace(/\r\n?/g, '\n').split('\n');
  if (lines[0].trim() !== '---') throw new ContentError(name + ': the file must start with a front matter block ("---")', 1);
  const fm = {}; let i = 1;
  for (; i < lines.length && lines[i].trim() !== '---'; i++) {
    if (!lines[i].trim()) continue;
    const m = lines[i].match(/^([A-Za-z]\w*):\s*(.*)$/);
    if (!m) throw new ContentError('front matter line is not "key: value": ' + lines[i], i + 1);
    fm[m[1]] = m[2].trim();
  }
  if (i >= lines.length) throw new ContentError('front matter is not closed with "---"', 1);
  const body = lines.slice(i + 1).map((s, k) => ({ s, n: i + 2 + k }));
  return { fm, body };
}

function splitBy(body, level) {
  // returns { pre: lines before the first heading, parts: [{title, n, lines}] }
  const mark = '#'.repeat(level) + ' ';
  const pre = []; const parts = []; let cur = null; let fence = false, math = false;
  for (const L of body) {
    const tr = L.s.trim();
    if (tr.startsWith('$$')) { if (!(tr.length > 4 && tr.endsWith('$$'))) math = !math; }
    else if (math && tr.endsWith('$$')) math = false;
    if (!math && !fence && L.s.startsWith(mark)) { cur = { title: L.s.slice(mark.length).trim(), n: L.n, lines: [] }; parts.push(cur); continue; }
    (cur ? cur.lines : pre).push(L);
  }
  return { pre, parts };
}

const need = (fm, keys, name) => { for (const k of keys) if (!fm[k]) throw new ContentError(`${name}: front matter needs "${k}"`); };

function parseExample(fm, body, name) {
  need(fm, ['chapter', 'number', 'title'], name);
  const { pre, parts } = splitBy(body, 2);
  if (pre.some((l) => l.s.trim())) throw new ContentError('text before the first "## " heading', pre.find((l) => l.s.trim()).n);
  const ex = { kind: 'example', id: 'ex-' + fm.number.replace('.', '-'), ch: +fm.chapter, num: fm.number, title: inline(fm.title), exam: fm.exam ? inline(fm.exam) : '',
    tags: fm.tags ? fm.tags.split('|').map((x) => inline(x.trim())).filter(Boolean) : [], pages: fm.pages || '', problem: '', figs: [], rows: [] };
  let stepSeen = 0;
  for (const p of parts) {
    const blocks = parseBlocks(p.lines);
    const figs = []; const walk = (bs) => bs.forEach((b) => { if (b.t === 'figure') figs.push(b.num); if (b.blocks) walk(b.blocks); }); walk(blocks);
    figs.forEach((f) => { if (!ex.figs.includes(f)) ex.figs.push(f); });
    if (/^problem$/i.test(p.title)) {
      if (ex.problem) throw new ContentError('two "## Problem" sections', p.n);
      ex.problem = render(blocks, { notes: 'drop' }); ex.problemNotes = blocks.filter((b) => b.t === 'note').map(noteHtml);
      continue;
    }
    const row = { type: 'other', title: inline(p.title, p.n), html: '', notes: [], refs: [], out: [], asks: [] };
    let m;
    if (/^physical picture$/i.test(p.title)) { row.type = 'picture'; row.title = ''; }
    else if (/^plan$/i.test(p.title)) { row.type = 'plan'; row.title = ''; }
    else if (/^interpretation$/i.test(p.title)) { row.type = 'interp'; row.title = ''; }
    else if ((m = p.title.match(/^Step\s+(\d+[a-z]?)\s*(?:—|–|-|:)\s*(.+)$/))) { row.type = 'step'; row.n = m[1]; row.title = inline(m[2], p.n); stepSeen++; }
    else if (/^Step\b/i.test(p.title)) throw new ContentError('a step heading must read "## Step 3 — Title"', p.n);
    for (const b of blocks) {
      if (b.t === 'note') (b.kind === 'textbook' ? row.refs : row.notes).push(noteHtml(b));
      else if (b.t === 'out') b.blocks.forEach((x) => { if (x.t === 'p' || x.t === 'math') row.out.push(x.t === 'p' ? x.html : `<d-m>${esc(x.tex)}</d-m>`); else if (x.t === 'ul' || x.t === 'ol') row.out.push(...x.items); else throw new ContentError('an "out" block holds short lines only', x.n); });
      else if (b.t === 'ask') row.asks.push({ label: b.label, value: b.value, shown: b.shown, unit: b.unit, tol: b.tol });
    }
    row.html = render(blocks.filter((b) => !['note', 'out', 'ask'].includes(b.t)), {});
    ex.rows.push(row);
  }
  if (!ex.problem) throw new ContentError(name + ': no "## Problem" section');
  if (!stepSeen) throw new ContentError(name + ': no "## Step n — title" section');
  return ex;
}

function parseItems(fm, body, name, kind) {
  need(fm, ['chapter'], name);
  const { pre, parts } = splitBy(body, 1);
  const out = { kind, ch: +fm.chapter, intro: render(parseBlocks(pre), { notes: 'inline' }), items: [] };
  for (const p of parts) {
    const blocks = parseBlocks(p.lines);
    if (kind === 'practice') {
      const m = p.title.match(/^Practice Problem\s+(\d+)\.(\d+)\s*(?:—|–|-|:)?\s*(.*)$/);
      if (!m) throw new ContentError('a practice item must be headed "# Practice Problem 2.1 — Title"', p.n);
      const ans = blocks.filter((b) => b.t === 'answers');
      if (ans.length !== 1) throw new ContentError('Practice Problem ' + m[1] + '.' + m[2] + ' needs exactly one "::: answers" block', p.n);
      const figs = blocks.filter((b) => b.t === 'figure').map((b) => b.num);
      out.items.push({ kind: 'practice', id: `pp-${m[1]}-${m[2]}`, ch: +m[1], num: `${m[1]}.${m[2]}`, title: inline(m[3], p.n), figs,
        html: render(blocks.filter((b) => !['answers', 'ask'].includes(b.t)), { notes: 'inline' }),
        answers: render(ans[0].blocks, { notes: 'inline' }),
        asks: blocks.filter((b) => b.t === 'ask').map((b) => ({ label: b.label, value: b.value, shown: b.shown, unit: b.unit, tol: b.tol })) });
    } else {
      const m = p.title.match(/^\(([a-z]+)\)\s+(.+)$/);
      if (!m) throw new ContentError('a short question must be headed "# (a) Question text"', p.n);
      out.items.push({ kind: 'short', id: `sq-${fm.chapter}-${m[1]}`, ch: +fm.chapter, letter: m[1], q: inline(m[2], p.n), a: render(blocks, { notes: 'inline' }) });
    }
  }
  if (!out.items.length) throw new ContentError(name + ': no items');
  return out;
}

function parseSections(fm, body, name, kind) {
  const { pre, parts } = splitBy(body, 2);
  const out = { kind, ch: fm.chapter ? +fm.chapter : 0, title: fm.title ? inline(fm.title) : '', sections: [], figs: [] };
  if (pre.some((l) => l.s.trim())) throw new ContentError('text before the first "## " heading', pre.find((l) => l.s.trim()).n);
  for (const p of parts) {
    const blocks = parseBlocks(p.lines);
    const walk = (bs) => bs.forEach((b) => { if (b.t === 'figure' && !out.figs.includes(b.num)) out.figs.push(b.num); if (b.blocks) walk(b.blocks); }); walk(blocks);
    out.sections.push({ title: inline(p.title, p.n), raw: p.title, html: render(blocks, { notes: 'inline' }) });
  }
  if (kind === 'chapter') {
    need(fm, ['chapter', 'title'], name);
    const want = ['Intro', 'What you must know', 'How this chapter is examined', 'Key takeaways'];
    const got = out.sections.map((s) => s.raw);
    if (want.join('|') !== got.join('|')) throw new ContentError(`${name}: a chapter file has exactly the sections ${want.map((w) => '"## ' + w + '"').join(', ')} in this order (found: ${got.join(', ')})`);
  }
  return out;
}

export function parseFile(text, name) {
  const { fm, body } = frontMatter(text, name);
  switch (fm.kind) {
    case 'example': return parseExample(fm, body, name);
    case 'practice': return parseItems(fm, body, name, 'practice');
    case 'short': return parseItems(fm, body, name, 'short');
    case 'chapter': return parseSections(fm, body, name, 'chapter');
    case 'front': case 'formulas': return parseSections(fm, body, name, fm.kind);
    default: throw new ContentError(name + ': front matter "kind" must be example, practice, short, chapter, front or formulas');
  }
}

// every piece of TeX in a parsed object, for validation: [{tex, display}]
export function texOf(html) {
  const out = []; const re = /<(i-m|d-m)>([\s\S]*?)<\/\1>/g; let m;
  const un = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
  while ((m = re.exec(html))) out.push({ tex: un(m[2]), display: m[1] === 'd-m' });
  return out;
}
export function allHtml(obj) {
  const acc = [];
  const walk = (v) => { if (typeof v === 'string') acc.push(v); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
  walk(obj); return acc.join('\n');
}
