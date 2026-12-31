"""מכתב אישור משווק מורשה (נמבוס כספק CSP עקיף) – עיריית דימונה, מכרז 74/26.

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
    para(doc, [('הנדון: מכרז פומבי מס\' 74/26 לאספקת רישיונות ושירות תמיכה למוצרי Office 365 עבור עיריית דימונה – '
                'אישור משווק מורשה של Microsoft', True)], after=240)
    items = [
        [('NIMBUS I.P. (ISRAEL) LTD, ח.פ. ____________ (להלן: "נמבוס"), היא שותפה של חברת Microsoft בתוכנית '
          'Cloud Solution Provider (CSP) כספק עקיף (Indirect Provider), Partner ID: 6637276.', False)],
        [('הרינו לאשר כי ', False), ('הוט טלקום שותפות מוגבלת, מס\' שותפות 550215255', True),
         (' (להלן: "המציע"), היא משווק מורשה (Indirect Reseller) של מוצרי Microsoft בתוכנית CSP, באמצעות נמבוס, '
          'Partner ID של המציע: ____________.', False)],
        [('המציע מורשה לשווק, למכור ולתת שירות לרישיונות Microsoft, ובכלל זה Microsoft 365 Business Standard, וכן '
          'למוצרים הנדרשים במכרז: Exchange Online (Plan 1), Microsoft 365 Business Premium, Microsoft 365 Business '
          'Standard, Microsoft 365 Copilot Business, Power BI Premium Per User ו-Power BI Pro.', False)],
        [('ההרשאה בתוקף במועד הגשת ההצעות למכרז, ובידי המציע לספק את הרישיונות ואת השירותים נשוא המכרז במשך כל '
          'תקופת ההתקשרות, לרבות תקופות האופציה.', False)],
        [('הרישיונות יירכשו על ידי המציע באמצעות נמבוס. ההתקשרות עם עיריית דימונה ושירותי התמיכה יינתנו על ידי המציע.', False)],
    ]
    for k, parts in enumerate(items, 1):
        para(doc, [(f'{k}.  ', False)] + parts, align='both', indent=360)
    para(doc, 'בכבוד רב,', after=0)
    para(doc, '', after=0)
    para(doc, [('NIMBUS I.P. (ISRAEL) LTD', True)], after=360)
    para(doc, 'שם החותם: ______________________     תפקיד: ______________________', after=240)
    para(doc, 'חתימה וחותמת: ______________________', after=0)

    sect = body.find(qn('w:sectPr'))
    body.remove(sect)
    body.append(sect)
    doc.save(out)
    print('written')


if __name__ == '__main__':
    main(sys.argv[1])
