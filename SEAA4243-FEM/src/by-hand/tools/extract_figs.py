#!/usr/bin/env python3
"""Extract the numbered figures of the draft book as vector SVG.

    python3 tools/extract_figs.py <book.pdf> [--only 2.2,3.4] [--sheets <dir>]

For every caption "Figure c.n" the figure's box is found on its page (the drawings and the small
labels between the body text above and the caption), everything outside the box is removed from a
copy of the page, and the page is written as SVG with the text as outlines, so that the figure
looks exactly as in the book on every device. Boxes that the rule gets wrong are given by hand in
figs/overrides.json ({"2.1": {"page": 24, "bbox": [x0, y0, x1, y1]}}, PDF points, page from 1).
A drawing of the book that has no figure number (a sketch in the margin) is added there too, under the
name "S<pdf page><letter>" with its printed caption: {"S59a": {"page": 59, "bbox": [...], "caption": "..."}}.
Writes figs/fig-c-n.svg and figs/figs.json (number, caption, page, box). The PDF itself is not
part of the repository. Needs PyMuPDF (a build-time tool only; nothing of it is shipped).
"""
import json, os, re, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(HERE, '..', 'figs')
SUBCAP_ZONE = 38.0  # sub-caption lines lie within this distance above the caption
BODY_MIN = 8.6      # a text line of this size or larger is body text, a caption or a table, not a figure label


def column(pno, page):
    """Main text column of a page (the outer margin holds the side notes)."""
    return (54.0, 412.0) if pno % 2 == 1 else (183.0, 542.0)


