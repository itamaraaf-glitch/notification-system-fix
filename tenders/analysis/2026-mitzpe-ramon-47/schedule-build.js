// לוח זמנים – מועצה מקומית מצפה רמון, מכרז 47/2026 (רישיונות Microsoft 365 ומוצרים נלווים)
// הרצה: node schedule-build.js <out.docx>
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, BorderStyle, Footer, PageNumber,
} = require('docx');

const FONT = 'Arial';
const thin = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
const borders = { top: thin, bottom: thin, left: thin, right: thin };
const p = (text, o = {}) => new Paragraph({
  bidirectional: true,
  alignment: o.align || AlignmentType.RIGHT,
  spacing: { before: o.before ?? 0, after: o.after ?? 60 },
  keepNext: !!o.keepNext,
  children: [new TextRun({ text, font: FONT, size: o.size || 20, bold: !!o.bold, color: o.color, rightToLeft: true })],
});
const h = (text) => p(text, { bold: true, size: 26, color: '1F4E79', before: 240, after: 100, keepNext: true });

function table(head, rows, widths, opts = {}) {
  const cell = (t, i, fill, bold) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
    children: String(t).split('\n').map(x => p(x, { bold, color: fill === '1F4E79' ? 'FFFFFF' : undefined })),
  });
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths, visuallyRightToLeft: true,
    rows: [
      new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, '1F4E79', true)) }),
      ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, (opts.hl || []).includes(r) ? 'FFF2CC' : undefined, i === 0)) })),
    ],
  });
}

// עמוד A4 לאורך: רוחב טקסט 11906 − 2×1000 = 9906
const W1 = [1900, 2300, 3906, 1800];
const W3 = [1500, 5006, 1900, 1500];

