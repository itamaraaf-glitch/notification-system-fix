// תנאי סף ומסמכי הגשה – שנקר הנדסה. עיצוב. אמנות., מכרז פומבי 02/2026 (רישיונות Microsoft ושירותים נלווים)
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
function table(head, rows, W, sc = -2) {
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
        return new TableRow({ cantSplit: true, children: cs.map((t, i) => cell(t, i, i === cs.length + sc && st ? FILL[st] : undefined, i === 0)) });
      }),
    ],
  });
}

// [סעיף, תנאי, הוכחה, מצב HOT, אחראי, status]
const COND = [
  ['3 (רישא)', 'המציע עצמו עומד, במועד האחרון להגשה, בכל התנאים', 'כל המסמכים', 'לבחור ישות אחת – זו שעל שמה רשום Partner ID 6637276. מסמכי החברה מפוצלים: נסח – הוט טלקום בע"מ; ניכוי מס – הוט טלקום שותפות מוגבלת', 'ניהול מכרזים + רישוי', 'yellow'],
  ['3.1', 'יחיד הרשום כעוסק מורשה או תאגיד הרשום כדין בישראל', 'תעודת עוסק מורשה / מסמכי התאגדות (נספח ה\' 3)', 'נסח – יש (הוט טלקום בע"מ). תעודת עוסק מורשה – חסרה בפרופיל', 'כספים', 'yellow'],
  ['3.2', 'מורשה במועד ההגשה לשווק בישראל את הרישיונות הנדרשים, בהתאם לתוכנית הרישוי הרלוונטית של Microsoft', 'אישור תקף של Microsoft או אסמכתה אחרת (נספח ב\' 1)', 'שותף Microsoft CSP, Partner ID 6637276 – לאמת ישות, ישיר / עקיף, והרשאה להצעות Education. חלק מהמק"טים (פריטים 1–8, Student Use Benefit) נראים כמו הסכם Education (EES – רק LSP). שאלות הבהרה 9–10', 'רישוי Microsoft ו-CSP', 'red'],
  ['3.3', 'אישורים לפי חוק עסקאות גופים ציבוריים, לרבות אישור ניהול ספרים ואישור ניכוי מס במקור', 'אישורים בתוקף (נספח ה\' 3)', 'ניכוי מס – יש (הוט טלקום שותפות מוגבלת, עד 31.3.2027). ניהול ספרים – חסר. שניהם על שם הישות המגישה', 'כספים', 'yellow'],
  ['3.4', 'סיפק רישיונות Microsoft ושירותים נלווים ל-3 לקוחות ארגוניים לפחות במהלך 2026', 'נספח ב\' 2: לקוח, תקופה, תיאור, איש קשר וטלפון', 'לא ידוע – לברר רשימת לקוחות CSP ב-2026 על שם הישות המגישה (שאלת הבהרה 11)', 'מכירות וניהול לקוח', 'red'],
  ['3.5', 'יכולת לספק את כל הפריטים והשירותים, כולל מעבר ורציפות רישוי', 'הצהרה (נספח ה\' 1)', 'לא ידוע – פריטים 1–8 (רישיונות שרת, Desktop Education) ו-Student Use Benefit: לבדוק זמינות ב-CSP', 'רישוי Microsoft ו-CSP', 'red'],
  ['3.6', 'מילוי נספח ב\' וצירוף המסמכים', 'נספח ב\' חתום', 'למלא אחרי 3.2, 3.4', 'ניהול מכרזים', 'green'],
];

