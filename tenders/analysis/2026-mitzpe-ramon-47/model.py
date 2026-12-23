"""מודל כלכלי – מועצה מקומית מצפה רמון, מכרז 47/2026: אספקה וחידוש רישיונות Microsoft 365 ומוצרים נלווים.

מחיר = 100% מהציון (הזול / המוצע × W לכל רכיב; המשקלים W לא פורסמו – שאלת הבהרה 2).
מחיר חודשי לרישיון בש"ח לפני מע"מ, קבוע ובלי הצמדה עד 5 שנים (חוזה 6.3). כמויות לא פורסמו (שאלת הבהרה 1).

כל המספרים בכחול הם קלט: כמויות משוערות, עלות הרכישה של HOT, שער, העמסה, העלאות מחירון –
לעדכן לפי תשובות ההבהרה והמחלקות (שאלות_פנימיות_מכרז_47-2026_מצפה_רמון.docx).
עלות BP ו-BP+Copilot – ממחשבון HOT (כמו בדימונה 74/26); E3, E5, Defender+Purview – הערכה: מחירון × 0.85, לאמת.

הרצה: python3 model.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule

OUT = sys.argv[1]
F = 'Arial'
TITLE = Font(name=F, bold=True, size=14)
BOLD = Font(name=F, bold=True)
BLUE = Font(name=F, color='0000FF')
NORM = Font(name=F)
HDR = Font(name=F, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='1F4E79')
YEL = PatternFill('solid', fgColor='FFF2CC')
TOT = PatternFill('solid', fgColor='D9E2F3')
RED = PatternFill('solid', fgColor='F8CBAD')
GRN = PatternFill('solid', fgColor='E2EFDA')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
WRAP = Alignment(wrap_text=True, vertical='top', horizontal='right')
CEN = Alignment(horizontal='center', vertical='center', wrap_text=True)
USD = '"$"#,##0.00'
USD0 = '"$"#,##0'
ILS = '#,##0 "₪"'
PCT = '0.0%'

wb = Workbook()


def sheet(name, widths, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws.sheet_view.rightToLeft = True
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    return ws


def head(ws, row, labels):
    for i, t in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=t)
        c.font, c.fill, c.alignment, c.border = HDR, HFILL, CEN, BOX


def put(ws, ref, v, fmt=None, font=None, fill=None, al=None):
    c = ws[ref]
    c.value = v
    c.font = font or NORM
    c.border = BOX
    c.alignment = al or WRAP
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    return c

def lab(ws, ref, t, bold=False):
    return put(ws, ref, t, font=BOLD if bold else NORM)


# ------------------------------------------------------------------ הנחות
a = sheet('הנחות', {'A': 40, 'B': 14, 'C': 14, 'D': 16, 'E': 44}, first=True)
put(a, 'A1', 'מצפה רמון 47/2026 – הנחות (כחול = קלט)', font=TITLE).border = Border()
head(a, 4, ['פריט (נספח א\'1)', 'מחירון $ לחודש', 'כמות משוערת', 'עלות HOT $ לחודש', 'מקור / הערה'])
ITEMS = [
    ('Microsoft 365 Business Premium', 22.00, 60, '=224.40/12', 'מחשבון HOT (דימונה): 224.40$ לשנה = מחירון × 0.85'),
    ('Microsoft 365 Business Premium with Copilot', 32.00, 5, '=326.40/12', 'מחשבון HOT (דימונה): 326.40$ לשנה'),
    ('Microsoft Defender and Purview Suites', 15.00, 10, '=B7*0.85', 'הערכה – לאמת מק"ט ומחיר (תוספת ל-BP?)'),
    ('Microsoft 365 E3', 39.00, 10, '=B8*0.85', 'הערכה – מחירון × 0.85, לאמת'),
    ('Microsoft 365 E5', 60.00, 2, '=B9*0.85', 'הערכה – מחירון × 0.85, לאמת'),
]
for i, (n, lst, q, cost, src) in enumerate(ITEMS):
    r = 5 + i
    put(a, f'A{r}', n)
    put(a, f'B{r}', lst, USD, BLUE)
    put(a, f'C{r}', q, '0', BLUE, YEL)
    put(a, f'D{r}', cost, USD, BLUE)
    put(a, f'E{r}', src)
put(a, 'A10', 'כמויות: הנחת עבודה למועצה קטנה – לעדכן לפי שאלת הבהרה 1 / מידע מהשטח', font=Font(name=F, color='C00000')).border = Border()
INP = [
    (12, 'שער דולר (₪)', 3.29, '0.00'),
    (13, 'עלות הון שנתית', 0.06, PCT),
    (14, 'העלאת מחירון Microsoft שנתית צפויה ($)', 0.05, PCT),
    (15, 'שינוי שער שנתי צפוי', 0.0, PCT),
    (16, 'עלות שירות / תמיכה חודשית (₪) – נספח ג\'(1) ריק', 0, ILS),
    (17, 'ימי אשראי ממוצעים (חשבון חודשי, שוטף + 30)', 45, '0'),
    (18, 'תקופה מקסימלית (חודשים)', 60, '0'),
]
for r, t, v, fmt in INP:
    lab(a, f'A{r}', t)
    put(a, f'C{r}', v, fmt, BLUE, YEL)

# ------------------------------------------------------------------ תמחור
t = sheet('תמחור', {'A': 40, 'B': 11, 'C': 13, 'D': 13, 'E': 15, 'F': 15, 'G': 15, 'H': 15})
put(t, 'A1', 'תמחור – מחיר חודשי לרישיון (ש"ח, לפני מע"מ)', font=TITLE).border = Border()
lab(t, 'E3', 'העמסה על העלות', True)
put(t, 'F3', 0.08, PCT, BLUE, YEL)
head(t, 5, ['פריט', 'כמות', 'עלות $', 'עלות ₪', 'מחיר מוצע ₪', 'הכנסה חודשית', 'עלות חודשית', 'רווח חודשי'])
for i in range(5):
    r, s = 6 + i, 5 + i
    put(t, f'A{r}', f'=הנחות!A{s}')
    put(t, f'B{r}', f'=הנחות!C{s}', '0')
    put(t, f'C{r}', f'=הנחות!D{s}', USD)
    put(t, f'D{r}', f'=C{r}*הנחות!$C$12', '#,##0.00 "₪"')
    put(t, f'E{r}', f'=ROUND(D{r}*(1+$F$3),2)', '#,##0.00 "₪"', BOLD, YEL)
    put(t, f'F{r}', f'=E{r}*B{r}', ILS)
    put(t, f'G{r}', f'=D{r}*B{r}', ILS)
    put(t, f'H{r}', f'=F{r}-G{r}', ILS)
put(t, 'A11', 'סה"כ', font=BOLD, fill=TOT)
for col in 'FGH':
    put(t, f'{col}11', f'=SUM({col}6:{col}10)', ILS, BOLD, TOT)
lab(t, 'A13', 'עלות שירות חודשית')
put(t, 'H13', '=הנחות!C16', ILS)
lab(t, 'A14', 'רווח חודשי נטו', True)
put(t, 'H14', '=H11-H13', ILS, BOLD)
lab(t, 'A15', 'רווח שנה 1', True)
put(t, 'H15', '=H14*12', ILS, BOLD)
lab(t, 'A16', 'שיעור רווח מההכנסה')
put(t, 'H16', '=IF(F11>0,H14/F11,0)', PCT)
lab(t, 'A18', 'בטופס: מחיר חודשי ליחידה במילים ובספרות (המילים גוברות). הכמויות והתקופה בטופס ריקות – לא למלא לפני תשובת ההבהרה.')

# ------------------------------------------------------------------ ניקוד
n = sheet('ניקוד', {'A': 40, 'B': 16, 'C': 16, 'D': 14})
put(n, 'A1', 'ניקוד – 100% מחיר (הזול / המוצע × W)', font=TITLE).border = Border()
lab(n, 'A2', 'כולם קונים מאותו יצרן – ההנחה: למתחרים עלות דומה, וההפרש הוא בהעמסה. W לא פורסם – כאן לפי סכום (כמות × מחיר).')
head(n, 4, ['מציע', 'העמסה', 'סה"כ חודשי ₪', 'ציון'])
COMP = [('HOT', '=תמחור!F3'), ('מתחרה א\' – משווק רישוי אגרסיבי', 0.03), ('מתחרה ב\'', 0.06), ('מתחרה ג\' – הספק הנוכחי?', 0.10)]
for i, (nm, mk) in enumerate(COMP):
    r = 5 + i
    put(n, f'A{r}', nm, font=BOLD if i == 0 else NORM)
    put(n, f'B{r}', mk, PCT, None if i == 0 else BLUE, None if i == 0 else YEL)
    put(n, f'C{r}', f'=SUMPRODUCT(תמחור!$B$6:$B$10,ROUND(תמחור!$D$6:$D$10*(1+B{r}),2))', ILS)
    put(n, f'D{r}', f'=ROUND(MIN($C$5:$C$8)/C{r}*100,2)', '0.00')
lab(n, 'A10', 'מקום של HOT', True)
put(n, 'B10', '=RANK(C5,C5:C8,1)', '0', BOLD)
lab(n, 'A11', 'זוכה?', True)
put(n, 'B11', '=IF(B10=1,"כן – הזול","לא")', None, BOLD)
n.conditional_formatting.add('B11', CellIsRule(operator='equal', formula=['"לא"'], fill=RED))
n.conditional_formatting.add('B11', CellIsRule(operator='notEqual', formula=['"לא"'], fill=GRN))
lab(n, 'A12', 'שוויון – הגרלה (העדפה לעסק בשליטת אישה)')

# ------------------------------------------------------------------ רגישות להעמסה
g = sheet('רגישות להעמסה', {'A': 12, 'B': 16, 'C': 16, 'D': 18, 'E': 18})
put(g, 'A1', 'רגישות להעמסה', font=TITLE).border = Border()
head(g, 3, ['העמסה', 'סה"כ חודשי ₪', 'רווח שנה 1', 'רווח 5 שנים (בסיס)', 'זול ממתחרה א\'?'])
for i, mk in enumerate([0, 0.02, 0.03, 0.05, 0.08, 0.10, 0.12, 0.15]):
    r = 4 + i
    put(g, f'A{r}', mk, PCT, BLUE)
    put(g, f'B{r}', f'=SUMPRODUCT(תמחור!$B$6:$B$10,ROUND(תמחור!$D$6:$D$10*(1+A{r}),2))', ILS)
    put(g, f'C{r}', f'=(B{r}-תמחור!$G$11-הנחות!$C$16)*12', ILS)
    put(g, f'D{r}', f"=SUMPRODUCT((B{r}-תמחור!$G$11*((1+הנחות!$C$14)*(1+הנחות!$C$15))^{{0,1,2,3,4}}-הנחות!$C$16)*12)", ILS)
    put(g, f'E{r}', f'=IF(B{r}<ניקוד!$C$6,"כן","לא")')

# ------------------------------------------------------------------ תרחישים
s = sheet('תרחישים', {'A': 34, 'B': 12, 'C': 12, 'D': 14, 'E': 14, 'F': 14, 'G': 14, 'H': 14, 'I': 16})
put(s, 'A1', 'תרחישים – מחיר קבוע בש"ח עד 5 שנים מול עלות בדולר שעולה', font=TITLE).border = Border()
lab(s, 'A2', 'עלות שנה y = עלות שנה 1 × ((1+העלאת מחירון) × (1+שינוי שער))^(y-1). ההכנסה קבועה.')
head(s, 4, ['תרחיש', 'העלאת מחירון', 'שינוי שער', 'שנה 1', 'שנה 2', 'שנה 3', 'שנה 4', 'שנה 5', 'מצטבר'])
SC = [('בסיס', '=הנחות!C14', '=הנחות!C15'), ('בלי העלאות', 0, 0), ('מחירון +10% לשנה', 0.10, 0), ('מחירון +5%, שקל נחלש 5% לשנה', 0.05, 0.05), ('קיצון: +10% ושקל נחלש 5%', 0.10, 0.05)]
for i, (nm, inc, fx) in enumerate(SC):
    r = 5 + i
    put(s, f'A{r}', nm, font=BOLD if i == 0 else NORM)
    put(s, f'B{r}', inc, PCT, None if i == 0 else BLUE)
    put(s, f'C{r}', fx, PCT, None if i == 0 else BLUE)
    for y in range(5):
        col = 'DEFGH'[y]
        put(s, f'{col}{r}', f'=(תמחור!$F$11-תמחור!$G$11*((1+$B{r})*(1+$C{r}))^{y}-הנחות!$C$16)*12', ILS)
    put(s, f'I{r}', f'=SUM(D{r}:H{r})', ILS, BOLD)
s.conditional_formatting.add('D5:I9', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
lab(s, 'A11', 'שנה ראשונה שבה הרווח שלילי (בסיס)', True)
put(s, 'D11', '=IFERROR(MATCH(TRUE,INDEX(D5:H5<0,0),0),"אין")', '0', BOLD)
lab(s, 'A12', 'אם הרווח שלילי בשנת אופציה – לשקול לא לממש (המועצה מחליטה על האופציה, לא אנחנו) – לכן שאלת הבהרה 12 קריטית.')
lab(s, 'A14', 'הפסקה מוקדמת (חוזה 5.3): חשיפה מקסימלית אם המועצה לא תשלם על יתרת התחייבות שנתית', True)
put(s, 'D14', 11, '0', BLUE, YEL)
lab(s, 'E14', 'חודשים שנותרו')
put(s, 'I14', '=תמחור!G11*D14', ILS, BOLD)
lab(s, 'A15', 'לפי 5.3 המועצה משלמת על "התחייבויות שאושרו ואינן ניתנות לביטול" – לאשר בשאלת הבהרה 13.')

# ------------------------------------------------------------------ תזרים
z = sheet('תזרים', {'A': 44, 'B': 16})
put(z, 'A1', 'תזרים ומימון', font=TITLE).border = Border()
ROWS = [
    ('עלות חודשית לספק (₪)', '=תמחור!G11', ILS),
    ('ימי אשראי ממוצעים', '=הנחות!C17', '0'),
    ('הון חוזר (עלות × ימים / 30)', '=B3*B4/30', ILS),
    ('עלות מימון שנתית', '=B5*הנחות!C13', ILS),
    ('רווח שנה 1 אחרי מימון', '=תמחור!H15-B6', ILS),
]
for i, (l, f_, fmt) in enumerate(ROWS):
    lab(z, f'A{3 + i}', l)
    put(z, f'B{3 + i}', f_, fmt)
lab(z, 'A9', 'התשלום למפיץ בדולר בתחילת החודש / בסופו; המועצה משלמת שוטף + 30 מהחשבונית החודשית.')

# ------------------------------------------------------------------ החלטת הגשה
d = sheet('החלטת הגשה', {'A': 56, 'B': 16, 'C': 40})
put(d, 'A1', 'החלטת הגשה – Go / No-Go', font=TITLE).border = Border()
head(d, 3, ['בדיקה', 'מצב', 'הערה'])
CH = [
    ('ישות מגישה = שותף CSP של Microsoft (5.11–5.12)', 'קיים – 6637276', 'לאמת ישות'),
    ('2 לקוחות Microsoft 365 ל-12 חודשים (טופס א\' 4)', 'לא ידוע', 'חוסם'),
    ('אישור ניהול ספרים + עוסק מורשה', 'חסר', 'כספים'),
    ('תשובה לשאלת עדכון מחיר (6.3 מול 6.7)', 'ממתין', 'עד ~13.1'),
    ('כמויות ומשקלים פורסמו', 'ממתין', 'שאלות הבהרה 1–2'),
    ('רווח מצטבר 5 שנים בתרחיש בסיס > 0', '=IF(תרחישים!I5>0,"כן","לא")', 'מהמודל'),
    ('HOT הזולה מול מתחרה א\'', '=ניקוד!B11', 'מהמודל'),
]
for i, (c1, c2, c3) in enumerate(CH):
    r = 4 + i
    put(d, f'A{r}', c1)
    put(d, f'B{r}', c2, fill=None if str(c2).startswith('=') else YEL, font=None if str(c2).startswith('=') else BLUE)
    put(d, f'C{r}', c3)
for txt, fill in [('לא', RED), ('לא ידוע', RED), ('חסר', RED), ('כן', GRN)]:
    d.conditional_formatting.add('B4:B10', CellIsRule(operator='equal', formula=[f'"{txt}"'], fill=fill))
lab(d, 'A12', 'כלל: אם תנאי סף לא מתקיים ואין פתרון בהבהרה – לא מגישים ולא מתמחרים.', True)

wb.save(OUT)
print('saved', OUT)
