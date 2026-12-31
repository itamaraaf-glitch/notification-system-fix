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

# (מוצר כפי שמופיע במסמך ד', מק"ט נמבוס, כמות, עלות HOT ליחידה לשנה $) – מחירון נמבוס
P = [
    ('Exchange Online (Plan 1)', 'CFQ7TTC0LH16', 100, 42.00),
    ('Microsoft 365 Business Premium', 'CFQ7TTC0LCHC', 1, 224.40),
    ('Microsoft 365 Business Standard', 'CFQ7TTC0LDPB', 300, 142.80),
    ('Power BI Premium Per User', 'CFQ7TTC0HL8W', 2, 244.80),
    ('Power BI Pro', 'CFQ7TTC0LHSF', 6, 142.80),
    ('Copilot', 'CFQ7TTC0MM8R', 1, 214.20),  # Microsoft 365 Copilot Business – במחירון נמבוס CFQ7TTC0MM8R (CFQ7TTBZWGG1 מרשימת העירייה לא במחירון); אומת 31.12.2026
    ('Microsoft 365 business standard with copilot', 'CFQ7TTC0LDPB', 40, 142.80),  # תשובה 68: אותו מק"ט כ-Business Standard (CFQ7TTC0LDPB)
    ('Microsoft 365 business Premium with copilot', 'CFQ7TTC0LCHC', 5, 224.40),  # תשובה 68: אותו מק"ט כ-Business Premium (CFQ7TTC0LCHC)
]

wb = Workbook()
ws = wb.active
ws.title = 'מחשבון'
ws.sheet_view.rightToLeft = True
for col, w in {'A': 44, 'B': 16, 'C': 9, 'D': 15, 'E': 15, 'F': 14, 'G': 13, 'H': 16, 'I': 16, 'J': 14, 'K': 11}.items():
    ws.column_dimensions[col].width = w


def put(ref, v, fmt=None, font=NORM, fill=None, al=R_AL):
    c = ws[ref]
    c.value, c.font, c.border, c.alignment = v, font, BOX, al
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill


put('A1', 'מחשבון העמסה – עיריית דימונה, מכרז 74/26 (תשלום שנתי מראש, $ לפני מע"מ)', font=TITLE)
ws.merge_cells('A1:K1')
put('A3', 'אחוז העמסה כללי (על עלות הרכישה)', font=BOLD)
put('C3', 0.04, PCT, font=BLUE, fill=YEL, al=C_AL)
put('D3', '← קלט. העמסה לשורה (עמודה F) גוברת', al=R_AL)
ws.merge_cells('D3:G3')
put('A4', 'שער דולר (₪ ל-$) – להצגה בשקלים בלבד', font=BOLD)
put('C4', 3.29, '0.00', font=BLUE, fill=YEL, al=C_AL)

heads = ['מוצר (כנוסח מסמך ד\')', 'מק"ט (מחירון נמבוס)', 'כמות', 'עלות HOT ליחידה לשנה', 'סה"כ עלות לשנה', 'העמסה לשורה (ריק = כללי)',
         'העמסה בפועל', 'מחיר ליחידה לשנה – למסמך ד\'', 'סה"כ מחיר – למסמך ד\'', 'מרווח לשנה', 'מרווח %']
for i, h in enumerate(heads):
    c = ws.cell(row=6, column=i + 1, value=h)
    c.font, c.fill, c.alignment, c.border = HDR, HFILL, C_AL, BOX
ws.row_dimensions[6].height = 42

for k, (name, sku, qty, cost) in enumerate(P):
    r = 7 + k
    put(f'A{r}', name)
    put(f'B{r}', sku, al=C_AL)
    put(f'C{r}', qty, '0', font=BLUE, fill=YEL, al=C_AL)
    put(f'D{r}', cost, USD, font=BLUE, fill=YEL, al=C_AL)
    put(f'E{r}', f'=C{r}*D{r}', USD, al=C_AL)
    put(f'F{r}', None, PCT, font=BLUE, fill=YEL, al=C_AL)
    put(f'G{r}', f'=IF(F{r}="",$C$3,F{r})', PCT, al=C_AL)
    put(f'H{r}', f'=ROUND(D{r}*(1+G{r}),2)', USD, font=BOLD, al=C_AL)
    put(f'I{r}', f'=ROUND(C{r}*H{r},2)', USD, font=BOLD, al=C_AL)
    put(f'J{r}', f'=I{r}-E{r}', USD, al=C_AL)
    put(f'K{r}', f'=IF(I{r}=0,0,J{r}/I{r})', PCT, al=C_AL)

