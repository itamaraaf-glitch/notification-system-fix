"""מודל כלכלי – שנקר, מכרז פומבי 02/2026: אספקת רישיונות למוצרי Microsoft ושירותים נלווים.

מחיר = 100% (הזול שעמד בתנאי הסף זוכה, סעיף 6.2). מחיר השוואה = Σ כמות × מחיר יחידה "לתקופה שנקבעה בנספח ג'" (6.3) –
התקופה ויחידת החיוב לכל שורה לא פורסמו (שאלות הבהרה 2–3). מחיר בדולר לפני מע"מ, 36 חודשים מ-1.2.2027.

מחירי עלות (ספק / מפיץ) לא נשמרים במאגר: עמודת העלות בגיליון "הנחות" ריקה – למלא בעותק מקומי.
כל המספרים בכחול הם קלט. הרצה: python3 model.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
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
a = sheet('הנחות', {'A': 5, 'B': 44, 'C': 13, 'D': 10, 'E': 14, 'F': 13, 'G': 15, 'H': 46}, first=True)
put(a, 'A1', 'שנקר 02/2026 – הנחות (כחול = קלט). עלות $ – למלא בעותק מקומי, לא במאגר', font=TITLE).border = Border()
lab(a, 'B2', 'סוג חיוב: "שנתי" = מנוי, מחיר ליחידה לשנה; "חד-פעמי" = רישיון צמית; "הטבה" = ללא תשלום (6.4). לעדכן לפי שאלות הבהרה 2–7.')
head(a, 4, ['#', 'פריט (נספח ג\' 2)', 'מק"ט', 'כמות', 'יחידת חיוב', 'סוג חיוב', 'עלות HOT $ ליחידה', 'הערה'])
ITEMS = [
    ('SQL CAL Device CAL', '359-05414', 70, 'מכשיר', 'חד-פעמי', 'קטלוג: Education – חד-פעמי בלבד (שאלה 4)'),
    ('Windows Server External Connector', 'R39-01107', 1, 'שרת', 'חד-פעמי', 'קטלוג: חד-פעמי בלבד'),
    ('SQL Server Standard', '228-09538', 2, 'שרת', 'חד-פעמי', 'קטלוג: Education – חד-פעמי בלבד'),
    ('SQL Server Standard Core', '7NQ-00050', 5, 'חבילת 2 ליבות', 'חד-פעמי', 'Education – חד-פעמי; 3 שנים – רק מסחרי (שאלה 4)'),
    ('Windows Remote Desktop Services User CAL', '?VC-01518', 70, 'משתמש', 'חד-פעמי', 'Education – חד-פעמי; 3 שנים – רק מסחרי. מק"ט לא שלם – שאלה 5'),
    ('Windows Server Standard Core', '9EM-00294', 12, 'חבילת 2 ליבות', 'חד-פעמי', 'Education – חד-פעמי; 3 שנים – רק מסחרי'),
    ('Desktop Education', '?UJ-00011', 70, 'עובד / מכשיר?', 'שנתי', 'אין מקבילה בקטלוג – שאלה 5 (תנאי סף 3.5)'),
    ('Windows Server Datacenter Core', '9EA-00314', 96, 'חבילת 2 ליבות', 'חד-פעמי', '96 × 2 = 192 ליבות; Education – חד-פעמי; 3 שנים – רק מסחרי. כנראה הפריט היקר'),
    ('Microsoft 365 A5 for Faculty', '—', 80, 'משתמש', 'שנתי', 'פריטים 9–20: מנוי שנתי בלבד (שאלה 6)'),
    ('Microsoft 365 A3 for Faculty', '—', 120, 'משתמש', 'שנתי', ''),
    ('Microsoft 365 A5 Student Use Benefit', '—', 3200, 'משתמש', 'הטבה', 'פי 40 מפריט 9 – כנראה ללא עלות (שאלה 7)'),
    ('Microsoft 365 A3 Student Use Benefit', '—', 4800, 'משתמש', 'הטבה', 'פי 40 מפריט 10'),
    ('Visio Plan 1', '—', 4, 'משתמש', 'שנתי', ''),
    ('Visio Plan 2', '—', 1, 'משתמש', 'שנתי', ''),
    ('Planner and Project Plan 3 for Faculty', '—', 2, 'משתמש', 'שנתי', ''),
    ('Microsoft Intune Suite', '—', 200, 'משתמש', 'שנתי', ''),
    ('Power Automate Premium for Faculty', '—', 3, 'משתמש', 'שנתי', ''),
    ('Microsoft Entra Suite Add-on for Microsoft Entra ID P2', '—', 80, 'משתמש', 'שנתי', ''),
    ('Microsoft Entra Suite for Faculty', '—', 120, 'משתמש', 'שנתי', ''),
    ('Microsoft Copilot for Microsoft 365 A3 and A5 for Faculty', '—', 6, 'משתמש', 'שנתי', 'בקטלוג: M365 Copilot Education add-on, אין גרסת faculty'),
]
N = len(ITEMS)
R0, R1 = 5, 4 + N  # 5..24
from openpyxl.worksheet.datavalidation import DataValidation
dv = DataValidation(type='list', formula1='"שנתי,חד-פעמי,הטבה"', allow_blank=False)
a.add_data_validation(dv)
for i, (nm, sku, q, unit, kind, note) in enumerate(ITEMS):
    r = R0 + i
    put(a, f'A{r}', i + 1, '0', al=CEN)
    put(a, f'B{r}', nm)
    put(a, f'C{r}', sku)
    put(a, f'D{r}', q, '#,##0', BLUE)
    put(a, f'E{r}', unit, font=BLUE)
    put(a, f'F{r}', kind, font=BLUE, fill=YEL)
    dv.add(f'F{r}')
    put(a, f'G{r}', None, USD, BLUE, YEL)
    put(a, f'H{r}', note)
INP = [
    (27, 'שנות התקשרות', 3, '0', 'נספח ד\' 2.1: 1.2.2027–31.1.2030'),
    (28, 'בסיס מחיר ההשוואה לשורה בתשלום שנתי (שנים)', 1, '0', 'לא הוגדר (6.3) – 1 = מחיר שנה; 3 = כל התקופה. שאלה 3'),
    (29, 'שער דולר (₪) – לתזרים בלבד', 3.60, '0.00', 'הנחה – לעדכן. החשבונית לפי השער היציג (נספח ד\' 5.2)'),
    (30, 'עלות הון שנתית', 0.06, PCT, ''),
    (31, 'העלאת מחירון Microsoft שנתית צפויה ($)', 0.05, PCT, 'לבירור – רישוי'),
    (32, 'עלות שירות נלווה לשנה ($) – איש קשר, מענה בתוך יום עבודה, ייעוץ', 0, USD0, 'כלול במחיר – אין שורה בהצעה (נספח א\' 3)'),
    (33, 'ימי אשראי ממוצעים (תשלום למפיץ מראש; שנקר שוטף + 30)', 45, '0', 'נספח ד\' 5.4'),
]
for r, t, v, fmt, note in INP:
    lab(a, f'B{r}', t)
    put(a, f'C{r}', v, fmt, BLUE, YEL)
    put(a, f'H{r}', note)
put(a, 'B35', 'בלי עלויות אמיתיות כל התוצאות הן אפס – זה צפוי. למלא את G5:G24 לפני כל החלטה.', font=Font(name=F, bold=True, color='C00000')).border = Border()

# ------------------------------------------------------------------ תמחור
t = sheet('תמחור', {'A': 5, 'B': 40, 'C': 10, 'D': 11, 'E': 13, 'F': 13, 'G': 15, 'H': 16, 'I': 16, 'J': 15})
put(t, 'A1', 'תמחור – נספח ג\' (דולר, לפני מע"מ)', font=TITLE).border = Border()
lab(t, 'E3', 'מרווח על העלות', True)
put(t, 'F3', 0.05, PCT, BLUE, YEL)
head(t, 5, ['#', 'פריט', 'כמות', 'סוג', 'עלות $ ליחידה', 'מחיר ליחידה $', 'מחיר השוואה $', 'הכנסה 36 ח\' $', 'עלות 36 ח\' $', 'רווח 36 ח\' $'])
for i in range(N):
    r, s = 6 + i, R0 + i
    put(t, f'A{r}', f'=הנחות!A{s}', '0', al=CEN)
    put(t, f'B{r}', f'=הנחות!B{s}')
    put(t, f'C{r}', f'=הנחות!D{s}', '#,##0')
    put(t, f'D{r}', f'=הנחות!F{s}')
    put(t, f'E{r}', f'=IF(D{r}="הטבה",0,N(הנחות!G{s}))', USD)
    put(t, f'F{r}', f'=ROUND(E{r}*(1+$F$3),2)', USD, BOLD, YEL)
    put(t, f'G{r}', f'=C{r}*F{r}*IF(D{r}="שנתי",הנחות!$C$28,IF(D{r}="חד-פעמי",1,0))', USD0)
    put(t, f'H{r}', f'=C{r}*F{r}*IF(D{r}="שנתי",הנחות!$C$27,IF(D{r}="חד-פעמי",1,0))', USD0)
    put(t, f'I{r}', f'=C{r}*E{r}*IF(D{r}="שנתי",הנחות!$C$27,IF(D{r}="חד-פעמי",1,0))', USD0)
    put(t, f'J{r}', f'=H{r}-I{r}', USD0)
TR = 6 + N  # 26
put(t, f'B{TR}', 'סה"כ', font=BOLD, fill=TOT)
for col in 'GHIJ':
    put(t, f'{col}{TR}', f'=SUM({col}6:{col}{TR - 1})', USD0, BOLD, TOT)
lab(t, f'B{TR + 2}', 'עלות שירות נלווה ל-36 חודשים')
put(t, f'J{TR + 2}', '=הנחות!C32*הנחות!C27', USD0)
lab(t, f'B{TR + 3}', 'רווח 36 חודשים אחרי שירות', True)
put(t, f'J{TR + 3}', f'=J{TR}-J{TR + 2}', USD0, BOLD)
lab(t, f'B{TR + 4}', 'שיעור רווח מההכנסה')
put(t, f'J{TR + 4}', f'=IF(H{TR}>0,J{TR + 3}/H{TR},0)', PCT)
lab(t, f'B{TR + 6}', 'בטופס: מחיר ליחידה + מחיר השוואה לכל שורה + מחיר השוואה כולל. פריט בהטבה – מחיר אפס ופירוט תנאי הזכאות (6.4).')

# ------------------------------------------------------------------ ניקוד
n = sheet('ניקוד', {'A': 40, 'B': 14, 'C': 18, 'D': 12})
put(n, 'A1', 'ניקוד – מחיר 100%: הזול שעמד בתנאי הסף זוכה', font=TITLE).border = Border()
lab(n, 'A2', 'כולם קונים מאותו יצרן – הנחה: עלות דומה, וההפרש הוא במרווח. מתחרה עם הסכם / מחיר Education טוב יותר – זול יותר.')
head(n, 4, ['מציע', 'מרווח', 'מחיר השוואה $', 'מקום'])
COMP = [('HOT', '=תמחור!F3'), ('מתחרה א\' – משווק רישוי אקדמי', 0.02), ('מתחרה ב\'', 0.04), ('מתחרה ג\' – הספק הנוכחי?', 0.07)]
for i, (nm, mk) in enumerate(COMP):
    r = 5 + i
    put(n, f'A{r}', nm, font=BOLD if i == 0 else NORM)
    put(n, f'B{r}', mk, PCT, None if i == 0 else BLUE, None if i == 0 else YEL)
    put(n, f'C{r}', f"=SUMPRODUCT(תמחור!$C$6:$C${TR - 1},ROUND(תמחור!$E$6:$E${TR - 1}*(1+B{r}),2),(תמחור!$D$6:$D${TR - 1}=\"שנתי\")*הנחות!$C$28+(תמחור!$D$6:$D${TR - 1}=\"חד-פעמי\"))", USD0)
    put(n, f'D{r}', f'=RANK(C{r},$C$5:$C$8,1)', '0')
lab(n, 'A10', 'זוכה?', True)
put(n, 'B10', '=IF(C5=0,"אין עלויות",IF(D5=1,"כן – הזול","לא"))', None, BOLD)
n.conditional_formatting.add('B10', CellIsRule(operator='equal', formula=['"לא"'], fill=RED))
n.conditional_formatting.add('B10', CellIsRule(operator='equal', formula=['"כן – הזול"'], fill=GRN))
lab(n, 'A11', 'שוויון – התמחרות נוספת (6.6). העדפה לעסק בשליטת אישה (7.3).')

# ------------------------------------------------------------------ רגישות
g = sheet('רגישות למרווח', {'A': 12, 'B': 18, 'C': 18, 'D': 22, 'E': 16})
put(g, 'A1', 'רגישות למרווח', font=TITLE).border = Border()
head(g, 3, ['מרווח', 'מחיר השוואה $', 'רווח 36 ח\' $', 'רווח 36 ח\' עם העלאת מחירון $', 'זול ממתחרה א\'?'])
for i, mk in enumerate([0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.10, 0.15]):
    r = 4 + i
    put(g, f'A{r}', mk, PCT, BLUE)
    put(g, f'B{r}', f"=SUMPRODUCT(תמחור!$C$6:$C${TR - 1},ROUND(תמחור!$E$6:$E${TR - 1}*(1+A{r}),2),(תמחור!$D$6:$D${TR - 1}=\"שנתי\")*הנחות!$C$28+(תמחור!$D$6:$D${TR - 1}=\"חד-פעמי\"))", USD0)
    put(g, f'C{r}', f'=תמחור!$I${TR}*A{r}-תמחור!$J${TR + 2}', USD0)
    # מחיר קבוע 3 שנים, עלות שנתית עולה: שנה 2 ו-3
    put(g, f'D{r}', f"=C{r}-SUMPRODUCT(תמחור!$C$6:$C${TR - 1},תמחור!$E$6:$E${TR - 1},--(תמחור!$D$6:$D${TR - 1}=\"שנתי\"))*((1+הנחות!$C$31)-1+(1+הנחות!$C$31)^2-1)", USD0)
    put(g, f'E{r}', f'=IF(B{r}=0,"—",IF(B{r}<ניקוד!$C$6,"כן","לא"))')

# ------------------------------------------------------------------ תרחישים
s = sheet('תרחישים', {'A': 40, 'B': 14, 'C': 16, 'D': 16, 'E': 16, 'F': 18})
put(s, 'A1', 'תרחישים – מחיר קבוע ל-3 שנים מול מחירון שעולה (פריטים שנתיים)', font=TITLE).border = Border()
lab(s, 'A2', 'סעיף 1.4 בנספח ג\': "תקפים 3 שנים בכפוף למחירון Microsoft" – לא ברור אם קבוע (שאלה 12). אם המחיר מתעדכן לפי המחירון – הרווח לא נשחק.')
head(s, 4, ['תרחיש', 'העלאה שנתית', 'רווח שנה 1 $', 'רווח שנה 2 $', 'רווח שנה 3 $', 'מצטבר $'])
lab(s, 'A11', 'עלות שנתית של הפריטים השנתיים ($)')
put(s, 'C11', f"=SUMPRODUCT(תמחור!$C$6:$C${TR - 1},תמחור!$E$6:$E${TR - 1},--(תמחור!$D$6:$D${TR - 1}=\"שנתי\"))", USD0)
lab(s, 'A12', 'הכנסה שנתית מהפריטים השנתיים ($)')
put(s, 'C12', f"=SUMPRODUCT(תמחור!$C$6:$C${TR - 1},תמחור!$F$6:$F${TR - 1},--(תמחור!$D$6:$D${TR - 1}=\"שנתי\"))", USD0)
lab(s, 'A13', 'רווח חד-פעמי (פריטים צמיתים, שנה 1) ($)')
put(s, 'C13', f"=SUMPRODUCT(תמחור!$J$6:$J${TR - 1},--(תמחור!$D$6:$D${TR - 1}=\"חד-פעמי\"))", USD0)
SC = [('בסיס', '=הנחות!C31'), ('בלי העלאות', 0), ('מחירון +10% לשנה', 0.10), ('מחירון +15% לשנה (קיצון)', 0.15)]
for i, (nm, inc) in enumerate(SC):
    r = 5 + i
    put(s, f'A{r}', nm, font=BOLD if i == 0 else NORM)
    put(s, f'B{r}', inc, PCT, None if i == 0 else BLUE)
    for y in range(3):
        col = 'CDE'[y]
        extra = '+$C$13' if y == 0 else ''
        put(s, f'{col}{r}', f'=$C$12-$C$11*(1+$B{r})^{y}-הנחות!$C$32{extra}', USD0)
    put(s, f'F{r}', f'=SUM(C{r}:E{r})', USD0, BOLD)
s.conditional_formatting.add('C5:F8', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
lab(s, 'A15', 'מרווח מינימלי שמאזן 3 שנים בתרחיש בסיס (מחיר קבוע)', True)
put(s, 'C15', '=IF(C11=0,0,(C11*((1+הנחות!C31)^0+(1+הנחות!C31)^1+(1+הנחות!C31)^2)+הנחות!C32*3)/(C11*3)-1)', PCT, BOLD)
lab(s, 'A16', 'הפסקה מוקדמת (נספח ד\' 2.2, 9.2): שנקר משלמת על רישיונות שאינם ניתנים לביטול לפי תנאי היצרן – החשיפה נמוכה אם הנוסח יאושר (שאלה 15).')

# ------------------------------------------------------------------ תזרים
z = sheet('תזרים', {'A': 52, 'B': 18})
put(z, 'A1', 'תזרים ומימון', font=TITLE).border = Border()
ROWS = [
    ('עלות שנתית לספק ($) – פריטים שנתיים', '=תרחישים!C11', USD0),
    ('עלות חד-פעמית ($) – פריטים צמיתים', f"=SUMPRODUCT(תמחור!$I$6:$I${TR - 1},--(תמחור!$D$6:$D${TR - 1}=\"חד-פעמי\"))", USD0),
    ('ימי אשראי ממוצעים', '=הנחות!C33', '0'),
    ('הון חוזר בשנה 1 ($)', '=(B3+B4)*B5/365', USD0),
    ('עלות מימון ל-3 שנים ($)', '=(B3*3+B4)*B5/365*הנחות!C30', USD0),
    ('רווח 36 חודשים אחרי שירות ומימון ($)', f'=תמחור!J{TR + 3}-B7', USD0),
    ('אותו רווח בש"ח (בשער ההנחה)', '=B8*הנחות!C29', ILS),
]
for i, (l, f_, fmt) in enumerate(ROWS):
    lab(z, f'A{3 + i}', l)
    put(z, f'B{3 + i}', f_, fmt)
lab(z, 'A11', 'אם המפיץ מחייב שנתי מראש ושנקר משלמת שוטף + 30 מהחשבונית – לוודא שהחשבונית מוגשת ביום האספקה (שאלה 16).')

# ------------------------------------------------------------------ החלטת הגשה
d = sheet('החלטת הגשה', {'A': 60, 'B': 18, 'C': 40})
put(d, 'A1', 'החלטת הגשה – Go / No-Go', font=TITLE).border = Border()
head(d, 3, ['בדיקה', 'מצב', 'הערה'])
CH = [
    ('ישות מגישה = Partner ID 6637276 (סעיף 3)', 'לא ידוע', 'לאמת'),
    ('3.2 – הרשאה לשווק Education; CSP מתקבל (לא רק EES / LSP)', 'לא ידוע', 'חוסם – שאלות 9–10'),
    ('3.5 – אפשר לספק את כל 20 הפריטים', 'לא ידוע', 'חוסם'),
    ('3.4 – 3 לקוחות ארגוניים ב-2026', 'לא ידוע', 'חוסם'),
    ('3.3 – ניהול ספרים + ניכוי מס על שם הישות', 'חסר', 'כספים'),
    ('תקופה ויחידת חיוב לכל שורה פורסמו (שאלות 2–3)', 'ממתין', 'עד 4.1.2027'),
    ('מחיר מתעדכן לפי מחירון היצרן (שאלה 12)', 'ממתין', 'עד 4.1.2027'),
    ('רווח מצטבר 3 שנים בתרחיש בסיס > 0', '=IF(תרחישים!F5>0,"כן",IF(תרחישים!C11=0,"אין עלויות","לא"))', 'מהמודל'),
    ('HOT הזולה מול המתחרים', '=ניקוד!B10', 'מהמודל'),
]
for i, (c1, c2, c3) in enumerate(CH):
    r = 4 + i
    put(d, f'A{r}', c1)
    put(d, f'B{r}', c2, fill=None if str(c2).startswith('=') else YEL, font=None if str(c2).startswith('=') else BLUE)
    put(d, f'C{r}', c3)
for txt, fill in [('לא', RED), ('לא ידוע', RED), ('חסר', RED), ('כן', GRN), ('כן – הזול', GRN)]:
    d.conditional_formatting.add('B4:B12', CellIsRule(operator='equal', formula=[f'"{txt}"'], fill=fill))
lab(d, 'A14', 'כלל: אם תנאי סף לא מתקיים ואין פתרון בהבהרה – לא מגישים ולא מתמחרים.', True)

wb.save(OUT)
print('saved', OUT)
