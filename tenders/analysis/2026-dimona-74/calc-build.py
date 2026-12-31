"""מחשבון העמסה – עיריית דימונה, מכרז 74/26 (רק 8 המוצרים של המכרז, בלי אופטימייז).

עלות הרכישה של HOT: מחירון נמבוס "עיריית דימונה – מחירי הוט, תשלום שנתי מראש" (מייל "מחירים דימונה", 30.12.2026),
מותאם לתשובות ההבהרה (30.12.2026): "Copilot" = Microsoft 365 Copilot Business; שורות "with copilot" = אותו מק"ט
כמו Business Standard / Premium (Copilot Chat כלול ברישיון) – תשובה 68 ורשימת המק"טים.
המחיר ללקוח = עלות × (1 + העמסה). העמסה כללית בתא C3; העמסה לשורה בעמודה E גוברת עליה.
התוצאה – המחיר ליחידה לשנה בדולר לפני מע"מ, למילוי במסמך ד' (בעט).

הרצה: python3 calc-build.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule

OUT = sys.argv[1]
F = 'Arial'
TITLE, BOLD, BLUE, NORM = Font(name=F, bold=True, size=14), Font(name=F, bold=True), Font(name=F, color='0000FF'), Font(name=F)
HDR, HFILL = Font(name=F, bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F4E79')
YEL, TOT = PatternFill('solid', fgColor='FFF2CC'), PatternFill('solid', fgColor='D9E2F3')
RED, GRN = PatternFill('solid', fgColor='F8CBAD'), PatternFill('solid', fgColor='E2EFDA')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
R_AL = Alignment(wrap_text=True, vertical='center', horizontal='right')
C_AL = Alignment(wrap_text=True, vertical='center', horizontal='center')
USD, USD0, ILS, PCT = '"$"#,##0.00', '"$"#,##0', '#,##0 "₪"', '0.0%'

# (מוצר כפי שמופיע במסמך ד', כמות, עלות HOT ליחידה לשנה $) – מחירון נמבוס
P = [
    ('Exchange Online (Plan 1)', 100, 42.00),
    ('Microsoft 365 Business Premium', 1, 224.40),
    ('Microsoft 365 Business Standard', 300, 142.80),
    ('Power BI Premium Per User', 2, 244.80),
    ('Power BI Pro', 6, 142.80),
    ('Copilot', 1, 214.20),  # Microsoft 365 Copilot Business – במחירון נמבוס CFQ7TTC0MM8R (CFQ7TTBZWGG1 מרשימת העירייה לא במחירון); אומת 31.12.2026
    ('Microsoft 365 business standard with copilot', 40, 142.80),  # תשובה 68: אותו מק"ט כ-Business Standard (CFQ7TTC0LDPB)
    ('Microsoft 365 business Premium with copilot', 5, 224.40),  # תשובה 68: אותו מק"ט כ-Business Premium (CFQ7TTC0LCHC)
]

wb = Workbook()
ws = wb.active
ws.title = 'מחשבון'
ws.sheet_view.rightToLeft = True
for col, w in {'A': 44, 'B': 9, 'C': 15, 'D': 15, 'E': 14, 'F': 13, 'G': 16, 'H': 16, 'I': 14, 'J': 11}.items():
    ws.column_dimensions[col].width = w


def put(ref, v, fmt=None, font=NORM, fill=None, al=R_AL):
    c = ws[ref]
    c.value, c.font, c.border, c.alignment = v, font, BOX, al
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill


put('A1', 'מחשבון העמסה – עיריית דימונה, מכרז 74/26 (תשלום שנתי מראש, $ לפני מע"מ)', font=TITLE)
ws.merge_cells('A1:J1')
put('A3', 'אחוז העמסה כללי (על עלות הרכישה)', font=BOLD)
put('C3', 0.04, PCT, font=BLUE, fill=YEL, al=C_AL)
put('D3', '← קלט. העמסה לשורה (עמודה E) גוברת', al=R_AL)
ws.merge_cells('D3:G3')
put('A4', 'שער דולר (₪ ל-$) – להצגה בשקלים בלבד', font=BOLD)
put('C4', 3.29, '0.00', font=BLUE, fill=YEL, al=C_AL)

heads = ['מוצר (כנוסח מסמך ד\')', 'כמות', 'עלות HOT ליחידה לשנה', 'סה"כ עלות לשנה', 'העמסה לשורה (ריק = כללי)',
         'העמסה בפועל', 'מחיר ליחידה לשנה – למסמך ד\'', 'סה"כ מחיר – למסמך ד\'', 'מרווח לשנה', 'מרווח %']
for i, h in enumerate(heads):
    c = ws.cell(row=6, column=i + 1, value=h)
    c.font, c.fill, c.alignment, c.border = HDR, HFILL, C_AL, BOX
ws.row_dimensions[6].height = 42

for k, (name, qty, cost) in enumerate(P):
    r = 7 + k
    put(f'A{r}', name)
    put(f'B{r}', qty, '0', font=BLUE, fill=YEL, al=C_AL)
    put(f'C{r}', cost, USD, font=BLUE, fill=YEL, al=C_AL)
    put(f'D{r}', f'=B{r}*C{r}', USD, al=C_AL)
    put(f'E{r}', None, PCT, font=BLUE, fill=YEL, al=C_AL)
    put(f'F{r}', f'=IF(E{r}="",$C$3,E{r})', PCT, al=C_AL)
    put(f'G{r}', f'=ROUND(C{r}*(1+F{r}),2)', USD, font=BOLD, al=C_AL)
    put(f'H{r}', f'=ROUND(B{r}*G{r},2)', USD, font=BOLD, al=C_AL)
    put(f'I{r}', f'=H{r}-D{r}', USD, al=C_AL)
    put(f'J{r}', f'=IF(H{r}=0,0,I{r}/H{r})', PCT, al=C_AL)

T = 7 + len(P)
put(f'A{T}', 'סה"כ לשנה ("ההצעה הכספית המשוקללת")', font=BOLD, fill=TOT)
for col in 'BDHI':
    put(f'{col}{T}', f'=SUM({col}7:{col}{T - 1})', '0' if col == 'B' else USD, font=BOLD, fill=TOT, al=C_AL)
for col in 'CEG':
    put(f'{col}{T}', None, fill=TOT)
put(f'F{T}', f'=IF(D{T}=0,0,I{T}/D{T})', PCT, font=BOLD, fill=TOT, al=C_AL)
put(f'J{T}', f'=IF(H{T}=0,0,I{T}/H{T})', PCT, font=BOLD, fill=TOT, al=C_AL)

S = T + 2
put(f'A{S}', 'בשקלים (לפי השער בתא C4)', font=BOLD)
put(f'A{S + 1}', 'סה"כ הצעה לשנה (₪, לפני מע"מ)')
put(f'D{S + 1}', f'=H{T}*$C$4', ILS, font=BOLD, al=C_AL)
put(f'A{S + 2}', 'מרווח לשנה (₪)')
put(f'D{S + 2}', f'=I{T}*$C$4', ILS, font=BOLD, al=C_AL)
put(f'A{S + 3}', 'מרווח ל-36 חודשים (₪, אם יממשו את כל האופציות)')
put(f'D{S + 3}', f'=I{T}*$C$4*3', ILS, font=BOLD, al=C_AL)
for ref in (f'D{S + 2}', f'D{S + 3}', f'I{T}'):
    ws.conditional_formatting.add(ref, CellIsRule(operator='lessThan', formula=['0'], fill=RED))
    ws.conditional_formatting.add(ref, CellIsRule(operator='greaterThanOrEqual', formula=['0'], fill=GRN))

N = S + 5
put(f'A{N}', 'הערות (מנמבוס ומהמכרז)', font=BOLD)
notes = [
    'למילוי במסמך ד\': עמודות G ו-H בלבד – בעט, בדולר, לפני מע"מ, זהה בשני העותקים. מותר להוסיף שורת סה"כ (תשובת הבהרה 67).',
    'עמודה H = כמות × מחיר ליחידה (מעוגל ל-2 ספרות) – כך שהכפל בטופס יהיה מדויק.',
    'לפי תשובות ההבהרה (30.12.2026): "Copilot" = Microsoft 365 Copilot Business (מק"ט נמבוס CFQ7TTC0MM8R, $214.20 בהתחייבות שנתית מראש – אומת מול המחירון; המק"ט CFQ7TTBZWGG1 שבתשובות ההבהרה אינו במחירון); שורות "with copilot" = אותו מק"ט כמו Standard / Premium (תשובה 68).',
    'תשובה 132: הרכישה תבוצע לפי הכמות המותרת (מגבלת 300 ל-Business). מחירים קבועים ל-12 חודשי ההתקשרות; באופציה – לפי שיעור העלאת Microsoft (תשובות 2, 4). תשלום פעם אחת עם קבלת הרישיונות (תשובה 115).',
    'ייתכן שהעירייה זכאית לתמחור Government – לבדוק מול C-Data (לפי נמבוס).',
    'תשלום שוטף + 45 מאישור החשבון (תשובה 81) – מימון ≈ 1% מההכנסה, לא כלול כאן.',
]
for i, t in enumerate(notes):
    put(f'A{N + 1 + i}', '• ' + t)
    ws.merge_cells(f'A{N + 1 + i}:J{N + 1 + i}')

# ---- רגישות להעמסה
ws2 = wb.create_sheet('רגישות')
ws2.sheet_view.rightToLeft = True
for col, w in {'A': 14, 'B': 16, 'C': 16, 'D': 12, 'E': 16, 'F': 18}.items():
    ws2.column_dimensions[col].width = w
for i, h in enumerate(['העמסה', 'סה"כ הצעה לשנה $', 'מרווח לשנה $', 'מרווח %', 'מרווח לשנה ₪', 'מרווח 36 ח\' ₪']):
    c = ws2.cell(row=2, column=i + 1, value=h)
    c.font, c.fill, c.alignment, c.border = HDR, HFILL, C_AL, BOX
ws2['A1'] = 'כל המוצרים באותה העמסה'
ws2['A1'].font = BOLD
for i, m in enumerate([0, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.10, 0.12, 0.15, 0.20]):
    r = 3 + i
    vals = [
        (m, PCT),
        (f"=SUMPRODUCT(מחשבון!$B$7:$B${T - 1},ROUND(מחשבון!$C$7:$C${T - 1}*(1+A{r}),2))", USD0),
        (f'=B{r}-מחשבון!$D${T}', USD0),
        (f'=IF(B{r}=0,0,C{r}/B{r})', PCT),
        (f'=C{r}*מחשבון!$C$4', ILS),
        (f'=E{r}*3', ILS),
    ]
    for j, (v, fmt) in enumerate(vals):
        c = ws2.cell(row=r, column=j + 1, value=v)
        c.number_format, c.border, c.alignment = fmt, BOX, C_AL
        c.font = BLUE if j == 0 else NORM
        if j == 0:
            c.fill = YEL

wb.save(OUT)
print('written', OUT)
