"""רשימת ביצוע להגשה – עיריית גבעתיים, מכרז 29/2026 (מערכת המכרזים המקוונת + חוברת המכרז).
שדות המערכת לפי צילום מסך של עמוד "מסמכים נדרשים" (7.12.2026): כל מסמך בנפרד, עד 2.5MB לקובץ.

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
SECTIONS = [
    ('א. החלטות מקדימות', [
        ('בחירת הישות המגישה (לפי רישיון שירותי אינטרנט – תנאי 3.1)', 'חוברת 3.1', '—', 'החלטה', 'מחלקת המכרזים + רגולציה', 'מסמכים מפוצלים: הוט טלקום בע"מ / שותפות מוגבלת', D(9, 12), 'לא בוצע', 'כל המסמכים חייבים להיות על שם הישות הזו'),
        ('הרשמה למערכת המכרזים המקוונת על שם הישות המגישה', 'חוברת 1.3, 5.1', '—', 'הרשמה', 'מחלקת המכרזים', '—', D(10, 12), 'לא בוצע', 'נדרש לפני העלאת שאלות ההבהרה'),
        ('העלאת שאלות הבהרה (22) למערכת', 'חוברת 5.1', '—', 'העלאה', 'מחלקת המכרזים', 'קובץ מוכן', D(15, 12), 'לא בוצע', 'מועד אחרון: 17.12.2026 12:00'),
    ]),
    ('ב. שדות המערכת המקוונת – "מסמכים נדרשים"', [
        ('תצהיר לפי חוק עסקאות גופים ציבוריים', 'מערכת; חוברת 4.6; נספח ה\'4', 'חובה', 'קריאה וחתימה במערכת', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', ''),
        ('הצהרה בדבר העדר קרבה לעובד עירייה / חבר מליאה', 'מערכת; חוברת 3.4; נספח ה\'3', 'חובה', 'קריאה וחתימה במערכת', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', 'תנאי סף 3.4'),
        ('פרופיל חברה', 'מערכת', 'חובה', 'העלאה', 'מכירות וניהול לקוח', '—', D(24, 12), 'לא בוצע', 'להדגיש ניסיון ללקוחות עסקיים 900+ עובדים ו-3 לקוחות עם 50+ אתרים'),
        ('קורות חיים', 'מערכת', 'חובה', 'העלאה', 'מכירות + מוקד', '—', D(24, 12), 'לא בוצע', 'שדה כללי של המערכת: מנהל תיק הלקוח / מנהל הפרויקט'),
        ('תעודות השכלה / רישיונות – רישיונות משרד התקשורת', 'מערכת (רשות); חוברת 3.1', 'רשות במערכת – חובה לנו', 'העלאה', 'רגולציה', 'חסר', D(17, 12), 'לא בוצע', 'תנאי סף 3.1 – להעלות כאן את הרישיונות'),
        ('רישיון עסק', 'מערכת', 'רשות', 'העלאה', 'מחלקת המכרזים', '—', D(24, 12), 'לא בוצע', 'אם קיים'),
        ('תעודת התאגדות / עוסק מורשה', 'מערכת; חוברת 4.5, 4.8', 'חובה', 'העלאה', 'כספים + מחלקת המכרזים', 'נסח – הוט טלקום בע"מ; עוסק מורשה – חסר', D(24, 12), 'בטיפול', 'על שם הישות המגישה + אישור עו"ד / רו"ח על מורשי חתימה'),
        ('אישור בתוקף על ניהול פנקסי חשבונות', 'מערכת; חוברת 4.4', 'חובה', 'העלאה', 'כספים', 'חסר', D(24, 12), 'לא בוצע', 'בתוקף במועד ההגשה'),
        ('אישור ניכוי מס במקור', 'מערכת; חוברת 4.7', 'חובה', 'העלאה', 'כספים', 'יש – הוט טלקום שותפות מוגבלת, עד 31.3.2027', D(24, 12), 'בטיפול', 'לוודא שעל שם הישות המגישה'),
    ]),
    ('ג. מסמכי החוברת (לצרף חתומים)', [
        ('נספח ה\'1 – התחייבות לשירות בחירום', 'חוברת 14.6', '—', 'חתימה + העלאה', 'מחלקת המכרזים', 'אישור מפעל חיוני – עד 31.12.2026', D(31, 12), 'בטיפול', 'לחדש את אישור המפעל החיוני ל-2027'),
        ('נספח ה\'2 – שמירת סודיות', 'חוברת 10; 14.7', '—', 'חתימה + העלאה', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', ''),
        ('נספח ה\'5 – הצהרה על העדר זיקה', 'חוברת 14.10', '—', 'חתימה + העלאה', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', ''),
        ('נספח ה\'6 – פרטי המציע וניסיון (תנאים 3.2, 3.3) + המלצות, מאומת בעו"ד', 'חוברת 3.2–3.3; 14.11', '—', 'מילוי + אימות עו"ד', 'מכירות + מחלקת המכרזים', '—', D(28, 12), 'לא בוצע', 'תנאי סף'),
        ('נספח ו\' – כתב הצעה: מחיר חודשי לכל מנוי (לפני מע"מ)', 'חוברת 6.3; 14.12', '—', 'מילוי + חתימה', 'כספים + מחלקת המכרזים', 'מודל כלכלי', D(31, 12), 'לא בוצע', 'אחרי החלטת Go / No-Go (29.12)'),
        ('נספח ז\' – אבטחת מידע והגנת הפרטיות', 'חוברת 14.13', '—', 'חתימה + העלאה', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', ''),
        ('חוזה (נספח ב\') – חתום בכל עמוד', 'חוברת 14.2', '—', 'חתימה + העלאה', 'מחלקת המכרזים', '—', D(4, 1, 2027), 'לא בוצע', ''),
        ('תשובות העירייה לשאלות ההבהרה – חתומות', 'חוברת 4.2; 5.5', '—', 'חתימה + העלאה', 'מחלקת המכרזים', 'טרם התקבלו', D(4, 1, 2027), 'לא בוצע', 'לעקוב באתר'),
    ]),
    ('ד. הגשה', [
        ('בדיקת גודל קבצים (עד 2.5MB לקובץ, כל מסמך בנפרד) וסריקה', 'מערכת', '—', 'בדיקה', 'מחלקת המכרזים', '—', D(5, 1, 2027), 'לא בוצע', 'לכווץ סריקות גדולות'),
        ('העלאת ההצעה המלאה למערכת המקוונת', 'חוברת 6.6', '—', 'העלאה', 'מחלקת המכרזים', '—', D(6, 1, 2027), 'לא בוצע', 'יום לפני המועד'),
        ('אישור שההצעה בתיבה המקוונת – מועד אחרון', 'חוברת 6.7', '—', 'בדיקה', 'מחלקת המכרזים', '—', D(7, 1, 2027), 'לא בוצע', 'עד 7.1.2027 12:00 – אחרת נפסלת אוטומטית'),
    ]),
]

wb = Workbook()
ws = wb.active
ws.title = 'רשימת ביצוע'
ws.sheet_view.rightToLeft = True
heads = [('#', 5), ('מסמך / משימה', 46), ('מקור', 22), ('חובה במערכת', 13), ('פעולה', 16), ('אחראי', 20), ('מה יש היום', 28),
         ('תאריך יעד', 12), ('סטטוס', 12), ('תאריך ביצוע', 12), ('מצב מול היעד', 16), ('הערות', 34)]
ws['A1'] = 'גבעתיים 29/2026 – רשימת ביצוע להגשה (בוצע / לא בוצע)'
ws['A1'].font = TITLE
ws['A2'] = 'הגשה: 7.1.2027 עד 12:00 במערכת המקוונת | כל מסמך בנפרד, עד 2.5MB | צהוב = לעדכון (סטטוס ותאריך ביצוע)'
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
    ('ימים עד ההגשה (7.1.2027)', '=DATE(2027,1,7)-TODAY()', '0'),
    ('ימים עד שאלות ההבהרה (17.12.2026)', '=MAX(0,DATE(2026,12,17)-TODAY())', '0'),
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
print('saved', OUT, n, 'tasks')
