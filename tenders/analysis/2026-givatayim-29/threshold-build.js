// תנאי סף ומסמכי הגשה – עיריית גבעתיים, מכרז מסגרת 29/2026 (אינטרנט לאתרי העירייה ומוסדות החינוך)
// הרצה: node threshold-build.js <out.docx>
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, AlignmentType, BorderStyle, PageOrientation,
} = require('docx');

const FONT = 'Arial';
const thin = { style: BorderStyle.SINGLE, size: 4, color: '808080' };
const borders = { top: thin, bottom: thin, left: thin, right: thin };
const p = (text, o = {}) => new Paragraph({
  bidirectional: true, alignment: o.align || AlignmentType.RIGHT, spacing: { before: o.before ?? 0, after: o.after ?? 40 },
  keepNext: !!o.keepNext,
  children: [new TextRun({ text, font: FONT, size: o.size || 19, bold: !!o.bold, color: o.color, rightToLeft: true })],
});
const h = t => p(t, { bold: true, size: 24, color: '1F4E79', before: 200, after: 80, keepNext: true });
const FILL = { red: 'F8CBAD', yellow: 'FFF2CC', green: 'E2EFDA' };
function table(head, rows, W) {
  const cell = (t, i, fill, bold, white) => new TableCell({
    width: { size: W[i], type: WidthType.DXA }, borders, margins: { top: 50, bottom: 50, left: 80, right: 80 },
    shading: fill ? { type: ShadingType.CLEAR, fill, color: 'auto' } : undefined,
    children: String(t).split('\n').map(x => p(x, { bold, color: white ? 'FFFFFF' : undefined })),
  });
  return new Table({
    width: { size: W.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: W, visuallyRightToLeft: true,
    rows: [
      new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, '1F4E79', true, true)) }),
      ...rows.map(r => {
        const st = r[r.length - 1]; const cs = r.slice(0, -1);
        return new TableRow({ cantSplit: true, children: cs.map((t, i) => cell(t, i, i === cs.length - 2 && st ? FILL[st] : undefined, i === 0)) });
      }),
    ],
  });
}

// [סעיף, תנאי, הוכחה, מצב HOT, אחראי, status]
const COND = [
  ['3.1', 'רישיון תקף ממשרד התקשורת למתן שירותי אינטרנט', 'כל הרישיונות הנדרשים', 'לבדוק: באיזו ישות רישיון הספק ובאיזו רישיון התשתית. המכרז דורש באנדל ספק + תשתית (2.2) – שאלות הבהרה 1–2', 'ניהול מכרזים + רגולציה', 'yellow'],
  ['3.2', 'ניסיון 4 שנים לפחות באספקת אינטרנט ללקוחות עסקיים, שבכל אחד מהם 900 עובדים לפחות', 'נספח ה\'6 טבלה 1 – מאומת בעו"ד', 'כנראה עומדים (לקוחות עסקיים גדולים) – לוודא שהחוזים על שם הישות המגישה', 'מכירות וניהול לקוח', 'yellow'],
  ['3.3', 'מספק היום אינטרנט ל-3 לקוחות ארגוניים / ציבוריים, ב-50 אתרים לפחות כל אחד, בקו נתונים ייעודי תחת חוזה מרכזי אחד', 'נספח ה\'6 טבלה 2 + המלצות / אישורים', 'כנראה עומדים – לוודא שהקווים נחשבים "קו נתונים ייעודי" (שאלת הבהרה 5)', 'מכירות וניהול לקוח', 'yellow'],
  ['3.4', 'היעדר קרבה לעובד עירייה / חבר מליאה', 'נספח ה\'3', 'תצהיר', 'ניהול מכרזים ומנהלה', 'green'],
  ['—', 'כל המסמכים על שם ישות אחת (אין סעיף "במציע עצמו", אבל ניסיון של חברה קשורה – לא מובטח)', 'תעודת התאגדות; אישור עו"ד / רו"ח על מורשי חתימה', 'שאלת הבהרה 3', 'ניהול מכרזים ומנהלה', 'yellow'],
];

