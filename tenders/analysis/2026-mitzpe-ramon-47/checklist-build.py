"""רשימת ביצוע להגשה – מועצה מקומית מצפה רמון, מכרז 47/2026 (הגשה ידנית, עותק אחד, תיבת המכרזים).
סדר המסמכים בהגשה (9.1): טופס א', המסמכים המצורפים, נספח ב', נספח א'1.

הרצה: python3 checklist-build.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
"""
import sys
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT = sys.argv[1]
F = 'Arial'
TITLE, BOLD, BLUE = Font(name=F, bold=True, size=14), Font(name=F, bold=True), Font(name=F, color='0000FF')
HDR, HFILL, YEL = Font(name=F, bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F4E79'), PatternFill('solid', fgColor='FFF2CC')
SEC = PatternFill('solid', fgColor='D9E2F3')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
WRAP = Alignment(wrap_text=True, vertical='top', horizontal='right')
CEN = Alignment(horizontal='center', vertical='top', wrap_text=True)
D = lambda d, m, y=2026: date(y, m, d)

# (מסמך, מקור, חובה במערכת, פעולה, אחראי, מה יש היום, תאריך יעד, סטטוס, הערות)

# (מסמך, מקור, חובה, פעולה, אחראי, מה יש היום, תאריך יעד, סטטוס, הערות)
Y = 2027
SECTIONS = [
    ('א. החלטות מקדימות ושאלות הבהרה', [
        ('בחירת הישות המגישה (זו שעל שמה Partner ID 6637276)', 'סעיפים 5.1.2, 5.1.4, 5.11', '—', 'החלטה', 'מחלקת המכרזים + רישוי', 'מסמכים מפוצלים: הוט טלקום בע"מ / שותפות מוגבלת', D(29, 12), 'לא בוצע', 'כל המסמכים על שם הישות הזו'),
        ('בירור תנאי סף: CSP + 2 לקוחות Microsoft 365 ל-12 חודשים', '5.11–5.12; טופס א\' 4', '—', 'בירור', 'רישוי + מכירות', 'CSP – קיים (6637276); לקוחות – לא ידוע', D(29, 12), 'לא בוצע', 'אם לא מתקיים – לא מגישים'),
        ('בדיקת אתר המועצה: מודעת פרסום, דמי השתתפות, הודעות', '—', '—', 'בדיקה', 'מחלקת המכרזים', 'מודעת הפרסום לא התקבלה', D(24, 12), 'לא בוצע', 'mitzpe-ramon.muni.il'),
        ('שליחת שאלות ההבהרה (Word) ל-eranz@MZP.org.il + וידוא קבלה', '8.1–8.2', 'כן', 'שליחה', 'מחלקת המכרזים', 'קובץ מוכן (20 שאלות)', D(5, 1, Y), 'לא בוצע', 'מועד אחרון: 6.1.2027 (אין שעה)'),
        ('הורדת התשובות מאתר המועצה ועדכון המודל', '8.4', 'כן', 'מעקב', 'מחלקת המכרזים + כספים', '—', D(14, 1, Y), 'לא בוצע', 'לחתום ולצרף להצעה'),
        ('החלטת Go / No-Go ומחיר סופי', 'מודל', '—', 'החלטה', 'הנהלה + מחלקת המכרזים', '—', D(19, 1, Y), 'לא בוצע', ''),
    ]),
    ('ב. טופס א\' – הצעת המציע (ראשון במעטפה)', [
        ('טופס א\' – פרטי המציע, חתום ומאומת בעו"ד', '5.12.2; 9.1', 'כן', 'מילוי + חתימה + עו"ד', 'מחלקת המכרזים', '—', D(17, 1, Y), 'לא בוצע', ''),
        ('טבלת ניסיון בטופס א\' סעיף 4 – 2 לקוחות, אנשי קשר', 'טופס א\' 4', 'כן', 'מילוי', 'מכירות וניהול לקוח', 'לא ידוע', D(14, 1, Y), 'לא בוצע', 'סתירה מול 5.12.1 – שאלה 4'),
    ]),
    ('ג. מסמכים מצורפים (סעיף 5.12)', [
        ('אישור ניהול ספרים', '5.12.3', 'כן', 'הפקה', 'כספים', 'חסר', D(14, 1, Y), 'לא בוצע', ''),
        ('נסח חברה / שותפות עדכני', '5.12.4', 'כן', 'הפקה', 'מחלקת המכרזים', 'נסח הוט טלקום בע"מ – לעדכן', D(17, 1, Y), 'לא בוצע', 'על שם הישות המגישה'),
        ('תעודת עוסק מורשה', '5.12.5', 'כן', 'הפקה', 'כספים', 'חסר', D(14, 1, Y), 'לא בוצע', ''),
        ('רישיון עסק (ככל שנדרש)', '5.12.6', 'לא', 'בדיקה', 'מחלקת המכרזים', '—', D(14, 1, Y), 'לא בוצע', 'כנראה לא רלוונטי'),
        ('אסמכתת שותף CSP של Microsoft', '5.12.8', 'כן', 'הפקה', 'רישוי Microsoft ו-CSP', 'Partner ID 6637276', D(14, 1, Y), 'לא בוצע', 'Partner Center / אישור מפיץ'),
        ('העתק עדכני של סוגי רישיונות Microsoft המבוקשים', '5.12.9', 'כן', 'הפקה', 'רישוי Microsoft ו-CSP', 'לא ברור מה נדרש', D(14, 1, Y), 'לא בוצע', 'שאלת הבהרה 5'),
    ]),
    ('ד. נספח ב\' ונספח א\'1', [
        ('נספח ב\' – הצהרת המציע, מאומת בעו"ד', '5.12.7; 9.1', 'כן', 'חתימה + עו"ד', 'מחלקת המכרזים', '—', D(17, 1, Y), 'לא בוצע', ''),
        ('נספח א\'1 – הצעת מחיר: מחיר חודשי ל-5 פריטים, במילים ובספרות', '9.1; 6', 'כן', 'מילוי + חתימה', 'כספים + מחלקת המכרזים', '—', D(20, 1, Y), 'לא בוצע', 'המילים גוברות'),
    ]),
    ('ה. סגירה ומסירה', [
        ('חתימה על כל דפי מסמכי המכרז, החוזה והתשובות להבהרות', '10; 8.4', 'כן', 'חתימה', 'מחלקת המכרזים', '—', D(20, 1, Y), 'לא בוצע', ''),
        ('בדיקה: אין מסמכים שלא התבקשו (9.3); סדר לפי 9.1', '9.1–9.3', 'כן', 'בדיקה', 'מחלקת המכרזים', '—', D(20, 1, Y), 'לא בוצע', ''),
        ('מעטפה סגורה, עליה רק "מכרז מס\' 47/2026"', '10', 'כן', 'סגירה', 'מחלקת המכרזים', '—', D(20, 1, Y), 'לא בוצע', 'עותק אחד'),
        ('מסירה ידנית לתיבת המכרזים, רח\' נחל סלעית 2א\', מצפה רמון', '10', 'כן', 'מסירה', 'מחלקת המכרזים', '—', D(21, 1, Y), 'לא בוצע', 'מועד אחרון: 24.1.2027 14:00'),
    ]),
]

wb = Workbook()
ws = wb.active
ws.title = 'רשימת ביצוע'
ws.sheet_view.rightToLeft = True
heads = [('#', 5), ('מסמך / משימה', 46), ('מקור', 22), ('חובה', 13), ('פעולה', 16), ('אחראי', 20), ('מה יש היום', 28),
         ('תאריך יעד', 12), ('סטטוס', 12), ('תאריך ביצוע', 12), ('מצב מול היעד', 16), ('הערות', 34)]
ws['A1'] = 'מצפה רמון 47/2026 – רשימת ביצוע להגשה (בוצע / לא בוצע)'
ws['A1'].font = TITLE
ws['A2'] = 'הגשה: 24.1.2027 עד 14:00 – מסירה ידנית, עותק אחד | צהוב = לעדכון (סטטוס ותאריך ביצוע)'
ws['A2'].font = Font(name=F, color='C00000')
for i, (t, w) in enumerate(heads):
    c = ws.cell(row=4, column=1 + i, value=t)
    c.font, c.fill, c.border, c.alignment = HDR, HFILL, BOX, Alignment(wrap_text=True, horizontal='center', vertical='center')
    ws.column_dimensions[c.column_letter].width = w
ws.row_dimensions[4].height = 32
dv = DataValidation(type='list', formula1='"בוצע,בטיפול,לא בוצע"', allow_blank=False)
ws.add_data_validation(dv)
r, n, first, data_rows = 5, 0, 5, []
for title, items in SECTIONS:
    ws.cell(row=r, column=1, value=title).font = BOLD
    for col in range(1, 13):
        ws.cell(row=r, column=col).fill = SEC
        ws.cell(row=r, column=col).border = BOX
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=12)
    r += 1
    for (doc, src, req, act, owner, have, due, st, note) in items:
        n += 1
        vals = [n, doc, src, req, act, owner, have, due, st, None, None, note]
        for i, v in enumerate(vals):
            c = ws.cell(row=r, column=1 + i, value=v)
            c.border, c.alignment = BOX, (CEN if i in (0, 3, 7, 8, 9, 10) else WRAP)
        ws.cell(row=r, column=8).number_format = 'dd/mm/yyyy'
        for col in (9, 10):
            ws.cell(row=r, column=col).fill = YEL
            ws.cell(row=r, column=col).font = BLUE
        ws.cell(row=r, column=10).number_format = 'dd/mm/yyyy'
        ws.cell(row=r, column=11, value=f'=IF(I{r}="בוצע","בוצע",IF(TODAY()>H{r},"באיחור",IF(H{r}-TODAY()<=3,"קרוב ליעד","בזמן")))')
        dv.add(f'I{r}')
        ws.row_dimensions[r].height = 30
        data_rows.append(r)
        r += 1