// [מסמך, מקור, אחראי, מה יש (24.12.2026), status]
const DOCS = [
  ['מעטפה "מסמכי הצעה"', '5.2 א\'', '', '', ''],
  ['מסמכי המכרז ונספחיהם, מלאים וחתומים בכל המקומות (תנאי המכרז, נספחים א\', ב\', ד\', ה\')', '4.1', 'ניהול מכרזים', 'לחתום', ''],
  ['נספח ב\' – פרטי המציע והוכחת תנאי הסף, חתום', '4.2; 3.6', 'ניהול מכרזים + מכירות', 'לקוחות 2026 – לא ידוע', 'red'],
  ['אסמכתה להרשאת שיווק מטעם Microsoft', '3.2; נספח ב\' 1; נספח ה\' 3', 'רישוי Microsoft ו-CSP', 'Partner ID 6637276 – להפיק מכתב / צילום Partner Center / אישור מפיץ על שם הישות המגישה', 'yellow'],
  ['תעודת עוסק מורשה או מסמכי התאגדות (נסח עדכני)', '3.1; נספח ה\' 3', 'כספים + ניהול מכרזים', 'נסח הוט טלקום בע"מ – להפיק עדכני על שם הישות המגישה; עוסק מורשה – חסר', 'yellow'],
  ['אישורים לפי חוק עסקאות גופים ציבוריים: ניהול ספרים + ניכוי מס במקור', '3.3; נספח ה\' 3', 'כספים', 'ניכוי מס – יש (שותפות, עד 31.3.2027); ניהול ספרים – חסר', 'red'],
  ['נספח ד\' – הסכם ההתקשרות, חתום על ידי מורשי החתימה', '4.4', 'ניהול מכרזים', 'לחתום', ''],
  ['נספח ה\' – הצהרות המציע ואישורים (כולל אישור עו"ד ורשימת מסמכים מצורפים)', '4.5; נספח ה\'', 'ניהול מכרזים', 'לחתום', ''],
  ['מסמכי ההבהרות שפורסמו, חתומים', '4.6; 2.6', 'ניהול מכרזים', 'אחרי 4.1.2027', ''],
  ['אישור עו"ד על זהות מורשי החתימה וסמכותם לחייב את המציע', '4.7; נספח ה\' 2', 'ניהול מכרזים', 'להפיק', ''],
  ['(רשות) בקשה לסימון חלקים כסוד מסחרי, עם פירוט ונימוקים', '4.8', 'ניהול מכרזים', 'לשקול – רשימת הלקוחות', ''],
  ['(רשות) אישור עסק בשליטת אישה ותצהיר', '7.3', 'ניהול מכרזים', 'לא רלוונטי כנראה', ''],
  ['מעטפה "הצעת מחיר" – נספח ג\' בלבד', '5.2 ב\'; 4.3', '', '', ''],
  ['נספח ג\' – הצעת מחיר: מחיר ליחידה ומחיר השוואה לכל אחת מ-20 השורות, בדולר לפני מע"מ, ומחיר השוואה כולל; חתום', '4.3; נספח ג\'', 'כספים + ניהול מכרזים', 'אחרי תשובות ההבהרה (תקופה, יחידת חיוב) והחלטת מחיר', ''],
];

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 19 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: 800, bottom: 800, left: 900, right: 900 } } },
        children: [
      p('פנימי – לא להגשה', { size: 16, color: 'C00000', align: AlignmentType.CENTER }),
      p('תנאי סף ומסמכי הגשה – שנקר, מכרז פומבי 02/2026', { bold: true, size: 28, align: AlignmentType.CENTER }),
      p('אספקת רישיונות למוצרי Microsoft ושירותים נלווים | הגשה: 11.1.2027 עד 12:00 – תיבת המכרזים, אנה פרנק 12, רמת גן, חדר 100, עותק מקור אחד', { size: 20, align: AlignmentType.CENTER, after: 120 }),
      h('1. תנאי סף (סעיף 3) – קודם כול: האם אפשר להגיש'),
      table(['סעיף', 'תנאי', 'הוכחה', 'מצב HOT / פעולה', 'אחראי'], COND, [900, 4300, 2900, 4638, 2300]),
      p('אדום = לא ידוע / חסר – חוסם | צהוב = לבדוק | ירוק = תצהיר או קיים. אם תנאי לא מתקיים ואין פתרון בהבהרה – לא מגישים ולא מתמחרים.', { size: 16, color: '595959', before: 60 }),
      h('2. מסמכים להגשה – לפי סעיפים 4–5'),
      table(['מסמך', 'מקור בחוברת', 'אחראי', 'מה יש (24.12.2026)'], DOCS, [6238, 1800, 2600, 4400], -1),
      p('⚠️ החסם העיקרי: תנאי 3.2 – אם שנקר דורשת הסכם Education ייעודי (EES) שרק LSP יכול לספק, שותף CSP לא יעמוד בו. לברר עד 28.12 ולשלוח את שאלות 9–10 עד 30.12.', { bold: true, color: 'C00000', before: 80 }),
      p('אין ערבות הצעה, אין ערבות ביצוע ואין דרישת ביטוח בחוברת. ההצעה בעברית, עותק מקור אחד, במעטפה חיצונית סגורה בלי סימני זיהוי, עליה: "מכרז פומבי מס\' 02/2026 - רישיונות Microsoft". אין להוסיף הסתייגויות (5.3). תוקף: 120 יום (5.4).', { size: 16, color: '595959', before: 60 }),
    ],
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2], b); console.log('written'); });