// [מסמך, מקור, אחראי]
const DOCS = [
  ['כל מסמכי המכרז והנספחים – חתומים בכל עמוד ובכל מקום נדרש', 'נספח א\' 4.1, 6.10', 'ניהול מכרזים'],
  ['הודעות הבהרה ומענה לשאלות – חתומים', '4.2; 5.5', 'ניהול מכרזים'],
  ['אישור ניהול פנקסי חשבונות (פקיד שומה / רו"ח)', '4.4', 'כספים'],
  ['תעודת עוסק מורשה', '4.5', 'כספים'],
  ['אישור לפי חוק עסקאות גופים ציבוריים', '4.6', 'כספים'],
  ['אישור ניכוי מס במקור / פטור', '4.7', 'כספים'],
  ['תעודת התאגדות + אישור עו"ד / רו"ח: מנהלים ומורשי חתימה', '4.8', 'ניהול מכרזים'],
  ['רישיונות משרד התקשורת (תנאי 3.1)', '3.1', 'רגולציה'],
  ['נספח ה\'1 – התחייבות לשירות בחירום', '14.6', 'ניהול מכרזים'],
  ['נספח ה\'2 – שמירת סודיות', '10; 14.7', 'ניהול מכרזים'],
  ['נספח ה\'3 – היעדר ניגוד עניינים / קרבה', '3.4; 14.8', 'ניהול מכרזים'],
  ['נספח ה\'4 – תצהיר עסקאות גופים ציבוריים', '14.9', 'ניהול מכרזים'],
  ['נספח ה\'5 – הצהרה על העדר זיקה', '14.10', 'ניהול מכרזים'],
  ['נספח ה\'6 – פרטי המציע והצהרותיו (ניסיון – תנאים 3.2, 3.3) + המלצות, מאומת בעו"ד', '3.2–3.3; 14.11', 'מכירות + ניהול מכרזים'],
  ['נספח ו\' – כתב הצעה והתחייבות: מחיר חודשי לכל מנוי (לפני מע"מ)', '6.3; 14.12', 'כספים + ניהול מכרזים'],
  ['נספח ז\' – אבטחת מידע והגנת הפרטיות', '14.13', 'ניהול מכרזים'],
  ['חוזה (נספח ב\') – חתום בכל עמוד', '14.2', 'ניהול מכרזים'],
  ['(לזוכה) ערבות ביצוע 20,000 ₪ צמודת מדד – נספח ד\'; אישור קיום ביטוחים – נספח ג\'1', 'חוזה 10; 11.2', 'כספים + ניהול מכרזים'],
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 19 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 800, bottom: 800, left: 900, right: 900 } } },
    children: [
      p('פנימי – לא להגשה', { size: 16, color: 'C00000', align: AlignmentType.CENTER }),
      p('תנאי סף ומסמכי הגשה – עיריית גבעתיים, מכרז מסגרת 29/2026', { bold: true, size: 28, align: AlignmentType.CENTER }),
      p('אספקת שירותי אינטרנט לאתרי העירייה ומוסדות החינוך | הגשה: 7.1.2027 עד 12:00 – במערכת המקוונת בלבד', { size: 20, align: AlignmentType.CENTER, after: 120 }),
      h('1. תנאי סף'),
      table(['סעיף', 'תנאי', 'הוכחה', 'מצב HOT / פעולה', 'אחראי'], COND, [900, 4400, 2800, 4438, 2500]),
      p('צהוב = לבדוק / תלוי בשאלת הבהרה | ירוק = תצהיר בלבד. אם תנאי לא מתקיים ואין פתרון בהבהרה – לא מגישים.', { size: 16, color: '595959', before: 60 }),
      h('2. מסמכים להגשה'),
      table(['מסמך', 'מקור בחוברת', 'אחראי'], DOCS.map(r => [...r, '']), [8838, 3000, 3200]),
      p('הצעה ללא המסמכים – ועדת המכרזים רשאית לפסול (4.12). אין להגיש הסתייגויות או שינויים במסמכים (7.2).', { size: 16, color: '595959', before: 60 }),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written'); });