def lines_of(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            out.append({'bbox': pymupdf.Rect(l['bbox']), 'size': max(s['size'] for s in sp), 'font': sp[0]['font'],
                        'text': ''.join(s['text'] for s in l['spans']).strip()})
    return out


def find_captions(doc):
    caps = []
    for pi, page in enumerate(doc):
        ls = lines_of(page)
        for i, l in enumerate(ls):
            m = re.match(r'^Figure (\d+)\.(\d+)$', l['text'])
            if m and l['font'].startswith('NimbusSanL-Bold'):
                # caption text: the lines to the right of the label and the lines that continue below it
                y0, y1 = l['bbox'].y0, l['bbox'].y1
                parts = [k for k in ls if k is not l and k['bbox'].x0 > l['bbox'].x1 - 1 and abs(k['bbox'].y0 - y0) < 4]
                first = sorted(parts, key=lambda k: k['bbox'].x0)
                txt = ' '.join(k['text'] for k in first)
                x_txt = min([k['bbox'].x0 for k in first], default=l['bbox'].x1)
                yy = y1
                while True:
                    nxt = [k for k in ls if 0 <= k['bbox'].y0 - yy < 5 and abs(k['bbox'].x0 - x_txt) < 3 and 8.6 < k['size'] < 10 and k['font'].startswith('URWPalladioL')]
                    if not nxt:
                        break
                    txt += ' ' + nxt[0]['text']; yy = nxt[0]['bbox'].y1
                caps.append({'num': f'{m.group(1)}.{m.group(2)}', 'page': pi + 1, 'y': y0, 'caption': re.sub(r'\s+', ' ', txt).strip()})
    return caps


def auto_bbox(page, pno, cap_y):
    x0c, x1c = column(pno, page)
    ls = [l for l in lines_of(page) if l['bbox'].y0 > 50]          # without the running head
    def is_body(l):
        if l['bbox'].y1 > cap_y + 1 or not (l['bbox'].x1 > x0c and l['bbox'].x0 < x1c):
            return False
        if l['size'] < BODY_MIN:
            return False
        # sub-captions "(a) ..." sit just above the caption in a size between the labels and the body text
        if l['size'] < 10.2 and l['font'].startswith(('URWPalladioL', 'PazoMath', 'CM')) and l['bbox'].y0 > cap_y - SUBCAP_ZONE:
            return False
        return True
    body = [l for l in ls if is_body(l)]
    top = max([l['bbox'].y1 for l in body], default=52.0)
    band = pymupdf.Rect(x0c - 20, top + 0.5, x1c + 20, cap_y - 1.0)
    u = pymupdf.Rect()
    n = 0
    for g in page.get_drawings():
        r = g['rect']
        if r.y0 >= band.y0 - 0.5 and r.y1 <= band.y1 + 0.5 and r.x1 > band.x0 and r.x0 < band.x1:
            u |= r; n += 1
    for l in ls:
        r = l['bbox']
        if not is_body(l) and r.y0 >= band.y0 - 0.5 and r.y1 <= band.y1 + 0.5 and r.x1 > band.x0 and r.x0 < band.x1:
            u |= r; n += 1
    if n == 0:
        return None
    bb = pymupdf.Rect(u.x0 - 9, u.y0 - 7, u.x1 + 9, u.y1 + 5)
    bb.y0 = max(bb.y0, band.y0); bb.y1 = min(bb.y1, band.y1)
    return bb


def tidy_svg(svg, prefix):
    svg = re.sub(r'<\?xml[^>]*\?>\s*', '', svg)
    svg = re.sub(r'\s+xmlns:inkscape="[^"]*"', '', svg)
    svg = re.sub(r'(<svg[^>]*?)\s+width="[^"]*"\s+height="[^"]*"', r'\1', svg, count=1)
    # ids are per document: prefix them so that many figures can share a page
    ids = set(re.findall(r'\bid="([^"]+)"', svg))
    for i in sorted(ids, key=len, reverse=True):
        svg = svg.replace(f'id="{i}"', f'id="{prefix}{i}"').replace(f'#{i}"', f'#{prefix}{i}"').replace(f'url(#{i})', f'url(#{prefix}{i})')
    # shorter numbers: glyph outlines are in em units (4 decimals), the rest in points (2 decimals)
    def rnd(m):
        s = m.group(0)
        if 'e' in s or 'E' in s:
            return s
        v = float(s)
        out = ('%.4f' % v) if abs(v) < 2 else ('%.2f' % v)
        out = out.rstrip('0').rstrip('.') if '.' in out else out
        if out in ('-0', ''):
            out = '0'
        return out
    svg = re.sub(r'-?\d*\.\d{5,}', rnd, svg)
    svg = re.sub(r'>\s+<', '><', svg)
    return svg.strip()


def extract(pdf, num, pno, bb):
    doc = pymupdf.open(pdf)
    page = doc[pno - 1]
    R = page.rect
    for r in (pymupdf.Rect(0, 0, R.x1, bb.y0), pymupdf.Rect(0, bb.y1, R.x1, R.y1), pymupdf.Rect(0, bb.y0, bb.x0, bb.y1), pymupdf.Rect(bb.x1, bb.y0, R.x1, bb.y1)):
        if r.width > 0 and r.height > 0:
            page.add_redact_annot(r)
    page.apply_redactions(images=2, graphics=1, text=0)   # graphics=1: only what lies wholly outside; the crop hides the rest
    page.set_cropbox(bb)
    svg = page.get_svg_image(text_as_path=True)
    return tidy_svg(svg, 'f' + num.replace('.', '_') + '_')   # "f2_3_" or "fS59a_"


def main():
    pdf = sys.argv[1]
    only = None; sheets = None
    a = sys.argv[2:]
    while a:
        k = a.pop(0)
        if k == '--only': only = set(a.pop(0).split(','))
        elif k == '--sheets': sheets = a.pop(0)
    ov_path = os.path.join(FIGS, 'overrides.json')
    ov = json.load(open(ov_path)) if os.path.exists(ov_path) else {}
    doc = pymupdf.open(pdf)
    caps = find_captions(doc)
    for k, v in ov.items():
        if not any(c['num'] == k for c in caps) and 'caption' in v:
            caps.append({'num': k, 'page': v['page'], 'y': 0, 'caption': v['caption']})
    meta = []
    for c in caps:
        num = c['num']
        o = ov.get(num)
        if o and 'bbox' in o:
            pno = o.get('page', c['page']); bb = pymupdf.Rect(o['bbox'])
        else:
            pno = c['page']; bb = auto_bbox(doc[pno - 1], pno, c['y'])
        if bb is None or bb.height < 12 or bb.width < 30:
            print('NO BOX', num, 'page', pno, file=sys.stderr); continue
        entry = {'num': num, 'caption': c['caption'], 'page': pno, 'bbox': [round(v, 1) for v in bb], 'w': round(bb.width, 1), 'h': round(bb.height, 1), 'auto': not (o and 'bbox' in o)}
        meta.append(entry)
        if only and num not in only:
            continue
        svg = extract(pdf, num, pno, bb)
        name = 'fig-' + num.replace('.', '-')
        open(os.path.join(FIGS, name + '.svg'), 'w').write(svg + '\n')
        if sheets:
            os.makedirs(sheets, exist_ok=True)
            pad = pymupdf.Rect(bb.x0 - 30, bb.y0 - 45, bb.x1 + 30, bb.y1 + 30) & doc[pno - 1].rect
            pix = doc[pno - 1].get_pixmap(clip=pad, dpi=150)
            pix.save(os.path.join(sheets, name + '-context.png'))
    def key(e):
        if not re.match(r'^\d+\.\d+$', e['num']):      # unnumbered margin drawings "S<pdf page><letter>" come last
            return (999, int(re.sub(r'\D', '', e['num']) or 0), e['num'])
        a, b = e['num'].split('.')
        return (int(a), int(b), e['num'])
    meta.sort(key=key)
    if not only:
        json.dump(meta, open(os.path.join(FIGS, 'figs.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(meta), 'figures')


if __name__ == '__main__':
    main()
