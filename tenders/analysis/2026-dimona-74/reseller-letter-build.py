"""מכתב אישור משווק מורשה (הוט מאשרת את נמבוס כספק ה-CSP, בחתימה נגדית של נמבוס) – עיריית דימונה, מכרז 74/26.

לפי סעיף 4.8 במכרז ותשובת הבהרה 37 (30.12.2026): אישור ממפיץ CSP מורשה עומד בתנאי 1.1.2,
בתנאי שהמציע הוא שנותן את שירותי התמיכה.
תבנית: tenders/playbook/templates/נייר_מכתבים_HOT_Cybiz.docx (לוגו HOT business + Cybiz, 31.12.2026).

הרצה: python3 reseller-letter-build.py <out.docx>
"""
import os
import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '..', 'playbook', 'templates', 'נייר_מכתבים_HOT_Cybiz.docx')
FONT = 'Arial'


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def para(doc, parts, align='right', after=120, indent=None):
    """parts: str או רשימת (טקסט, מודגש)."""
    if isinstance(parts, str):
        parts = [(parts, False)]
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    for t in ('w:bidi', 'w:jc', 'w:spacing', 'w:ind'):
        for old in pPr.findall(qn(t)):
            pPr.remove(old)
    pPr.append(el('w:bidi'))
    pPr.append(el('w:spacing', **{'w:before': '0', 'w:after': str(after), 'w:line': '300', 'w:lineRule': 'auto'}))
    if indent:
        pPr.append(el('w:ind', **{'w:right': str(indent), 'w:hanging': '360'}))
    pPr.append(el('w:jc', **{'w:val': align}))
    for text, bold in parts:
        r = p.add_run(text)
        r.font.name, r.font.size, r.font.bold = FONT, Pt(11), bold
        rPr = r._r.get_or_add_rPr()
        rf = rPr.find(qn('w:rFonts'))
        for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
            rf.set(qn(a), FONT)
        rPr.append(el('w:szCs', **{'w:val': '22'}))
        if bold:
            rPr.append(el('w:bCs'))
        rPr.append(el('w:rtl'))
    return p


def main(out):
    doc = Document(TEMPLATE)
    body = doc.element.body
    for p in list(doc.paragraphs):
        body.remove(p._p)

    para(doc, 'תאריך: ____________', after=240)
    para(doc, [('לכבוד', True)], after=0)
    para(doc, 'ועדת המכרזים', after=0)
    para(doc, 'עיריית דימונה', after=200)
    para(doc, 'א.ג.נ.,', after=200)
    para(doc, [('הנדון: מכרז 74/26 – אישור משווק מורשה', True)], after=240)
    para(doc, [('אנו, ', False), ('הוט טלקום שותפות מוגבלת (550215255)', True),
               (', מאשרים כי NIMBUS I.P. (ISRAEL) LTD (ח.פ. 514684125), חברה קשורה להוט, היא ספק ה-CSP המורשה '
                'של Microsoft (Partner ID: 6637276) שבאמצעותו אנו רוכשים ומשווקים את רישיונות Microsoft 365, '
                'לרבות כל המוצרים הנדרשים במכרז.', False)], align='both', after=120)
    para(doc, 'ההתקשרות מול העירייה ושירותי התמיכה יינתנו על ידינו בלבד, לכל תקופת ההתקשרות, '
              'לרבות תקופות האופציה.', align='both', after=360)
    para(doc, 'בכבוד רב,', after=0)
    para(doc, '', after=0)
    para(doc, [('הוט טלקום שותפות מוגבלת', True)], after=240)
    para(doc, 'שם החותם: ______________________     תפקיד: ______________________', after=200)
    para(doc, 'חתימה וחותמת: ______________________', after=480)
    para(doc, [('אישור ספק ה-CSP: ', True), ('אנו מאשרים את האמור לעיל.', False)], after=120)
    para(doc, [('NIMBUS I.P. (ISRAEL) LTD', True), ('     שם וחתימה: ______________________', False)], after=0)

    sect = body.find(qn('w:sectPr'))
    body.remove(sect)
    body.append(sect)
    doc.save(out)
    print('written')


if __name__ == '__main__':
    main(sys.argv[1])
