"""שאלות ההבהרה המאוחדות על נייר המכתבים של HOT (לוגו בכותרת, כתובת בתחתית).

תבנית: tenders/playbook/templates/נייר_מכתבים_HOT.docx (הומרה מ-"שאלות_הבהרה_ב_WORD_למכרזים.doc", 24.12.2026).
תוכן: questions-merged.json – אותו תוכן כמו שאלות_הבהרה_מאוחד_מכרז_74-26_דימונה.docx, בלי שינוי.
פורמט המכרז (מסמך א' 4.1–4.2): מס"ד | מס' עמוד | פרק וסעיף רלבנטיים | נוסח השאלה + פרטי איש קשר.

הרצה: python3 questions-letterhead-build.py <out.docx>
"""
import copy
import json
import os
import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Twips

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '..', 'playbook', 'templates', 'נייר_מכתבים_HOT.docx')
Q = json.load(open(os.path.join(HERE, 'questions-merged.json'), encoding='utf-8'))
CONTACT = ['שם איש הקשר: Itamar Venden', 'דואר אלקטרוני: Itamar.venden@hot.net.il']
FONT = 'Arial'
WIDTHS = [800, 950, 1950, 4606]  # טוויפס; רוחב הטקסט בתבנית: 11906 − 2×1800 = 8306


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def rtl_par(p, align='right', after=40):
    pPr = p._p.get_or_add_pPr()
    for t in ('w:bidi', 'w:jc', 'w:spacing'):
        for old in pPr.findall(qn(t)):
            pPr.remove(old)
    pPr.append(el('w:bidi'))
    pPr.append(el('w:spacing', **{'w:before': '0', 'w:after': str(after)}))
    pPr.append(el('w:jc', **{'w:val': align}))


def run(p, text, bold=False, size=10, color=None):
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    rPr = r._r.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    rPr.append(el('w:szCs', **{'w:val': str(size * 2)}))
    if bold:
        rPr.append(el('w:bCs'))
    if color:
        rPr.append(el('w:color', **{'w:val': color}))
    rPr.append(el('w:rtl'))
    return r


def para(container, text, bold=False, size=10, align='right', after=40, color=None):
    p = container.add_paragraph()
    rtl_par(p, align, after)
    if text:
        run(p, text, bold, size, color)
    return p


def set_cell(cell, lines, width, bold=False, fill=None, white=False, align='right'):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(el('w:tcW', **{'w:w': str(width), 'w:type': 'dxa'}))
    if fill:
        tcPr.append(el('w:shd', **{'w:val': 'clear', 'w:color': 'auto', 'w:fill': fill}))
    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
    for line in (lines if isinstance(lines, list) else [lines]):
        para(cell, line, bold=bold, size=9, align=align, after=20, color='FFFFFF' if white else None)


def main(out):
    doc = Document(TEMPLATE)
    body = doc.element.body
    for p in list(doc.paragraphs):  # גוף התבנית ריק – מנקים ושומרים את sectPr (כותרת ותחתית)
        body.remove(p._p)

    para(doc, 'לכבוד: עיריית דימונה – מנהל מחלקת הרכש', bold=True, size=11)
    para(doc, 'הנדון: מכרז פומבי מס\' 74/26 לאספקת רישיונות ושירות תמיכה למוצרי Office 365 עבור עיריית דימונה – שאלות הבהרה',
         bold=True, size=11, after=120)
    para(doc, 'בהתאם לסעיף 4 למסמך א\', להלן שאלות ההבהרה:', after=120)

    t = doc.add_table(rows=1 + len(Q), cols=4)
    tblPr = t._tbl.tblPr
    tblPr.append(el('w:bidiVisual'))
    tblPr.append(el('w:tblW', **{'w:w': str(sum(WIDTHS)), 'w:type': 'dxa'}))
    tblPr.append(el('w:tblLayout', **{'w:type': 'fixed'}))
    borders = el('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        borders.append(el(f'w:{side}', **{'w:val': 'single', 'w:sz': '4', 'w:space': '0', 'w:color': '808080'}))
    tblPr.append(borders)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), WIDTHS):
        gc.set(qn('w:w'), str(w))
    for i, c in enumerate(t.columns):
        c.width = Twips(WIDTHS[i])

    hdr = t.rows[0]
    hdr._tr.get_or_add_trPr().append(el('w:tblHeader'))
    for i, h in enumerate(['מס"ד', 'מס\' עמוד', 'פרק וסעיף רלבנטיים', 'נוסח השאלה']):
        set_cell(hdr.cells[i], h, WIDTHS[i], bold=True, fill='1F4E79', white=True, align='center')
    for k, q in enumerate(Q):
        cells = t.rows[k + 1].cells
        set_cell(cells[0], f'{k + 1}.', WIDTHS[0], align='center')
        set_cell(cells[1], q['page'], WIDTHS[1], align='center')
        set_cell(cells[2], q['sec'], WIDTHS[2])
        set_cell(cells[3], q['q'], WIDTHS[3])

    para(doc, '', after=120)
    para(doc, 'פרטי איש קשר מטעם המציע (סעיף 4.2):', bold=True)
    for c in CONTACT:
        para(doc, c)

    # sectPr חייב להיות האלמנט האחרון בגוף
    sect = body.find(qn('w:sectPr'))
    body.remove(sect)
    body.append(sect)
    doc.save(out)
    print('written', len(Q))


if __name__ == '__main__':
    main(sys.argv[1])
