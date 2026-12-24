// שאלות הבהרה מאוחדות – עיריית דימונה, מכרז פומבי 74/26 – קובץ ההגשה
// איחוד שני קובצי הצוות (24.12.2026), מילה במילה, בפורמט המחייב (מסמך א' 4.1–4.2):
//   Word פתוח, טבלה: מס"ד | מס' עמוד | פרק וסעיף רלבנטיים | נוסח השאלה + פרטי איש קשר.
// מקור: questions-merged.json (src A = "שאלות_הבהרה_מכרז__74-26_דימונה.docx",
//        src B = "שאלות_הבהרה_-_עירית_דימונה_365.docx" – מסמך + סעיף אוחדו לעמודת "פרק וסעיף").
// הסדר: לפי מס' העמוד; מס"ד רץ מחדש 1..N. התוכן לא שונה.
// הרצה: node questions-merged-build.js <out.docx>
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, BorderStyle, PageOrientation,
} = require('docx');

const Q = JSON.parse(fs.readFileSync(__dirname + '/questions-merged.json', 'utf8'));
const CONTACT = ['שם איש הקשר: ______________________', 'דואר אלקטרוני: ______________________', 'טלפון: ______________________'];

const FONT = 'Arial';
const thin = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
const borders = { top: thin, bottom: thin, left: thin, right: thin };
const p = (text, o = {}) => new Paragraph({
  bidirectional: true, alignment: o.align || AlignmentType.RIGHT, spacing: { after: o.after ?? 40 },
  children: [new TextRun({ text, font: FONT, size: o.size || 20, bold: !!o.bold, color: o.color, rightToLeft: true })],
});
const W = [800, 1300, 3200, 9538]; // 14838
const cell = (lines, i, fill, bold, white) => new TableCell({
  width: { size: W[i], type: WidthType.DXA }, borders, margins: { top: 50, bottom: 50, left: 90, right: 90 },
  shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
  children: (Array.isArray(lines) ? lines : [String(lines)]).map(t => p(t, { bold, color: white ? 'FFFFFF' : undefined, align: i < 2 ? AlignmentType.CENTER : AlignmentType.RIGHT })),
});
const rows = [
  new TableRow({ tableHeader: true, children: ['מס"ד', 'מס\' עמוד', 'פרק וסעיף רלבנטיים', 'נוסח השאלה'].map((t, i) => cell(t, i, '1F4E79', true, true)) }),
  ...Q.map((q, k) => new TableRow({ cantSplit: false, children: [cell(`${k + 1}.`, 0), cell(q.page, 1), cell(q.sec, 2), cell(q.q, 3)] })),
];
const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 20 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 800, bottom: 800, left: 1000, right: 1000 } } },
    children: [
      p('לכבוד: עיריית דימונה – מנהל מחלקת הרכש', { bold: true }),
      p('הנדון: מכרז פומבי מס\' 74/26 לאספקת רישיונות ושירות תמיכה למוצרי Office 365 עבור עיריית דימונה – שאלות הבהרה', { bold: true, size: 24, after: 120 }),
      p('בהתאם לסעיף 4 למסמך א\', להלן שאלות ההבהרה:', { after: 120 }),
      new Table({ width: { size: 14838, type: WidthType.DXA }, columnWidths: W, visuallyRightToLeft: true, rows }),
      p('', { after: 120 }),
      p('פרטי איש קשר מטעם המציע (סעיף 4.2):', { bold: true }),
      ...CONTACT.map(t => p(t)),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written', Q.length); });
