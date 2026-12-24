"""רשימת ביצוע להגשה – שנקר, מכרז פומבי 02/2026 (רישיונות Microsoft ושירותים נלווים).
הגשה ידנית, עותק מקור אחד: מעטפה חיצונית בלי סימני זיהוי + "מסמכי הצעה" + "הצעת מחיר" (נספח ג' בלבד).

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
        ('בחירת הישות המגישה (זו שעל שמה Partner ID 6637276)', 'סעיף 3', '—', 'החלטה', 'מחלקת המכרזים + רישוי', 'מסמכים מפוצלים בין הישויות', D(28, 12), 'לא בוצע', 'כל המסמכים על שם הישות הזו'),
        ('בירור 3.2: הרשאה ל-Education ב-CSP; האם נדרש הסכם EES (LSP)', '3.2', '—', 'בירור', 'רישוי Microsoft ו-CSP', 'CSP – קיים (6637276); Education – לא ידוע', D(28, 12), 'לא בוצע', 'חסם אפשרי'),
        ('בירור 3.5: זמינות כל 20 הפריטים (כולל רישיונות שרת, Desktop Education, Student Use Benefit)', '3.5; נספח ג\'', '—', 'בירור', 'רישוי Microsoft ו-CSP', 'לא ידוע', D(28, 12), 'לא בוצע', ''),
        ('בירור 3.4: 3 לקוחות ארגוניים ב-2026 (רישיונות Microsoft + שירותים)', '3.4', '—', 'בירור', 'מכירות וניהול לקוח', 'לא ידוע', D(28, 12), 'לא בוצע', 'אם לא מתקיים – לא מגישים'),
        ('בדיקת אתר שנקר: הודעת הפרסום, עדכונים', '2.6–2.7', '—', 'בדיקה', 'מחלקת המכרזים', 'הודעת הפרסום לא התקבלה', D(27, 12), 'לא בוצע', ''),
        ('שליחת שאלות ההבהרה (Word) ל-shany.simany@shenkar.ac.il + אישור קבלה בדוא"ל חוזר', '2.5', 'כן', 'שליחה', 'מחלקת המכרזים', 'קובץ מוכן (20 שאלות)', D(30, 12), 'לא בוצע', 'מועד אחרון: 31.12.2026 12:00'),
        ('הורדת התשובות מאתר שנקר ועדכון המודל', '2.2, 2.6', 'כן', 'מעקב', 'מחלקת המכרזים + כספים', '—', D(5, 1, Y), 'לא בוצע', 'לחתום ולצרף להצעה (4.6)'),
        ('החלטת Go / No-Go ומחיר סופי', 'מודל', '—', 'החלטה', 'הנהלה + מחלקת המכרזים', '—', D(7, 1, Y), 'לא בוצע', ''),
    ]),
    ('ב. מעטפה "מסמכי הצעה"', [
        ('מסמכי המכרז ונספחיהם (תנאים, א\', ב\', ד\', ה\') – מלאים וחתומים בכל המקומות', '4.1', 'כן', 'חתימה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('נספח ב\' – פרטי המציע + 3 לקוחות 2026 (לקוח, תקופה, תיאור, איש קשר וטלפון)', '4.2; 3.4, 3.6', 'כן', 'מילוי + חתימה', 'מכירות + מחלקת המכרזים', 'לא ידוע', D(6, 1, Y), 'לא בוצע', ''),
        ('אסמכתה להרשאת שיווק מטעם Microsoft', '3.2; נספח ב\' 1', 'כן', 'הפקה', 'רישוי Microsoft ו-CSP', 'Partner ID 6637276', D(6, 1, Y), 'לא בוצע', 'מכתב מפיץ / Partner Center – על שם הישות המגישה'),
        ('תעודת עוסק מורשה / מסמכי התאגדות (נסח עדכני)', '3.1; נספח ה\' 3', 'כן', 'הפקה', 'כספים + מחלקת המכרזים', 'נסח – לעדכן; עוסק מורשה – חסר', D(6, 1, Y), 'לא בוצע', ''),
        ('אישור ניהול ספרים', '3.3', 'כן', 'הפקה', 'כספים', 'חסר', D(6, 1, Y), 'לא בוצע', ''),
        ('אישור ניכוי מס במקור', '3.3', 'כן', 'הפקה', 'כספים', 'יש (שותפות, עד 31.3.2027)', D(6, 1, Y), 'לא בוצע', 'על שם הישות המגישה'),
        ('נספח ד\' – הסכם התקשרות, חתום על ידי מורשי החתימה', '4.4', 'כן', 'חתימה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('נספח ה\' – הצהרות המציע, אישור עו"ד ורשימת מסמכים מסומנת', '4.5, 4.7', 'כן', 'חתימה + עו"ד', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('מסמכי ההבהרות שפורסמו, חתומים', '4.6', 'כן', 'חתימה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('(רשות) סימון סוד מסחרי עם נימוקים', '4.8', 'לא', 'החלטה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', 'רשימת הלקוחות?'),
    ]),
    ('ג. מעטפה "הצעת מחיר"', [
        ('נספח ג\' – מחיר ליחידה ומחיר השוואה ל-20 שורות + מחיר השוואה כולל, בדולר לפני מע"מ, חתום', '4.3; נספח ג\'', 'כן', 'מילוי + חתימה', 'כספים + מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', 'מחיר אפס לפריט בהטבה + תנאי זכאות (6.4)'),
    ]),
    ('ד. סגירה ומסירה', [
        ('בדיקה: אין הסתייגויות ושינויים (5.3); הכול בעברית; עותק מקור אחד', '5.1, 5.3', 'כן', 'בדיקה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('מעטפה חיצונית סגורה בלי סימני זיהוי: "מכרז פומבי מס\' 02/2026 - רישיונות Microsoft"', '5.1–5.2', 'כן', 'סגירה', 'מחלקת המכרזים', '—', D(8, 1, Y), 'לא בוצע', ''),
        ('מסירה ידנית לתיבת המכרזים – אנה פרנק 12, רמת גן, חדר 100', '2.3–2.4', 'כן', 'מסירה', 'מחלקת המכרזים', '—', D(10, 1, Y), 'לא בוצע', 'מועד אחרון: 11.1.2027 12:00'),
    ]),
]

wb = Workbook()
ws = wb.active
ws.title = 'רשימת ביצוע'
ws.sheet_view.rightToLeft = True
heads = [('#', 5), ('מסמך / משימה', 46), ('מקור', 22), ('חובה', 13), ('פעולה', 16), ('אחראי', 20), ('מה יש היום', 28),
         ('תאריך יעד', 12), ('סטטוס', 12), ('תאריך ביצוע', 12), ('מצב מול היעד', 16), ('הערות', 34)]
ws['A1'] = 'שנקר 02/2026 – רשימת ביצוע להגשה (בוצע / לא בוצע)'
ws['A1'].font = TITLE
ws['A2'] = 'הגשה: 11.1.2027 עד 12:00 – מסירה ידנית ברמת גן, עותק מקור אחד | צהוב = לעדכון (סטטוס ותאריך ביצוע)'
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
    ('ימים עד ההגשה (11.1.2027)', '=DATE(2027,1,11)-TODAY()', '0'),
    ('ימים עד שאלות ההבהרה (31.12.2026)', '=MAX(0,DATE(2026,12,31)-TODAY())', '0'),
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
