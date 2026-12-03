"""טבלת אתרים לבדיקת תשתית – עיריית גבעתיים, מכרז 29/2026.
המכרז לא כולל רשימת אתרים (מפרט 3: "כ-100 משתמשים / אתרים"); ביקשנו אותה בשאלת הבהרה 6.
בטבלה רק כתובות שיש להן מקור – השאר ימולאו מתשובת העירייה / סקר.

הרצה: python3 sites-build.py <out.xlsx>   ואז חישוב מחדש (Excel / LibreOffice).
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT = sys.argv[1]
F = 'Arial'
BLUE, BOLD, TITLE = Font(name=F, color='0000FF'), Font(name=F, bold=True), Font(name=F, bold=True, size=14)
HDR, HFILL, YEL = Font(name=F, bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F4E79'), PatternFill('solid', fgColor='FFF2CC')
thin = Side(style='thin', color='BFBFBF')
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
WRAP = Alignment(wrap_text=True, vertical='top', horizontal='right')

wb = Workbook()
ws = wb.active
ws.title = 'אתרים'
ws.sheet_view.rightToLeft = True
cols = [('מס\'', 5), ('שם האתר', 28), ('סוג אתר', 14), ('כתובת', 24), ('מקור הכתובת', 26), ('כתובת אומתה?', 11),
        ('תשתית HOT בכתובת', 13), ('טכנולוגיה', 12), ('מהירות זמינה (Mbps)', 12), ('עומד ב-100/10?', 11),
        ('עלות הקמה משוערת (₪)', 13), ('זמן הקמה (ימי עסקים)', 11), ('ספק נוכחי', 14), ('הערות', 30)]
for i, (t, w) in enumerate(cols):
    c = ws.cell(row=3, column=1 + i, value=t)
    c.font, c.fill, c.border = HDR, HFILL, BOX
    c.alignment = Alignment(wrap_text=True, horizontal='center', vertical='center')
    ws.column_dimensions[c.column_letter].width = w
ws.row_dimensions[3].height = 40
ws['A1'] = 'גבעתיים 29/2026 – אתרים לבדיקת תשתית (כ-100 אתרים לפי המפרט)'
ws['A1'].font = TITLE
ws['A2'] = 'צהוב = למילוי ע"י הנדסת רשת. המכרז לא כולל רשימת אתרים – לעדכן מתשובת שאלת הבהרה 6 / סקר. לא להזין כתובת בלי מקור.'
ws['A2'].font = Font(name=F, color='C00000')

KNOWN = [
    ('בניין עיריית גבעתיים (משרדי העירייה)', 'משרד עירוני', 'שינקין 6, גבעתיים', 'חוברת המכרז, עמ\' 2 ו-10'),
    ('בית ספר יסודי', 'בית ספר', 'רביבים 1, גבעתיים', 'אינדקס עסקים d.co.il – לאימות'),
    ('תיכון שמעון בן צבי', 'בית ספר', 'שכונת תל גנים (כתובת מדויקת – לאימות)', 'המכלול – לאימות'),
]
N = 100
R0 = 4
dv_type = DataValidation(type='list', formula1='"משרד עירוני,בית ספר,גן ילדים,מוסד עירוני אחר"', allow_blank=True)
dv_yes = DataValidation(type='list', formula1='"כן,לא,חלקי"', allow_blank=True)
dv_tech = DataValidation(type='list', formula1='"סיב,HFC (כבלים),נחושת,אין"', allow_blank=True)
for d in (dv_type, dv_yes, dv_tech):
    ws.add_data_validation(d)
for k in range(N):
    r = R0 + k
    ws.cell(row=r, column=1, value=k + 1).border = BOX
    for col in range(2, 15):
        c = ws.cell(row=r, column=col)
        c.border = BOX
        if col >= 6:
            c.fill = YEL
            c.font = BLUE
    if k < len(KNOWN):
        for j, v in enumerate(KNOWN[k]):
            ws.cell(row=r, column=2 + j, value=v)
        ws.cell(row=r, column=6, value='כן' if k == 0 else 'לא')
    ws.cell(row=r, column=10, value=f'=IF(I{r}="","",IF(I{r}>=100,"כן","לא"))').font = Font(name=F)
    ws.cell(row=r, column=10).fill = PatternFill(fill_type=None)
    dv_type.add(f'C{r}')
    dv_yes.add(f'F{r}')
    dv_yes.add(f'G{r}')
    dv_tech.add(f'H{r}')
    ws[f'K{r}'].number_format = '#,##0 ₪'
RL = R0 + N - 1
ws.conditional_formatting.add(f'J{R0}:J{RL}', FormulaRule(formula=[f'J{R0}="לא"'], fill=PatternFill('solid', fgColor='FFC7CE'), font=Font(name=F, color='9C0006')))
ws.conditional_formatting.add(f'G{R0}:G{RL}', FormulaRule(formula=[f'G{R0}="לא"'], fill=PatternFill('solid', fgColor='FFC7CE'), font=Font(name=F, color='9C0006')))
ws.freeze_panes = 'C4'

s = wb.create_sheet('סיכום')
s.sheet_view.rightToLeft = True
s.column_dimensions['A'].width = 46
s.column_dimensions['B'].width = 16
s.column_dimensions['C'].width = 46
s['A1'] = 'סיכום בדיקת התשתית – להזנה למודל הכלכלי'
s['A1'].font = TITLE
A = "'אתרים'!"
rng = lambda c: f'{A}${c}${R0}:${c}${RL}'
rows = [
    ('אתרים ברשימה', f'=COUNTA({rng("D")})', '0', ''),
    ('מתוכם – כתובת אומתה', f'=COUNTIF({rng("F")},"כן")', '0', ''),
    ('אתרים שנבדקו (תשתית מולאה)', f'=COUNTA({rng("G")})', '0', ''),
    ('תשתית HOT בכתובת – כן', f'=COUNTIF({rng("G")},"כן")', '0', ''),
    ('תשתית HOT – חלקי', f'=COUNTIF({rng("G")},"חלקי")', '0', ''),
    ('אין תשתית HOT', f'=COUNTIF({rng("G")},"לא")', '0', ''),
    ('חלק האתרים On-Net', '=IF(B5>0,B6/B5,0)', '0%', '→ מודל כלכלי, גיליון "הנחות" B7'),
    ('לא עומדים ב-100/10', f'=COUNTIF({rng("J")},"לא")', '0', 'שאלת הבהרה 8 – מה הדין באתר כזה'),
    ('עלות הקמה ממוצעת לאתר Off-Net (₪)', f'=IFERROR(AVERAGEIFS({rng("K")},{rng("G")},"לא"),0)', '#,##0 ₪', '→ מודל, "הנחות" B13'),
    ('עלות הקמה כוללת (₪)', f'=SUM({rng("K")})', '#,##0 ₪', ''),
    ('זמן הקמה מרבי (ימי עסקים)', f'=MAX({rng("L")})', '0', 'SLA: אתר חדש עד 5; הסבה כוללת עד 60 ימי עסקים'),
]
for i, (lab, f_, fmt, note) in enumerate(rows):
    r = 3 + i
    s.cell(row=r, column=1, value=lab).font = BOLD
    c = s.cell(row=r, column=2, value=f_)
    c.number_format = fmt
    c.border = BOX
    s.cell(row=r, column=3, value=note).alignment = WRAP

src = wb.create_sheet('מקורות')
src.sheet_view.rightToLeft = True
src.column_dimensions['A'].width = 110
for i, t in enumerate([
    'מקורות לכתובות שבטבלה:',
    'שינקין 6 – כתובת העירייה בחוברת המכרז (נספח א\', חוזה).',
    'רביבים 1 – אינדקס עסקים: https://www.d.co.il/h-c8240-e3-p320-l0/ (לאימות).',
    'תיכון שמעון בן צבי, שכונת תל גנים – https://www.hamichlol.org.il/תיכון_שמעון_בן_צבי (לאימות).',
    'לפי דיווח חדשותי יש בעיר 9 בתי ספר יסודיים ושניים נוספים בבנייה (אחד ברחוב פטאי) – https://www.ice.co.il/realestate/news/article/1050412',
    'הרשימה המלאה – מתשובת העירייה לשאלת הבהרה 6, מאתר העירייה או מאתר משרד החינוך (חיפוש מוסדות לפי יישוב).',
], start=1):
    src.cell(row=i, column=1, value=t).alignment = WRAP
wb.save(OUT)
print('saved', OUT)