const QDL = ['6.1.2027 (יום ד\') – לא צוינה שעה', 'שאלות הבהרה – מועד אחרון', 'קובץ Word לדוא"ל eranz@MZP.org.il (ערן בן זוהר). טבלה: מס\' סידורי | החלק במסמכי המכרז | הסעיף | השאלה; שאלות על מסמכי המכרז בנפרד משאלות על החוזה; שם ומספר המכרז, פרטי הפונה ואיש קשר. לשלוח עד 5.1 ולוודא קבלה (050-9111935).', 'סעיפים 8.1–8.2'];
const SUBMIT = ['24.1.2027 (יום א\'), 14:00', 'הגשת ההצעה', 'מסירה ידנית: עותק אחד, מעטפה סגורה עם "מכרז מס\' 47/2026" בלבד, לתיבת המכרזים במשרדי המועצה, רח\' נחל סלעית 2א\', מצפה רמון. סדר: טופס א\', מסמכים מצורפים, נספח ב\', נספח א\'1.', 'סעיפים 9.1, 10'];
const tender = [
  ['22.12.2026 (יום ג\')', 'פרסום המכרז', 'מודעת הפרסום לא התקבלה – לבדוק באתר המועצה.', 'שם הקובץ'],
  ['—', 'אין כנס מציעים', '—', 'סעיף 1.6'],
  QDL,
  ['לפני מועד ההגשה', 'תשובות להבהרות', 'באתר המועצה (mitzpe-ramon.muni.il), בלי זיהוי השואל; רק תשובה בכתב מחייבת. ביקשנו עד 13.1 או דחייה (שאלה 9).', 'סעיף 8.4'],
  SUBMIT,
  ['90 יום + 90', 'תוקף ההצעה', 'כשירים הבאים בתור – 120 יום.', 'סעיף 10'],
];
const after = [
  ['לפי הודעת הזכייה', 'חתימה על החוזה', 'אישור ביטוחים (גבולות לא פורסמו), ערבות ביצוע "ככל שנדרשה".', 'חוזה 12; מסמכי המכרז'],
  ['30 יום מהחתימה', 'סקר ספקים (YOVEL)', 'דרישת נספח הסייבר.', 'חוזה 15.4; נספח ג\'(5)'],
  ['12 חודשים + אופציות של עד 12 חודשים', 'תקופת ההתקשרות', 'עד 5 שנים. הודעה על אופציה – 30 יום מראש. הגדלה עד 20%. הפסקה בהודעה של 30 יום – תשלום על רישיונות שסופקו והתחייבויות שאושרו.', 'סעיף 1.8; חוזה 5.1–5.3'],
  ['חודשי; שוטף + 30', 'חשבון ותשלום', 'חשבונית חודשית עם דוח מפורט. מחיר בש"ח, בלי הצמדה.', 'חוזה 6.3–6.5'],
];
const internal = [
  ['29.12 (יום ג\')', 'תנאי סף – האם אפשר להגיש: ישות מגישה, CSP (Partner ID 6637276 – לאמת ישות + אסמכתה), 2 לקוחות Microsoft 365 ל-12 חודשים, ניהול ספרים ועוסק מורשה', 'מחלקת המכרזים + רישוי + מכירות + כספים', '☐'],
  ['30.12 (יום ד\')', 'החלטה ראשונית: ממשיכים? כולל עמדה על מחיר קבוע ל-5 שנים', 'הנהלה + מחלקת המכרזים', '☐'],
  ['31.12 (יום ה\')', 'תשובות המחלקות: עלויות ל-5 הפריטים, מק"ט Defender+Purview, ספק נוכחי, תחזית מחירון', 'רישוי, מכירות, כספים, אבטחת מידע', '☐'],
  ['3.1.2027 (יום א\')', 'בדיקת קובץ שאלות ההבהרה: אין שם חברה / מוצר; פרטי הפונה מולאו; החלטה על שאלה 5 (אסמכתת CSP)', 'מחלקת המכרזים', '☐'],
  ['5.1.2027 (יום ג\')', 'שליחת שאלות ההבהרה ל-eranz@MZP.org.il + וידוא קבלה בטלפון', 'מחלקת המכרזים', '☐'],
  ['11.1–14.1', 'מעקב אחרי תשובות באתר המועצה; עדכון המודל לפי הכמויות והמשקלים', 'מחלקת המכרזים + כספים', '☐'],
  ['17.1 (יום א\')', 'מסמכים מוכנים: טופס א\' + טבלת ניסיון, נספח ב\' מאומת בעו"ד, אסמכתאות CSP, מסמכי כספים', 'מחלקת המכרזים + מכירות + כספים', '☐'],
  ['19.1 (יום ג\')', 'החלטת Go / No-Go ומחיר סופי', 'הנהלה + מחלקת המכרזים', '☐'],
  ['20.1 (יום ד\')', 'מילוי נספח א\'1 (מילים + ספרות), חתימה על כל הדפים, צירוף התשובות החתומות, סגירת מעטפה', 'מחלקת המכרזים', '☐'],
  ['21.1 (יום ה\') – מועד מועדף', 'מסירה ידנית במצפה רמון (כ-2.5 שעות מהמרכז); לא להשאיר ליום ההגשה – 24.1 עד 14:00', 'מחלקת המכרזים', '☐'],
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 20 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 900, bottom: 900, left: 1000, right: 1000 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, bidirectional: true, children: [
      new TextRun({ text: 'עמוד ', font: FONT, size: 16, rightToLeft: true }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16 }),
      new TextRun({ text: ' מתוך ', font: FONT, size: 16, rightToLeft: true }),
      new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 16 })] })] }) },
    children: [
      p('לוח זמנים – מכרז 47/2026', { bold: true, size: 32, align: AlignmentType.CENTER, after: 40 }),
      p('מועצה מקומית מצפה רמון – אספקה וחידוש רישיונות Microsoft 365 ומוצרים נלווים', { size: 24, align: AlignmentType.CENTER, after: 40 }),
      p('עודכן: 23.12.2026', { size: 18, color: '595959', align: AlignmentType.CENTER, after: 200 }),
      p('ההגשה: 24.1.2027 (יום א\') עד 14:00 – מסירה ידנית במצפה רמון', { bold: true, size: 24, color: 'C00000', align: AlignmentType.CENTER, after: 120 }),
      h('1. מועדי המכרז'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], tender, W1, { hl: [QDL, SUBMIT] }),
      h('2. אחרי זכייה'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], after, W1),
      h('3. לו"ז עבודה פנימי עד ההגשה'),
      table(['עד', 'משימה', 'אחראי', 'בוצע'], internal, W3),
      h('לתשומת לב'),
      p('• למועד השאלות (6.1) לא נקבעה שעה – לשלוח יום לפני ולוודא קבלה.'),
      p('• 18 ימים בין המועד האחרון לשאלות להגשה – התמחור תלוי בתשובות (כמויות, משקלים, עדכון מחיר).'),
      p('• ההגשה ביום ראשון במצפה רמון – עדיף למסור ביום ה\' שלפני.'),
      p('• לעקוב אחרי אתר המועצה (mitzpe-ramon.muni.il) – עדכונים ותשובות מתפרסמים שם.'),
      p('• מועדי לו"ז העבודה הפנימי הם הצעה – לעדכן לפי החלטת מחלקת המכרזים.'),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written'); });