T = 7 + len(P)
put(f'A{T}', 'סה"כ לשנה ("ההצעה הכספית המשוקללת")', font=BOLD, fill=TOT)
for col in 'CEIJ':
    put(f'{col}{T}', f'=SUM({col}7:{col}{T - 1})', '0' if col == 'C' else USD, font=BOLD, fill=TOT, al=C_AL)
for col in 'BDFH':
    put(f'{col}{T}', None, fill=TOT)
put(f'G{T}', f'=IF(E{T}=0,0,J{T}/E{T})', PCT, font=BOLD, fill=TOT, al=C_AL)
put(f'K{T}', f'=IF(I{T}=0,0,J{T}/I{T})', PCT, font=BOLD, fill=TOT, al=C_AL)

S = T + 2
put(f'A{S}', 'בשקלים (לפי השער בתא C4)', font=BOLD)
put(f'A{S + 1}', 'סה"כ הצעה לשנה (₪, לפני מע"מ)')
put(f'D{S + 1}', f'=I{T}*$C$4', ILS, font=BOLD, al=C_AL)
put(f'A{S + 2}', 'מרווח לשנה (₪)')
put(f'D{S + 2}', f'=J{T}*$C$4', ILS, font=BOLD, al=C_AL)
put(f'A{S + 3}', 'מרווח ל-36 חודשים (₪, אם יממשו את כל האופציות)')
put(f'D{S + 3}', f'=J{T}*$C$4*3', ILS, font=BOLD, al=C_AL)
for ref in (f'D{S + 2}', f'D{S + 3}', f'J{T}'):
    ws.conditional_formatting.add(ref, CellIsRule(operator='lessThan', formula=['0'], fill=RED))
    ws.conditional_formatting.add(ref, CellIsRule(operator='greaterThanOrEqual', formula=['0'], fill=GRN))

N = S + 5
put(f'A{N}', 'הערות (מנמבוס ומהמכרז)', font=BOLD)
notes = [
    'למילוי במסמך ד\': עמודות H ו-I בלבד – בעט, בדולר, לפני מע"מ, זהה בשני העותקים. מותר להוסיף שורת סה"כ (תשובת הבהרה 67).',
    'עמודה I = כמות × מחיר ליחידה (מעוגל ל-2 ספרות) – כך שהכפל בטופס יהיה מדויק.',
    'לפי תשובות ההבהרה (30.12.2026): "Copilot" = Microsoft 365 Copilot Business (מק"ט נמבוס CFQ7TTC0MM8R, $214.20 בהתחייבות שנתית מראש – אומת מול המחירון; המק"ט CFQ7TTBZWGG1 שבתשובות ההבהרה אינו במחירון); שורות "with copilot" = אותו מק"ט כמו Standard / Premium (תשובה 68).',
    'תשובה 132: הרכישה תבוצע לפי הכמות המותרת (מגבלת 300 ל-Business). מחירים קבועים ל-12 חודשי ההתקשרות; באופציה – לפי שיעור העלאת Microsoft (תשובות 2, 4). תשלום פעם אחת עם קבלת הרישיונות (תשובה 115).',
    'ייתכן שהעירייה זכאית לתמחור Government – לבדוק מול C-Data (לפי נמבוס).',
    'תשלום שוטף + 45 מאישור החשבון (תשובה 81) – מימון ≈ 1% מההכנסה, לא כלול כאן.',
]
for i, t in enumerate(notes):
    put(f'A{N + 1 + i}', '• ' + t)
    ws.merge_cells(f'A{N + 1 + i}:K{N + 1 + i}')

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
        (f"=SUMPRODUCT(מחשבון!$C$7:$C${T - 1},ROUND(מחשבון!$D$7:$D${T - 1}*(1+A{r}),2))", USD0),
        (f'=B{r}-מחשבון!$E${T}', USD0),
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
