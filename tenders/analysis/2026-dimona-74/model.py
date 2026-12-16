"""מודל כלכלי – עיריית דימונה, מכרז 74/26: רישיונות ושירות תמיכה ל-Office 365.

מחיר = 90% מהציון (הזול / המוצע × 90), המלצות = 10% (2 נק' להמלצה נוספת, עד 10).
מחיר שנתי לרישיון בדולר, קבוע ל-36 חודשים; שירות התמיכה כלול במחיר הרישיון.

כל המספרים בכחול הם הנחות לאימות (מחירון Microsoft, עלות קנייה, שער, עלות שירות) –
לעדכן לפי תשובות המחלקות (שאלות_פנימיות_מכרז_74-26_דימונה.docx).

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


# ---------------------------------------------------------------- הנחות
ws = sheet('הנחות', {'A': 46, 'B': 14, 'C': 70}, first=True)
put(ws, 'A1', 'הנחות – מכרז דימונה 74/26 (כחול = קלט לאימות)', font=TITLE)
head(ws, 3, ['פרמטר', 'ערך', 'מקור / הערה'])
A = [  # (שורה, פרמטר, ערך, פורמט, הערה)
    (4, 'שער דולר (₪ ל-$)', 3.29, '0.00', 'לפי המחשבון (תא I11). התשלום בשקלים לפי השער היציג ביום ההזמנה (מסמך ב\' 5.3; הסכם 11.2)'),
    (5, 'ימים מההזמנה עד התשלום', 75, '0', 'חשבון בסוף החודש (11.3) + שוטף 45 (11.5) ≈ 60–75 יום'),
    (6, 'עלות מימון שנתית', 0.06, PCT, 'הנחה'),
    (7, 'סיכון שער בתקופת האשראי (שיעור מההכנסה)', 0.01, PCT, 'הנחה: שער נקבע ביום ההזמנה, התשלום למפיץ בדולר'),
    (8, 'מרווח הקנייה הממוצע ממחירון Microsoft (מחושב)', '=1-תמחור!H13/תמחור!D13', PCT, 'מחושב ממחירי הרכישה במחשבון: 15% ברוב המוצרים, 11% ב-Exchange'),
    (19, 'לעיון: מחיר "אופטימייז" ללקוח ($ לרישיון לשנה)', 48, USD, 'מהמחשבון (I9). לא נכלל במחיר המכרז – רק אם שירות התמיכה במכרז הוא האופטימייז'),
    (9, 'העלאת מחירון Microsoft בשנה 2 ובשנה 3', 0.05, PCT, 'הנחה. המחיר שלנו קבוע ל-36 ח\' (5.2) – ההעלאה יורדת מהמרווח'),
    (10, 'משתמשים בשירות', '=SUM(תמחור!B5:B12)', '0', '455 רישיונות; בפועל כ-400 משתמשים (חלק מהרישיונות תוספות)'),
    (11, 'קריאות שירות בחודש', 10, '0', 'הנחה – לעדכן לפי מחלקת תמיכה (שאלה 16)'),
    (12, 'עלות לקריאה (₪)', 150, ILS, 'הנחה – שעה של רפרנט Office 365'),
    (13, 'עלות קבועה לחודש – ניהול לקוח, רישוי, דוחות (₪)', 1000, ILS, 'הנחה'),
    (14, 'ערבות ביצוע (₪)', 15000, ILS, 'סעיף 12; נספח א\'14 – לכל התקופה + 30 יום'),
    (15, 'עמלת ערבות שנתית', 0.015, PCT, 'הנחה'),
    (16, 'עלות הכנת הצעה (₪)', 9000, ILS, 'כולל 500 ₪ מסמכי המכרז ונסיעה להגשה ידנית בדימונה'),
    (17, 'חודשי התקשרות', 36, '0', '24 + 12 אופציה'),
    (18, 'שיעור היוון שנתי', 0.08, PCT, 'הנחה'),
]
for r, k, v, fmt, note in A:
    put(ws, f'A{r}', k)
    put(ws, f'B{r}', v, fmt, font=BOLD if str(v).startswith('=') else BLUE,
        fill=None if str(v).startswith('=') else YEL, al=CEN)
    put(ws, f'C{r}', note)

# ---------------------------------------------------------------- תמחור
ws = sheet('תמחור', {'A': 40, 'B': 9, 'C': 13, 'D': 13, 'E': 13, 'F': 14, 'G': 14, 'H': 14, 'I': 13, 'J': 46})
put(ws, 'A1', 'תמחור – מחיר שנתי לרישיון בדולר (מסמך ד\' סעיף 5)', font=TITLE)
put(ws, 'A3', 'ההנחה שאנחנו נותנים ממחירון Microsoft (כל המוצרים)', font=BOLD)
put(ws, 'F3', 0.0, PCT, font=BLUE, fill=YEL, al=CEN)
put(ws, 'G3', '← קלט ההחלטה. שלילי = מעל המחירון', font=NORM)
head(ws, 4, ['מוצר', 'כמות', 'מחירון $ לחודש', 'מחירון Microsoft $ לשנה', 'מחיר רכישה HOT $ לשנה', 'המחיר שלנו $ לשנה',
             'סה"כ הצעה $ לשנה', 'סה"כ עלות $ לשנה', 'מרווח $ לשנה', 'מקור'])
# מחירון Microsoft ומחיר הרכישה של HOT – מתוך "מחשבון חדש עם אופטימייז" (גיליון "מחירון HOT", עמודות C, E),
# מסלול "תשלום שנתי מראש", $ לרישיון לשנה
P = [
    ('Exchange Online (Plan 1)', 100, 48.00, 42.6947368421053, 'מחשבון: שורה 7'),
    ('Microsoft 365 Business Premium', 1, 264.00, 224.40, 'מחשבון: שורה 17'),
    ('Microsoft 365 Business Standard', 300, 168.00, 142.80, 'מחשבון: שורה 19'),
    ('Power BI Premium Per User', 2, 288.00, 244.80, 'מחשבון: שורה 47'),
    ('Power BI Pro', 6, 168.00, 142.80, 'מחשבון: שורה 48'),
    ('Copilot', 1, 360.00, 306.00, 'מחשבון: שורה 5 – Copilot for Microsoft 365. אם Copilot Business: $252 / $214.20 (שאלת הבהרה 14)'),
    ('Microsoft 365 Business Standard with Copilot', 40, 282.00, 239.70, 'מחשבון: שורה 20'),
    ('Microsoft 365 Business Premium with Copilot', 5, 384.00, 326.40, 'מחשבון: שורה 18'),
]
for i, (name, qty, lst, cost, note) in enumerate(P):
    r = 5 + i
    put(ws, f'A{r}', name)
    put(ws, f'B{r}', qty, '0', al=CEN)
    put(ws, f'C{r}', f'=D{r}/12', USD, al=CEN)
    put(ws, f'D{r}', lst, USD, font=BLUE, fill=YEL, al=CEN)
    put(ws, f'E{r}', cost, USD, font=BLUE, fill=YEL, al=CEN)
    put(ws, f'F{r}', f'=ROUND(D{r}*(1-$F$3),2)', USD, al=CEN)
    put(ws, f'G{r}', f'=B{r}*F{r}', USD0, al=CEN)
    put(ws, f'H{r}', f'=B{r}*E{r}', USD0, al=CEN)
    put(ws, f'I{r}', f'=G{r}-H{r}', USD0, al=CEN)
    put(ws, f'J{r}', note)
put(ws, 'A13', 'סה"כ (= "ההצעה הכספית המשוקללת", שאלת הבהרה 8)', font=BOLD, fill=TOT)
put(ws, 'B13', '=SUM(B5:B12)', '0', font=BOLD, fill=TOT, al=CEN)
for col in 'GHI':
    put(ws, f'{col}13', f'=SUM({col}5:{col}12)', USD0, font=BOLD, fill=TOT, al=CEN)
put(ws, 'D13', '=SUMPRODUCT(B5:B12,D5:D12)', USD0, font=BOLD, fill=TOT, al=CEN)
put(ws, 'J13', 'D13 = שווי המחירון לשנה', fill=TOT)

R = [  # (שורה, תיאור, נוסחה, פורמט)
    (15, 'עלות שירות תמיכה לשנה ($)', '=(הנחות!B11*הנחות!B12+הנחות!B13)*12/הנחות!B4', USD0),
    (16, 'עלות מימון + סיכון שער לשנה ($)', '=G13*(הנחות!B6*הנחות!B5/365+הנחות!B7)', USD0),
    (17, 'עלות ערבות לשנה ($)', '=הנחות!B14*הנחות!B15/הנחות!B4', USD0),
    (18, 'רווח שנה 1 ($)', '=I13-B15-B16-B17', USD0),
    (19, 'רווח שנה 1 (₪)', '=B18*הנחות!B4', ILS),
    (20, 'מרווח על ההכנסה – שנה 1', '=IF(G13=0,0,B18/G13)', PCT),
    (21, 'רווח ל-36 חודשים כולל העלאת מחירון בשנים 2–3 ($)', '=B18+2*(B18-H13*הנחות!B9)-H13*הנחות!B9-הנחות!B16/הנחות!B4', USD0),
    (22, 'רווח ל-36 חודשים (₪)', '=B21*הנחות!B4', ILS),
    (23, 'המחיר המגולם ל-Business Standard ($ לחודש)', '=F7/12', USD),
    (24, 'הנחת האיזון (שנה 1) – ההנחה ממחירון שבה הרווח = 0', '=1-(H13+B15+B17)/(D13*(1-הנחות!B6*הנחות!B5/365-הנחות!B7))', PCT),
]
for r, k, f, fmt in R:
    put(ws, f'A{r}', k, font=BOLD if r in (18, 21, 24) else NORM)
    put(ws, f'B{r}', f, fmt, font=BOLD, al=CEN)
ws.conditional_formatting.add('B18', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
ws.conditional_formatting.add('B18', CellIsRule(operator='greaterThanOrEqual', formula=['0'], fill=GRN))
ws.conditional_formatting.add('B21', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
ws.conditional_formatting.add('B21', CellIsRule(operator='greaterThanOrEqual', formula=['0'], fill=GRN))
put(ws, 'C21', 'שנה 2: מרווח שנה 1 פחות העלאה אחת; שנה 3: פחות שתי העלאות (סה"כ שלוש העלאות-שנה); בניכוי הכנת הצעה')

# ---------------------------------------------------------------- ניקוד
ws = sheet('ניקוד', {'A': 34, 'B': 16, 'C': 14, 'D': 14, 'E': 14, 'F': 14, 'G': 10})
put(ws, 'A1', 'ניקוד – מחיר 90 (הזול / המוצע × 90) + המלצות 10 (2 נק\' להמלצה נוספת)', font=TITLE)
head(ws, 3, ['מציע', 'הנחה ממחירון', 'הצעה $ לשנה', 'ניקוד מחיר', 'המלצות נוספות', 'ניקוד איכות', 'סה"כ'])
rows = [
    (4, 'אנחנו', '=תמחור!F3', 0),
    (6, 'מתחרה 1 – הספק הנוכחי (הנחה)', 0.06, 5),
    (7, 'מתחרה 2 (הנחה)', 0.04, 5),
    (8, 'מתחרה 3 (הנחה)', 0.02, 5),
]
for r, name, disc, rec in rows:
    put(ws, f'A{r}', name, font=BOLD if r == 4 else NORM)
    put(ws, f'B{r}', disc, PCT, font=BOLD if r == 4 else BLUE, fill=None if r == 4 else YEL, al=CEN)
    put(ws, f'C{r}', '=תמחור!G13' if r == 4 else f'=תמחור!$D$13*(1-B{r})', USD0, al=CEN)
    put(ws, f'D{r}', f'=90*MIN($C$4,$C$6:$C$8)/C{r}', '0.00', al=CEN)
    put(ws, f'E{r}', '=C13' if r == 4 else rec, '0', font=BOLD if r == 4 else BLUE, fill=None if r == 4 else YEL, al=CEN)
    put(ws, f'F{r}', f'=MIN(10,2*E{r})', '0', al=CEN)
    put(ws, f'G{r}', f'=D{r}+F{r}', '0.00', font=BOLD, al=CEN)
put(ws, 'A5', '(שורה ריקה)')
put(ws, 'A10', 'המקום שלנו', font=BOLD)
put(ws, 'B10', '=1+COUNTIF(G6:G8,">"&G4)', '0', font=BOLD, al=CEN)
ws.conditional_formatting.add('B10', CellIsRule(operator='equal', formula=['1'], fill=GRN))
ws.conditional_formatting.add('B10', CellIsRule(operator='greaterThan', formula=['1'], fill=RED))
put(ws, 'A11', 'פער מהמתחרה הטוב ביותר (נקודות)', font=BOLD)
put(ws, 'B11', '=G4-MAX(G6:G8)', '0.00', font=BOLD, al=CEN)
put(ws, 'A13', 'המלצות נוספות שנשיג (נספח א\'2, מעבר ל-3 של תנאי הסף)', font=BOLD)
put(ws, 'C13', 5, '0', font=BLUE, fill=YEL, al=CEN)
put(ws, 'A15', 'שווי נקודה אחת ($ לשנה, בהצעה שלנו)', font=BOLD)
put(ws, 'B15', '=C4/90', USD0, font=BOLD, al=CEN)
put(ws, 'A16', 'שווי המלצה אחת (2 נק\') = הנחה של ($ לשנה)', font=BOLD)
put(ws, 'B16', '=2*B15', USD0, font=BOLD, al=CEN)
put(ws, 'A17', 'שווי המלצה אחת כאחוז מההצעה', font=BOLD)
put(ws, 'B17', '=B16/C4', PCT, font=BOLD, al=CEN)
put(ws, 'A19', 'מסקנה: הפער בין מציעים במכרז רישוי הוא אחוזים בודדים. כל המלצה שווה כ-2.2% הנחה – לאסוף את כל 5 ההמלצות לפני שמורידים מחיר.')

# ---------------------------------------------------------------- רגישות להנחה
ws = sheet('רגישות להנחה', {'A': 12, 'B': 14, 'C': 14, 'D': 12, 'E': 14, 'F': 14, 'G': 12, 'H': 12, 'I': 16, 'J': 16})
put(ws, 'A1', 'כמה אחוז מהעסקה נשאר לנו בכל רמת הנחה – ומה הסיכוי לזכות (מול המתחרים בגיליון "ניקוד")', font=TITLE)
head(ws, 3, ['הנחה ממחירון', 'הצעה $ לשנה', 'מרווח גולמי $', 'מרווח גולמי %', 'רווח נקי שנה 1 $', 'רווח נקי 36 ח\' ₪',
             'ניקוד מחיר', 'ניקוד כולל', 'מול המתחרה הטוב', 'תקציב תמיכה לאיזון ₪ לחודש'])
for i, d in enumerate([-0.02, 0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14]):
    r = 4 + i
    put(ws, f'A{r}', d, PCT, font=BLUE, fill=YEL, al=CEN)
    put(ws, f'B{r}', f'=תמחור!$D$13*(1-A{r})', USD0, al=CEN)
    put(ws, f'C{r}', f'=B{r}-תמחור!$H$13', USD0, al=CEN)
    put(ws, f'D{r}', f'=C{r}/B{r}', PCT, font=BOLD, al=CEN)
    put(ws, f'E{r}', f'=C{r}-תמחור!$B$15-B{r}*(הנחות!$B$6*הנחות!$B$5/365+הנחות!$B$7)-תמחור!$B$17', USD0, al=CEN)
    put(ws, f'F{r}', f'=(3*E{r}-3*תמחור!$H$13*הנחות!$B$9)*הנחות!$B$4-הנחות!$B$16', ILS, al=CEN)
    put(ws, f'G{r}', f'=90*MIN(B{r},ניקוד!$C$6:$C$8)/B{r}', '0.00', al=CEN)
    put(ws, f'H{r}', f'=G{r}+ניקוד!$F$4', '0.00', font=BOLD, al=CEN)
    best = f'SUMPRODUCT(MAX(90*MIN(B{r},ניקוד!$C$6:$C$8)/ניקוד!$C$6:$C$8+ניקוד!$F$6:$F$8))'
    put(ws, f'I{r}', f'=IF(H{r}>{best},"זוכים (+"&TEXT(H{r}-{best},"0.0")&")",IF(H{r}={best},"תיקו","מפסידים ("&TEXT(H{r}-{best},"0.0")&")"))', al=CEN)
    put(ws, f'J{r}', f'=(C{r}-B{r}*(הנחות!$B$6*הנחות!$B$5/365+הנחות!$B$7)-תמחור!$B$17)*הנחות!$B$4/12', ILS, font=BOLD, al=CEN)
    for col in 'EFJ':
        ws.conditional_formatting.add(f'{col}{r}', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
        ws.conditional_formatting.add(f'{col}{r}', CellIsRule(operator='greaterThanOrEqual', formula=['0'], fill=GRN))
put(ws, 'A14', 'הנחת איזון – גולמי (רק רישוי):', font=BOLD)
put(ws, 'E14', '=1-תמחור!H13/תמחור!D13', PCT, font=BOLD, al=CEN)
put(ws, 'A15', 'הנחת איזון – נקי שנה 1 (כולל שירות, מימון, ערבות):', font=BOLD)
put(ws, 'E15', '=תמחור!B24', PCT, font=BOLD, al=CEN)
put(ws, 'A17', 'ההנחה הנבחרת נקבעת בתמחור!F3. "מול המתחרה הטוב" – לפי הנחות המתחרים ומספר ההמלצות בגיליון "ניקוד".')

# ---------------------------------------------------------------- תרחישים
ws = sheet('תרחישים', {'A': 52, 'B': 14, 'C': 16, 'D': 60})
put(ws, 'A1', 'תרחישי סיכון', font=TITLE)
head(ws, 3, ['תרחיש', 'קלט', 'השפעה ($)', 'הסבר'])
S = [
    (4, 'הפסקה מוקדמת: חודש בשנת ההתחייבות שבו העירייה מפסיקה (9.4)', 6,
     '=-תמחור!H13*(12-B4)/12', 'NCE: רישיון שנתי לא ניתן לביטול – משלמים ל-Microsoft עד סוף השנה, והעירייה לא משלמת (שאלות הבהרה 3, 22)'),
    (5, 'הקטנת כמות באמצע שנה (שיעור מהרישיונות) – 1.5, 5.5', 0.2,
     '=-תמחור!H13*B5*0.5', 'בממוצע חצי שנה של רישיונות שאי אפשר להפחית מול Microsoft'),
    (6, 'איחור בהזמנה הראשונית (ימים) – פיצוי 10% ליום עד 100% (הסכם 7.2)', 3,
     '=-MIN(1,0.1*B6)*תמחור!G13*0.5', 'הנחה: ההזמנה הראשונית = חצי מהכמות לשנה. 10 ימי איחור = כל התמורה'),
    (7, 'העלאת מחירון Microsoft באמצע ההתקשרות (שיעור)', 0.1,
     '=-תמחור!H13*B7*1.5', 'מחיר קבוע ל-36 ח\'. העלאה בתחילת שנה 2 = 1.5 שנים של עלות גבוהה (בהנחת ממוצע)'),
    (8, 'פיצול הזכייה (שיעור מהכמות שנקבל)', 0.5,
     '=(תמחור!I13-תמחור!B16)*B8-תמחור!B15-תמחור!B17-תמחור!B18', 'המרווח יורד לפי הכמות, עלות השירות והערבות נשארות (1.12, 9.2)'),
]
for r, k, v, f, note in S:
    put(ws, f'A{r}', k)
    put(ws, f'B{r}', v, PCT if isinstance(v, float) and v < 1 else '0', font=BLUE, fill=YEL, al=CEN)
    put(ws, f'C{r}', f, USD0, font=BOLD, al=CEN)
    put(ws, f'D{r}', note)
    ws.conditional_formatting.add(f'C{r}', CellIsRule(operator='lessThan', formula=['0'], fill=RED))
put(ws, 'A10', 'לשם השוואה: רווח שנה 1 ($)', font=BOLD)
put(ws, 'C10', '=תמחור!B18', USD0, font=BOLD, al=CEN)
put(ws, 'A11', 'החשיפה בהפסקה מוקדמת (₪)', font=BOLD)
put(ws, 'C11', '=C4*הנחות!B4', ILS, font=BOLD, al=CEN)

# ---------------------------------------------------------------- תזרים
ws = sheet('תזרים', {'A': 8, 'B': 14, 'C': 14, 'D': 14, 'E': 14, 'F': 16})
put(ws, 'A1', 'תזרים חודשי ($) – חיוב חודשי של 1/12 מהמחיר השנתי, גבייה אחרי ~2.5 חודשים, תשלום למפיץ באותו חודש', font=TITLE)
head(ws, 3, ['חודש', 'חיוב', 'גבייה', 'עלות רישוי', 'עלות שירות וערבות', 'מצטבר'])
lag = 3  # חודש החשבון + שוטף 45 ≈ גבייה בחודש ה-3
for m in range(1, 37):
    r = 3 + m
    yr = (m - 1) // 12  # 0,1,2 – העלאת מחירון בשנים 2–3
    put(ws, f'A{r}', m, '0', al=CEN)
    put(ws, f'B{r}', '=תמחור!$G$13/12', USD0, al=CEN)
    put(ws, f'C{r}', f'=B{r - lag}' if m > lag else 0, USD0, al=CEN)
    put(ws, f'D{r}', f'=-תמחור!$H$13/12*(1+הנחות!$B$9)^{yr}', USD0, al=CEN)
    put(ws, f'E{r}', '=-(תמחור!$B$15+תמחור!$B$17)/12' + ('-הנחות!$B$16/הנחות!$B$4' if m == 1 else ''), USD0, al=CEN)
    put(ws, f'F{r}', f'=C{r}+D{r}+E{r}' + (f'+F{r - 1}' if m > 1 else ''), USD0, font=BOLD, al=CEN)
put(ws, 'A41', 'גבייה אחרי חודש 36 (3 חודשים אחרונים) – נכנסת אחרי סיום ההתקשרות', font=BOLD)
put(ws, 'F41', '=F39+3*B39', USD0, font=BOLD, al=CEN)
put(ws, 'A42', 'שיא החשיפה התזרימית ($)', font=BOLD)
put(ws, 'F42', '=MIN(F4:F39)', USD0, font=BOLD, al=CEN)
put(ws, 'A43', 'NPV ($)', font=BOLD)
put(ws, 'F43', '=NPV((1+הנחות!B18)^(1/12)-1,C4:C39)+NPV((1+הנחות!B18)^(1/12)-1,D4:D39)+NPV((1+הנחות!B18)^(1/12)-1,E4:E39)'
              '+3*B39/(1+הנחות!B18)^(39/12)', USD0, font=BOLD, al=CEN)

# ---------------------------------------------------------------- החלטת הגשה
ws = sheet('החלטת הגשה', {'A': 30, 'B': 10, 'C': 10, 'D': 12, 'E': 70})
put(ws, 'A1', 'החלטת הגשה (Go / No-Go) – ציון 1–5 לכל קריטריון', font=TITLE)
head(ws, 3, ['קריטריון', 'משקל', 'ציון 1–5', 'משוקלל', 'הנימוק'])
G = [
    ('עמידה בתנאי סף', 0.20, 3, 'לא ידוע: Microsoft Partner על שם הישות המגישה + 3 גופים ציבוריים עם רישיונות ושירות (שאלות פנימיות 1–3). ציון נמוך = לא מגישים'),
    ('רווחיות צפויה', 0.20, 2, 'מכרז רישוי: מרווח של אחוזים בודדים על כ-$73 אלף לשנה. המחיר קבוע ל-36 ח\''),
    ('ערך אסטרטגי ואפסייל', 0.15, 3, 'כניסה לעיריית דימונה; Copilot ו-Power BI – פתח לשירותים'),
    ('סיכון חוזי', 0.15, 2, 'פיצוי 10% ליום; הפסקה ב-30 יום מול התחייבות שנתית ל-Microsoft; מחיר קבוע מול העלאות מחירון'),
    ('יכולת הדגמה ואיכות', 0.15, 3, 'אין ראיון – רק המלצות (10%). תלוי במספר הגופים הציבוריים שימליצו'),
    ('תחרות וספק מכהן', 0.10, 2, 'ספק מכהן מכיר את ה-Tenant; מתחרים רבים בתחום הרישוי'),
    ('משאבים ולוח זמנים', 0.05, 2, '18 יום מהפרסום להגשה; הגשה ידנית בדימונה; הזמנה ראשונית תוך 3 ימי עסקים'),
]
for i, (k, w, s, why) in enumerate(G):
    r = 4 + i
    put(ws, f'A{r}', k)
    put(ws, f'B{r}', w, '0%', al=CEN)
    put(ws, f'C{r}', s, '0', font=BLUE, fill=YEL, al=CEN)
    put(ws, f'D{r}', f'=B{r}*C{r}', '0.00', al=CEN)
    put(ws, f'E{r}', why)
put(ws, 'A11', 'ציון משוקלל', font=BOLD, fill=TOT)
put(ws, 'B11', '=SUM(B4:B10)', '0%', font=BOLD, fill=TOT, al=CEN)
put(ws, 'D11', '=SUM(D4:D10)', '0.00', font=BOLD, fill=TOT, al=CEN)
put(ws, 'E11', '=IF(C4<=2,"לא להגיש – תנאי סף",IF(D11>=3.5,"להגיש",IF(D11>=2.75,"להגיש בתנאים (לפי תשובות ההבהרה)","לא להגיש")))',
    font=BOLD, fill=TOT)
put(ws, 'A13', 'כלל: 3.5 ומעלה – להגיש; 2.75–3.5 – בתנאים; מתחת – לא. ציון תנאי סף 2 ומטה – לא מגישים בכל מקרה (playbook §8).')

wb.save(OUT)
print('written', OUT)
