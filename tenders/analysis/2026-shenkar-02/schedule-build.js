// לוח זמנים – שנקר, מכרז פומבי 02/2026 (רישיונות Microsoft ושירותים נלווים)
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

const QDL = ['31.12.2026 (יום ה\'), 12:00', 'שאלות הבהרה – מועד אחרון', 'קובץ Word לדוא"ל shany.simany@shenkar.ac.il, עם מספר המכרז, שם הפונה, פרטי התקשרות, המסמך והסעיף. לשלוח עד 30.12 ולוודא אישור קבלה בדוא"ל חוזר.', 'סעיף 2.5'];
const SUBMIT = ['11.1.2027 (יום ב\'), 12:00', 'הגשת ההצעה', 'מסירה ידנית לתיבת המכרזים, משרדי הנהלת שנקר, אנה פרנק 12, רמת גן, חדר 100. עותק מקור אחד, בעברית; מעטפה חיצונית בלי סימני זיהוי + 2 מעטפות: "מסמכי הצעה", "הצעת מחיר". הצעה מאוחרת לא תיבחן. (בעמוד השער: "11.1.2026" – טעות; שאלה 1.)', 'סעיפים 2.3–2.4, 5'];
const tender = [
  ['24.12.2026 (יום ה\')', 'פרסום המכרז', 'הודעת הפרסום לא התקבלה – רק החוברת (11 עמ\'). לבדוק באתר שנקר.', 'עמוד השער'],
  ['—', 'אין כנס מציעים', '—', '—'],
  QDL,
  ['4.1.2027 (יום ב\') – מועד משוער', 'פרסום התשובות', 'באתר שנקר; רק הבהרה בכתב מחייבת. לצרף חתומות להצעה (4.6).', 'סעיפים 2.2, 2.6'],
  SUBMIT,
  ['120 יום מ-11.1.2027 (עד 11.5.2027)', 'תוקף ההצעה', 'שנקר רשאית לבקש הארכה.', 'סעיף 5.4'],
];
const after = [
  ['לפני 1.2.2027', 'הודעת זכייה וחתימה על ההסכם', 'ההתקשרות מחייבת רק אחרי חתימת מורשי החתימה של שנקר (7.2). אין ערבות ואין ביטוח.', 'סעיף 7.2; נספח ד\''],
  ['3 ימי עבודה מהחתימה', 'תוכנית מעבר ורציפות רישוי', 'כולל אבני דרך; תיאום עם Microsoft והספק הקודם.', 'נספח א\' 2.1–2.2'],
  ['14 ימי עבודה מהזמנה מאושרת', 'אספקת רישיונות', 'עיכוב – הודעה מיידית ופתרון לרציפות.', 'נספח א\' 4'],
  ['1.2.2027 – 31.1.2030', 'תקופת ההתקשרות – 36 חודשים', 'שנקר רשאית לסיים בהודעה של 30 יום, בכפוף לתשלום על רישיונות שהוזמנו ואינם ניתנים לביטול (9.2).', 'נספח ד\' 2, 9'],
  ['לפי חשבונית; שוטף + 30', 'תשלום', 'מחיר בדולר; תשלום בשקלים לפי השער היציג ביום החשבונית, בתוספת מע"מ.', 'נספח ד\' 5'],
  ['3 ימי עבודה מבקשה', 'הצעת מחיר לתוספת / שינוי רישוי', 'מענה ראשוני לפניות – בתוך יום עבודה.', 'נספח א\' 3.3–3.4'],
];
const internal = [
  ['28.12 (יום ב\')', 'תנאי סף – האם אפשר להגיש: ישות מגישה; CSP ו-Education (3.2); זמינות כל 20 הפריטים (3.5); 3 לקוחות ב-2026 (3.4); ניהול ספרים, ניכוי מס, עוסק מורשה', 'מחלקת המכרזים + רישוי + מכירות + כספים', '☐'],
  ['29.12 (יום ג\')', 'החלטה ראשונית: ממשיכים? תשובות המחלקות: עלויות Education, Student Use Benefit, מק"טים', 'הנהלה + מחלקת המכרזים', '☐'],
  ['30.12 (יום ד\')', 'בדיקת קובץ שאלות ההבהרה (אין שם חברה / מוצר; פרטי הפונה מולאו) ושליחה ל-shany.simany@shenkar.ac.il + אישור קבלה', 'מחלקת המכרזים', '☐'],
  ['31.12 (יום ה\') 12:00', 'מועד אחרון לשאלות – לוודא שהתקבל אישור קבלה', 'מחלקת המכרזים', '☐'],
  ['4.1–5.1.2027', 'הורדת התשובות מאתר שנקר; עדכון המודל (תקופה, יחידת חיוב, מחירון)', 'מחלקת המכרזים + כספים', '☐'],
  ['6.1 (יום ד\')', 'מסמכים מוכנים: נספח ב\' + לקוחות, אסמכתת Microsoft, מסמכי כספים, אישור עו"ד', 'מחלקת המכרזים + מכירות + כספים + רישוי', '☐'],
  ['7.1 (יום ה\')', 'החלטת Go / No-Go ומחיר סופי', 'הנהלה + מחלקת המכרזים', '☐'],
  ['8.1 (יום ו\')', 'מילוי נספח ג\', חתימות על כל המסמכים וההבהרות, סגירת מעטפות', 'מחלקת המכרזים', '☐'],
  ['10.1 (יום א\') – מועד מועדף', 'מסירה ידנית ברמת גן, חדר 100; לא להשאיר ל-11.1 עד 12:00', 'מחלקת המכרזים', '☐'],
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
      p('לוח זמנים – מכרז פומבי 02/2026', { bold: true, size: 32, align: AlignmentType.CENTER, after: 40 }),
      p('שנקר – הנדסה. עיצוב. אמנות. – אספקת רישיונות למוצרי Microsoft ושירותים נלווים', { size: 24, align: AlignmentType.CENTER, after: 40 }),
      p('עודכן: 24.12.2026', { size: 18, color: '595959', align: AlignmentType.CENTER, after: 200 }),
      p('שאלות: 31.12.2026 עד 12:00 | הגשה: 11.1.2027 (יום ב\') עד 12:00 – מסירה ידנית ברמת גן', { bold: true, size: 24, color: 'C00000', align: AlignmentType.CENTER, after: 120 }),
      h('1. מועדי המכרז'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], tender, W1, { hl: [QDL, SUBMIT] }),
      h('2. אחרי זכייה'),
      table(['מועד', 'אירוע', 'פרטים', 'מקור בחוברת'], after, W1),
      h('3. לו"ז עבודה פנימי עד ההגשה'),
      table(['עד', 'משימה', 'אחראי', 'בוצע'], internal, W3),
      h('לתשומת לב'),
      p('• לוח זמנים קצר מאוד: 7 ימים לשאלות (כולל סוף שבוע), 18 ימים להגשה.'),
      p('• בין פרסום התשובות (4.1) להגשה (11.1) – 7 ימים בלבד. התמחור תלוי בתשובות (תקופה ויחידת חיוב לכל שורה).'),
      p('• עמוד השער מציין "11.1.2026" – טעות; סעיף 2.3 קובע 11.1.2027 (שאלה 1).'),
      p('• לעקוב אחרי אתר שנקר – עדכונים ותשובות מתפרסמים שם (2.6–2.7).'),
      p('• מועדי לו"ז העבודה הפנימי הם הצעה – לעדכן לפי החלטת מחלקת המכרזים.'),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written'); });
