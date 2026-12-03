// לוח זמנים – עיריית גבעתיים, מכרז מסגרת 29/2026 (אינטרנט לאתרי העירייה ומוסדות החינוך)
// הרצה: node schedule-build.js <out.docx>
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, BorderStyle, Footer, PageNumber, HeadingLevel,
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

const SUBMIT = ['7.1.2027 (יום ה\'), 12:00', 'הגשת ההצעה', 'במערכת המכרזים המקוונת בלבד (אתר העירייה → מכרזים) – מלאה, חתומה וסרוקה. לא בדוא"ל / פקס / דואר. הצעה שלא תהיה בתיבה המקוונת במועד – נפסלת אוטומטית.', 'נספח א\' – טבלת מועדים; 1.3; 6.6–6.8'];
const tender = [
  ['—', 'אין סיור / כנס מציעים', 'לא נקבע סיור במכרז.', '—'],
  ['17.12.2026 (יום ה\'), 12:00', 'שאלות הבהרה – מועד אחרון', 'בכתב, במערכת המכרזים המקוונת בלבד. פורמט לא נקבע. פניות אחרי המועד לא ייענו. התשובות יישלחו לרוכשי המסמכים ויועלו לאתר – באחריות המציע לעקוב.', 'נספח א\' 5.1–5.3'],
  SUBMIT,
  ['יוחלט בהמשך', 'פתיחת תיבת המכרזים', 'מציעים רשאים להשתתף.', 'נספח א\' – טבלת מועדים'],
  ['3 חודשים מ-7.1.2027 (עד 7.4.2027)', 'תוקף ההצעה', 'העירייה רשאית לבקש הארכה.', 'נספח ו\' 9'],
];
const after = [
  ['7 ימים מדרישת העירייה', 'חתימה על ההסכם', 'כל מסמכי ההסכם; ערבות ביצוע 20,000 ₪ צמודת מדד (נספח ד\') לכל תקופת ההסכם + 3 חודשים; אישור קיום ביטוחים תוך 14 יום מהודעת הזכייה.', 'נספח ו\' 7.1; חוזה 10; נספח א\' 11.2'],
  ['3 ימים מהחתימה', 'תחילת ביצוע השירותים', '—', 'נספח ו\' 7.2'],
  ['60 ימי עסקים מתחילת ההתקשרות', 'הסבת כל האתרים', 'החלפת שירותי הספק / התשתית הקיימים באתרי העירייה, מוסדות החינוך והגנים.', 'מפרט 8'],
  ['5 ימי עסקים מהזמנה', 'התקנת אתר חדש', 'חיבור אתר חדש – עד 5 ימי עבודה (SLA).', 'מפרט 9; SLA'],
  ['12 חודשים + עד 4 אופציות', 'תקופת ההתקשרות', 'עד 5 שנים. העירייה רשאית להפסיק בכל עת בהתראה של 30 יום.', 'נספח א\' 2.9'],
  ['מהשנה השנייה', 'הצמדה למדד', 'מדד בסיס – הידוע ב-7.1.2027; עדכון בתחילת כל שנת התקשרות; ירידה במדד – ללא שינוי.', 'חוזה 5.8'],
  ['שוטף + 45', 'תשלום', 'מאישור החשבון; חשבון עד ה-5 בחודש.', 'חוזה 5.3–5.5'],
];
const internal = [
  ['9.12 (יום ד\')', 'תנאי סף – האם אפשר להגיש: ישות מגישה, רישיונות (ספק + תשתית), לקוחות 900+ עובדים ל-4 שנים, 3 לקוחות עם 50+ אתרים', 'מחלקת המכרזים + מכירות', '☐'],
  ['13.12 (יום א\')', 'תשובות המחלקות שמשפיעות על שאלות ההבהרה: כיסוי תשתית, נתב, סינון, אתרים', 'הנדסה, ספק, CPE', '☐'],
  ['15.12 (יום ג\')', 'להעלות את שאלות ההבהרה (22) למערכת המקוונת – לפני המועד האחרון (17.12, 12:00); לבדוק שאין שם חברה / מוצר', 'מחלקת המכרזים', '☐'],
  ['24.12 (יום ה\')', 'עלויות ותמחור: תשתית, ספק, נתב, התקנה, תחזוקה – למודל', 'כל המחלקות', '☐'],
  ['29.12 (יום ג\')', 'החלטת Go / No-Go ומחיר סופי לאתר – לפי המודל ותשובות ההבהרה', 'הנהלה + מחלקת המכרזים', '☐'],
  ['4.1 (יום א\')', 'חתימות על כל הנספחים (ה\'1–ה\'6, ו\', ז\'), תצהירים מאומתים בעו"ד, אישורים (ניהול ספרים, ניכוי במקור, עוסק מורשה, תעודת התאגדות), תשובות ההבהרה חתומות', 'מחלקת המכרזים', '☐'],
  ['6.1 (יום ג\')', 'סריקה והעלאה למערכת המקוונת – יום לפני המועד', 'מחלקת המכרזים', '☐'],
  ['7.1 עד 12:00', 'מועד אחרון – לוודא שההצעה בתיבה המקוונת', 'מחלקת המכרזים', '☐'],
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
      p('לוח זמנים – מכרז מסגרת פומבי 29/2026', { bold: true, size: 32, align: AlignmentType.CENTER, after: 40 }),
      p('עיריית גבעתיים – שירותי אינטרנט לאתרי העירייה ומוסדות החינוך', { size: 24, align: AlignmentType.CENTER, after: 40 }),
      p('עודכן: 3.12.2026', { size: 18, color: '595959', align: AlignmentType.CENTER, after: 200 }),
      p('ההגשה: 7.1.2027 (יום ה\') עד 12:00 – במערכת המקוונת בלבד', { bold: true, size: 24, color: 'C00000', align: AlignmentType.CENTER, after: 120 }),

      h('1. מועדי המכרז'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], tender, W1, { hl: [SUBMIT] }),

      h('2. אחרי זכייה'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], after, W1),

      h('3. לו"ז עבודה פנימי עד ההגשה'),
      table(['עד', 'משימה', 'אחראי', 'בוצע'], internal, W3),

      h('לתשומת לב'),
      p('• העירייה רשאית לשנות את המכרז ולדחות מועדים עד מועד ההגשה – לעקוב אחרי עמוד המכרז באתר ובמערכת המקוונת (בבאקה התשובות הגיעו בשני סבבים).'),
      p('• מכרז מסגרת: שני זוכים, הזול מקבל את רוב ההזמנות; אין התחייבות להיקף; הפסקה בכל עת בהתראה של 30 יום.'),
      p('• מועדי לו"ז העבודה הפנימי הם הצעה – לעדכן לפי החלטת מחלקת המכרזים.'),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written'); });
