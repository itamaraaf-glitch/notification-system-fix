"""מודל כלכלי – עיריית גבעתיים, מכרז מסגרת 29/2026: אינטרנט לאתרי העירייה ומוסדות החינוך.
מחיר חודשי אחד לאתר (באנדל ספק + תשתית 100/10, נתב LAN/Wi-Fi, התקנה ותחזוקה). ניקוד: מחיר בלבד.
כל העלויות – הערכות (צהוב) לאמת מול המחלקות.

הרצה: python3 model.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule, CellIsRule

OUT = sys.argv[1]
F = 'Arial'
BLUE, BLACK, BOLD = Font(name=F, color='0000FF'), Font(name=F), Font(name=F, bold=True)
TITLE, HDR = Font(name=F, bold=True, size=14), Font(name=F, bold=True, color='FFFFFF')
HFILL, YEL = PatternFill('solid', fgColor='1F4E79'), PatternFill('solid', fgColor='FFFF00')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
ILS, ILS2, PCT, NUM = '#,##0 ₪;(#,##0 ₪);-', '#,##0.00 ₪;(#,##0.00 ₪);-', '0.0%;[Red]-0.0%;-', '#,##0;(#,##0);-'
WRAP = Alignment(wrap_text=True, vertical='top', horizontal='right')
TL = [('עובר', '006100', 'C6EFCE'), ('גבולי', '9C5700', 'FFEB9C'), ('לא עובר', '9C0006', 'FFC7CE')]

wb = Workbook()


def sheet(name, widths, first=False):
    ws = wb.active if first else wb.create_sheet(name)
    ws.title = name
    ws.sheet_view.rightToLeft = True
    for c, w in widths.items():
        ws.column_dimensions[c].width = w
    return ws


def put(ws, ref, val, font=BLACK, fmt=None, fill=None):
    c = ws[ref]
    c.value, c.font, c.border = val, font, BOX
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    return c


def header(ws, row, labels, col=1):
    for i, t in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=t)
        c.font, c.fill, c.border = HDR, HFILL, BOX
        c.alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
    ws.row_dimensions[row].height = 34


def traffic(ws, rng):
    first = rng.split(':')[0]
    for txt, fc, bg in TL:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},{len(txt)})="{txt}"'], stopIfTrue=True,
                                                       font=Font(name=F, bold=True, color=fc), fill=PatternFill('solid', fgColor=bg)))


H = "'הנחות'!"

# ------------------------------------------------------------------ מקרא
ws = sheet('מקרא', {'A': 110}, first=True)
for i, (t, f) in enumerate([
    ('מודל כלכלי – עיריית גבעתיים, מכרז מסגרת 29/2026: אינטרנט לאתרי העירייה ומוסדות החינוך', TITLE),
    ('ניקוד: מחיר בלבד (100 נק\' – הזול / המוצע). שני זוכים: הזול מקבל את רוב ההזמנות, השני – לפי צורך. כ-100 אתרים, ללא התחייבות להיקף. 12 ח\' + 4 אופציות (עד 5 שנים). הפסקה בכל עת ב-30 יום התראה. הצמדה למדד מהשנה השנייה. שוטף + 45. ערבות ביצוע 20,000 ₪.', BOLD),
    ('מוסכמות: כחול על צהוב = קלט / הערכה לאמת. שחור = נוסחה.', BLACK),
    ('עודכן לפי תשובות ההבהרה (29.12.2026): מחירון "ספק בלבד" בוטל; סינון ISP לכל המנויים, כלול במחיר; נתב 4×1Gbps + לחצן Wi-Fi פיזי; פורטל עם ניצולת / Up/Down; אין יתירות ואין קצבים גבוהים; כל טכנולוגיה מותרת; SLA 3 ימי עבודה, זמינות בממוצע ארגוני; חידוש אוטומטי כל 12 חודשים; בזק בינלאומי מגישה (300/100). הכנסה מ-IP קבוע (15 ₪ למנוי דורש) – לא במודל (שמרני).', BOLD),
    ('גיליונות: הנחות – עלויות ותנאים | תמחור ותחרות – המחיר שלנו, מקום, רווח ורמזור | רגישות – מחירים חלופיים | תזרים – 60 חודשים | הפסקה מוקדמת – רווח אם העירייה מפסיקה אחרי N חודשים.', BLACK),
], start=1):
    c = ws.cell(row=i, column=1, value=t)
    c.font, c.alignment = f, Alignment(wrap_text=True, horizontal='right')

# ------------------------------------------------------------------ הנחות
ws = sheet('הנחות', {'A': 52, 'B': 14, 'C': 70})
ws['A1'] = 'הנחות (הערכות – לאמת מול המחלקות)'
ws['A1'].font = TITLE
header(ws, 3, ['הנחה', 'ערך', 'הסבר'])
rows = [
    (4, 'המחיר החודשי שלנו לאתר (לפני מע"מ)', 180, ILS, 'הקלט המרכזי – נספח ו\' 14. כולל ספק + תשתית + נתב + התקנה + תחזוקה.'),
    (5, 'מספר אתרים', 100, NUM, 'מפרט 3: כ-100 משתמשים / אתרים (הערכה, לא מחייב). רשימות אתרים צורפו לתשובות ההבהרה – ייתכנו כמה אתרים באותה כתובת.'),
    (6, 'חלק האתרים שיוזמנו מאיתנו', 1.0, PCT, 'מקום ראשון = רוב ההזמנות; מקום שני – לפי צורך (להזין למשל 10%).'),
    (7, 'חלק האתרים On-Net (תשתית קיימת)', 0.9, PCT, 'לאמת מול הנדסה לפי רשימות האתרים (תשובות ההבהרה). אין העדפה טכנולוגית – כל תשתית שנותנת 100/10.'),
    (8, 'עלות תשתית 100/10 לאתר לחודש', 85, ILS, 'הערכה – הנדסת רשת. 100/10 מאושר; אין יתירות / קו גיבוי ואין קצבים גבוהים.'),
    (9, 'עלות ספק (ISP) + סינון ברמת ISP לאתר לחודש', 12, ILS, 'הערכה. סינון בסיסי (סעיף 4ט לחוק התקשורת) לכל המנויים, כלול במחיר, בלי Agents ובלי Firewall. מחירון "ספק בלבד" בוטל.'),
    (10, 'עלות תמיכה, מוקד ותחזוקה לאתר לחודש', 10, ILS, 'מוקד 24/7 = מענה ראשוני ואבחון מרחוק; פתרון עד 3 ימי עבודה. פורטל עם ניצולת רוחב פס / סטטוס Up/Down בזמן אמת.'),
    (11, 'נתב LAN/Wi-Fi לאתר (חד-פעמי)', 350, ILS, '4 פורטי LAN 1Gbps + לחצן Wi-Fi פיזי על המארז (נגיש לצוות העירייה), ניהול מרוחק + גישה לעירייה. לאשר דגם ומחיר מול CPE.'),
    (12, 'התקנה לאתר On-Net (חד-פעמי)', 300, ILS, 'טכנאי עם אישור משטרה למוסדות חינוך.'),
    (13, 'התקנה לאתר Off-Net (חד-פעמי)', 2500, ILS, 'חיבור תשתית חדש – הערכה גסה.'),
    (14, 'חודשי התקשרות צפויים', 60, '0', '12 בסיס + 4 אופציות; חידוש אוטומטי כל 12 חודשים אלא אם העירייה מודיעה על סיום (תשובות ההבהרה). שמרני: 12.'),
    (15, 'פיגור תשלום (חודשים)', 2, '0', 'שוטף + 45 מאישור החשבון; חשבון עד ה-5 בחודש.'),
    (16, 'מדד שנתי (הצמדה מהשנה השנייה)', 0.025, PCT, 'חוזה 5.8 – גם העלויות עולות.'),
    (17, 'שיעור היוון שנתי', 0.08, PCT, ''),
    (18, 'עלות ערבות ביצוע לשנה', 300, ILS, '20,000 ₪ × ~1.5% עמלה.'),
]
for r, lab, val, fmt, note in rows:
    put(ws, f'A{r}', lab).alignment = WRAP
    put(ws, f'B{r}', val, BLUE, fmt, YEL)
    put(ws, f'C{r}', note).alignment = WRAP
put(ws, 'A20', 'נגזרות', BOLD)
der = [
    (21, 'אתרים שלנו', '=ROUND(B5*B6,0)', NUM),
    (22, 'עלות חודשית לאתר', '=B8+B9+B10', ILS2),
    (23, 'עלות חד-פעמית ממוצעת לאתר', '=B11+B7*B12+(1-B7)*B13', ILS2),
    (24, 'מחיר איזון לאתר (בלי רווח, לאורך B14 חודשים)', '=B22+B23/B14+B18/12/B21', ILS2),
    (25, 'מחיר איזון אם העירייה מפסיקה אחרי 12 חודשים', '=B22+B23/12+B18/12/B21', ILS2),
]
for r, lab, f_, fmt in der:
    put(ws, f'A{r}', lab).alignment = WRAP
    put(ws, f'B{r}', f_, BOLD, fmt)

# ------------------------------------------------------------------ תמחור ותחרות
ws = sheet('תמחור ותחרות', {'A': 44, 'B': 16, 'C': 16, 'D': 14, 'E': 40})
ws['A1'] = 'המחיר שלנו מול המתחרים (ניקוד: מחיר בלבד)'
ws['A1'].font = TITLE
header(ws, 3, ['מציע', 'מחיר חודשי לאתר', 'ניקוד (100 × הזול / המוצע)', 'מקום', 'הערה'])
bids = [('HOT (אנחנו)', f'={H}B4', ''), ('בזק בינלאומי', 160, 'מציע ודאי (שאלת הבהרה: 300/100). מחיר – הערכה'),
        ('מתחרה 2', 190, 'הערכה'), ('מתחרה 3', 220, 'הערכה'), ('הספק הנוכחי (מחיר היום)', 200, 'לברר')]
for i, (n, v, note) in enumerate(bids):
    r = 4 + i
    put(ws, f'A{r}', n, BOLD if i == 0 else BLACK)
    put(ws, f'B{r}', v, BLACK if i == 0 else BLUE, ILS, None if i == 0 else YEL)
    put(ws, f'C{r}', f'=100*MIN($B$4:$B$8)/B{r}', fmt='0.0')
    put(ws, f'D{r}', f'=RANK(B{r},$B$4:$B$8,1)', fmt='0')
    put(ws, f'E{r}', note).alignment = WRAP
put(ws, 'A10', 'רווחיות (לפי האתרים שלנו)', BOLD)
header(ws, 11, ['מדד', 'ערך', 'הערה'])
kp = [
    (12, 'הכנסה חודשית', f'={H}B4*{H}B21', ILS, ''),
    (13, 'עלות חודשית', f'={H}B22*{H}B21+{H}B18/12', ILS, ''),
    (14, 'השקעה חד-פעמית (נתבים + התקנות)', f'={H}B23*{H}B21', ILS, ''),
    (15, 'מרווח חודשי (%)', '=IF(B12>0,(B12-B13)/B12,0)', PCT, ''),
    (16, 'רווח לתקופה (B14 חודשים, נומינלי, בלי מדד)', f'=(B12-B13)*{H}B14-B14', ILS, ''),
    (17, 'החזר ההשקעה (חודשים)', '=IF(B12-B13>0,B14/(B12-B13),"אין החזר")', '0.0', 'אם העירייה מפסיקה לפני זה – הפסד.'),
    (18, 'NPV (תזרים)', "='תזרים'!C3", ILS, ''),
]
for r, lab, f_, fmt, note in kp:
    put(ws, f'A{r}', lab).alignment = WRAP
    put(ws, f'B{r}', f_, BOLD if r in (16, 18) else BLACK, fmt)
    put(ws, f'C{r}', note).alignment = WRAP
put(ws, 'A20', 'רמזור', TITLE).border = Border()
header(ws, 21, ['בדיקה', 'ערך', 'סטטוס'])
chk = [
    (22, 'מקום במכרז', '=D4', '0', '=IF(B22=1,"עובר – מקום ראשון (רוב ההזמנות)",IF(B22=2,"גבולי – מקום שני (הזמנות לפי צורך)","לא עובר – לא זוכים"))'),
    (23, 'המחיר מול מחיר האיזון (B14 חודשים)', f'={H}B4-{H}B24', ILS2, '=IF(B23>=0.15*' + H + 'B4,"עובר",IF(B23>=0,"גבולי – מרווח נמוך","לא עובר – מתחת לאיזון"))'),
    (24, 'עמידות להפסקה אחרי 12 חודשים', f'={H}B4-{H}B25', ILS2, '=IF(B24>=0,"עובר","גבולי – הפסד אם מופסק אחרי שנה")'),
    (25, 'NPV', '=B18', ILS, '=IF(B25>0,"עובר","לא עובר – NPV שלילי")'),
    (26, 'שורה תחתונה', None, None, '=IF(COUNTIF(C22:C25,"לא עובר*")>0,"לא עובר",IF(COUNTIF(C22:C25,"גבולי*")>0,"גבולי","עובר"))'),
]
for r, lab, v, fmt, st in chk:
    put(ws, f'A{r}', lab, BOLD if r == 26 else BLACK).alignment = WRAP
    put(ws, f'B{r}', v, fmt=fmt)
    put(ws, f'C{r}', st, BOLD).alignment = Alignment(horizontal='center', wrap_text=True)
    ws.row_dimensions[r].height = 28
ws.merge_cells('C21:E21')
for r in range(22, 27):
    ws.merge_cells(f'C{r}:E{r}')
traffic(ws, 'C22:C26')

# ------------------------------------------------------------------ רגישות
ws = sheet('רגישות', {c: 15 for c in 'ABCDEFG'})
ws['A1'] = 'רגישות למחיר החודשי (שאר ההנחות קבועות)'
ws['A1'].font = TITLE
header(ws, 3, ['מחיר לאתר', 'ניקוד', 'מקום', 'מרווח', 'רווח לתקופה', 'החזר (חודשים)', 'רווח אם מופסק ב-12'])
T = "'תמחור ותחרות'!"
for i, price in enumerate(range(110, 251, 10)):
    r = 4 + i
    put(ws, f'A{r}', price, BLUE, ILS)
    put(ws, f'B{r}', f'=100*MIN(A{r},MIN({T}$B$5:$B$8))/A{r}', fmt='0.0')
    put(ws, f'C{r}', f'=COUNTIF({T}$B$5:$B$8,"<"&A{r})+1', fmt='0')
    put(ws, f'D{r}', f'=(A{r}-{H}$B$22)/A{r}', fmt=PCT)
    put(ws, f'E{r}', f'=((A{r}-{H}$B$22)*{H}$B$14-{H}$B$23)*{H}$B$21-{H}$B$18*{H}$B$14/12', fmt=ILS)
    put(ws, f'F{r}', f'=IF(A{r}>{H}$B$22,{H}$B$23/(A{r}-{H}$B$22),"—")', fmt='0.0')
    put(ws, f'G{r}', f'=((A{r}-{H}$B$22)*12-{H}$B$23)*{H}$B$21-{H}$B$18', fmt=ILS)
RL = 4 + len(range(110, 251, 10)) - 1
ws.conditional_formatting.add(f'E4:E{RL}', CellIsRule(operator='lessThan', formula=['0'], font=Font(name=F, color='C00000')))
ws.conditional_formatting.add(f'G4:G{RL}', CellIsRule(operator='lessThan', formula=['0'], font=Font(name=F, color='C00000')))

# ------------------------------------------------------------------ תזרים
ws = sheet('תזרים', {c: 14 for c in 'ABCDEFG'})
ws['A1'] = 'תזרים חודשי (60 חודשים)'
ws['A1'].font = TITLE
R1, N = 7, 60
put(ws, 'A2', 'רווח לתקופה', BOLD)
put(ws, 'C2', f'=SUM(D{R1}:D{R1 + N})', BOLD, ILS)
put(ws, 'A3', 'NPV', BOLD)
put(ws, 'C3', f'=F{R1}+NPV({H}B17/12,F{R1 + 1}:F{R1 + N})', BOLD, ILS)
put(ws, 'A4', 'חשיפה מרבית', BOLD)
put(ws, 'C4', f'=MIN(G{R1}:G{R1 + N})', BOLD, ILS)
header(ws, 6, ['חודש', 'הכנסה (צבירה)', 'עלות', 'רווח (צבירה)', 'תקבול', 'תזרים נטו', 'מצטבר'])
for m in range(0, N + 1):
    r = R1 + m
    act = f'AND(A{r}>=1,A{r}<={H}$B$14)'
    idx = f'(1+{H}$B$16)^INT(MAX(0,A{r}-1)/12)'
    put(ws, f'A{r}', m, fmt='0')
    put(ws, f'B{r}', f'=IF({act},{H}$B$4*{H}$B$21*{idx},0)', fmt=ILS)
    put(ws, f'C{r}', f'=IF({act},({H}$B$22*{H}$B$21+{H}$B$18/12)*{idx},0)+IF(A{r}=1,{H}$B$23*{H}$B$21,0)', fmt=ILS)
    put(ws, f'D{r}', f'=B{r}-C{r}', fmt=ILS)
    put(ws, f'E{r}', f'=IF(A{r}-{H}$B$15>=1,INDEX($B${R1}:$B${R1 + N},A{r}-{H}$B$15+1),0)', fmt=ILS)
    put(ws, f'F{r}', f'=E{r}-C{r}', fmt=ILS)
    put(ws, f'G{r}', f'=F{r}' if m == 0 else f'=G{r - 1}+F{r}', fmt=ILS)
ws.freeze_panes = f'B{R1}'

# ------------------------------------------------------------------ הפסקה מוקדמת
ws = sheet('הפסקה מוקדמת', {'A': 30, 'B': 18, 'C': 18})
ws['A1'] = 'רווח מצטבר אם העירייה מפסיקה אחרי N חודשים (התראה 30 יום, בלי פיצוי)'
ws['A1'].font = TITLE
header(ws, 3, ['חודשים עד ההפסקה', 'רווח מצטבר (נומינלי)', 'סטטוס'])
for i, n in enumerate([3, 6, 9, 12, 18, 24, 36, 48, 60]):
    r = 4 + i
    put(ws, f'A{r}', n, fmt='0')
    put(ws, f'B{r}', f'=(({H}$B$4-{H}$B$22)*A{r}-{H}$B$23)*{H}$B$21-{H}$B$18*A{r}/12', fmt=ILS)
    put(ws, f'C{r}', f'=IF(B{r}>=0,"עובר","לא עובר – הפסד")', BOLD)
traffic(ws, 'C4:C12')

wb.save(OUT)
print('saved', OUT)