last = r - 1
rng_i, rng_k = f'I{first}:I{last}', f'K{first}:K{last}'
for txt, fc, bg, rng, col in [('בוצע', '006100', 'C6EFCE', rng_i, 'I'), ('בטיפול', '9C5700', 'FFEB9C', rng_i, 'I'), ('לא בוצע', '9C0006', 'FFC7CE', rng_i, 'I'),
                              ('בוצע', '006100', 'C6EFCE', rng_k, 'K'), ('קרוב ליעד', '9C5700', 'FFEB9C', rng_k, 'K'), ('באיחור', 'FFFFFF', 'C00000', rng_k, 'K')]:
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{col}{first}="{txt}"'], stopIfTrue=True,
                                                   font=Font(name=F, bold=True, color=fc), fill=PatternFill('solid', fgColor=bg)))
ws.freeze_panes = 'C5'

s = wb.create_sheet('סיכום')
s.sheet_view.rightToLeft = True
s.column_dimensions['A'].width = 34
s.column_dimensions['B'].width = 14
s['A1'] = 'סיכום מצב ההגשה'
s['A1'].font = TITLE
R = "'רשימת ביצוע'!"
summ = [
    ('סה"כ משימות', f'=COUNTA({R}I{first}:I{last})', '0'),
    ('בוצע', f'=COUNTIF({R}I{first}:I{last},"בוצע")', '0'),
    ('בטיפול', f'=COUNTIF({R}I{first}:I{last},"בטיפול")', '0'),
    ('לא בוצע', f'=COUNTIF({R}I{first}:I{last},"לא בוצע")', '0'),
    ('אחוז השלמה', '=IF(B3>0,B4/B3,0)', '0%'),
    ('באיחור', f'=COUNTIF({R}K{first}:K{last},"באיחור")', '0'),
    ('קרוב ליעד (עד 3 ימים)', f'=COUNTIF({R}K{first}:K{last},"קרוב ליעד")', '0'),
    ('ימים עד ההגשה (24.1.2027)', '=DATE(2027,1,24)-TODAY()', '0'),
    ('ימים עד שאלות ההבהרה (6.1.2027)', '=MAX(0,DATE(2027,1,6)-TODAY())', '0'),
]
for i, (lab, f_, fmt) in enumerate(summ):
    rr = 3 + i
    s.cell(row=rr, column=1, value=lab).font = BOLD
    c = s.cell(row=rr, column=2, value=f_)
    c.number_format, c.border = fmt, BOX
s.cell(row=13, column=1, value='שורה תחתונה').font = BOLD
s.cell(row=13, column=2, value='=IF(B8>0,"באיחור – "&B8&" משימות",IF(B4=B3,"מוכן להגשה","בתהליך"))').font = BOLD
for txt, fc, bg in [('מוכן', '006100', 'C6EFCE'), ('בתהליך', '9C5700', 'FFEB9C'), ('באיחור', 'FFFFFF', 'C00000')]:
    s.conditional_formatting.add('B13', FormulaRule(formula=[f'LEFT(B13,{len(txt)})="{txt}"'], stopIfTrue=True,
                                                    font=Font(name=F, bold=True, color=fc), fill=PatternFill('solid', fgColor=bg)))
s.column_dimensions['B'].width = 24


wb.save(OUT)
print('saved', OUT)
