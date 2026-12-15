'use strict';
/**
 * צוות הסוכנים — כל סוכן אחראי על תחום אחד, ובקשה מנותבת רק לסוכנים שהיא נוגעת בתחומם.
 *
 * הניתוב משתמש באותה התאמת מונחים עברית של agent/core/match.js (תחיליות ו/ה/ב/ל/מ/ש/כ
 * ונטיות), כך ש"בהתראות", "מהמכרזים" ו"לדולר" נתפסים בלי רשימות נפרדות לכל צורה.
 * בקשה שנוגעת בשני תחומים ("דוח התראות קריטיות") מגיעה לשני הסוכנים, וכל אחד עונה
 * רק על החלק שלו. בקשה שלא נוגעת באף תחום אינה מנוחשת — היא מוחזרת עם רשימת הסוכנים.
 *
 * הסוכנים קוראים נתונים בלבד. הם אינם מפעילים או עוצרים את הסוכן היוזם ואינם משנים
 * את מסד הנתונים — לכך יש את נקודות הקצה הקיימות של /api/agent.
 */

const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3');
const { termRegex, acronymRegex } = require('./agent/core/match');
const { ensureSchema } = require('./db-schema');

const DAY = 24 * 60 * 60 * 1000;
const MAX_HISTORY = 50;

function hits(text, terms) {
  let score = 0;
  const matched = [];
  for (const [term, weight] of terms) {
    const latin = /^[A-Za-z0-9$₪\s-]+$/.test(term);
    const rx = latin ? acronymRegex(term) : termRegex(term);
    if (rx.test(text) || (/^[$₪]$/.test(term) && text.includes(term))) {
      score += weight;
      matched.push(term);
    }
  }
  return { score, matched };
}

function readJson(file) {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); } catch (e) { return null; }
}

function todayIso(now) {
  return new Date(now).toISOString().slice(0, 10);
}

function daysBetween(fromIso, toIso) {
  return Math.round((Date.parse(toIso) - Date.parse(fromIso)) / DAY);
}

function openDb(dbPath) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(dbPath, (e) => (e ? reject(e) : resolve(db)));
  }).then((db) => ensureSchema(db));
}

const all = (db, sql, params = []) => new Promise((resolve, reject) => {
  db.all(sql, params, (e, rows) => (e ? reject(e) : resolve(rows)));
});

// ---------------------------------------------------------------------------
// הסוכנים
// ---------------------------------------------------------------------------

const notificationsAgent = {
  id: 'notifications',
  name: 'סוכן התראות',
  icon: '🔔',
  role: 'מיון התראות ה-CRM: כמה יש, כמה לא נקראו, ומה דחוף לטפל בו עכשיו',
  terms: [['התראה', 3], ['התראות', 3], ['notification', 3], ['notifications', 3],
          ['דחוף', 1], ['קריטי', 2], ['קריטיות', 2], ['לא נקראו', 2], ['עסקה', 1],
          ['עסקאות', 1], ['לקוח', 1], ['לקוחות', 1], ['משימה', 1], ['משימות', 1]],
  examples: ['כמה התראות קריטיות יש?', 'התראות על עסקאות שלא נקראו'],

  async handle(request, ctx) {
    const where = [];
    const params = [];
    const entity = [['עסקה', 'deals'], ['עסקאות', 'deals'], ['לקוח', 'clients'], ['לקוחות', 'clients'],
                    ['משימה', 'tasks'], ['משימות', 'tasks']]
      .find(([t]) => termRegex(t).test(request));
    if (entity) { where.push('entity_type = ?'); params.push(entity[1]); }
    if (termRegex('לא נקראו').test(request)) where.push('COALESCE(is_read, 0) = 0');
    const clause = where.length ? 'WHERE ' + where.join(' AND ') : '';

    const db = await openDb(ctx.dbPath);
    try {
      const bySeverity = await all(db,
        `SELECT UPPER(COALESCE(severity, 'UNKNOWN')) AS severity, COUNT(*) AS count,
                SUM(CASE WHEN COALESCE(is_read, 0) = 0 THEN 1 ELSE 0 END) AS unread
           FROM notifications ${clause} GROUP BY 1`, params);
      const urgentWhere = [...where, "UPPER(severity) IN ('CRITICAL', 'HIGH')"];
      const urgent = await all(db,
        `SELECT id, title, entity_type, entity_id, severity, created_at, COALESCE(is_read, 0) AS is_read
           FROM notifications WHERE ${urgentWhere.join(' AND ')}
          ORDER BY COALESCE(is_read, 0) ASC, created_at DESC LIMIT 5`, params);

      const total = bySeverity.reduce((s, r) => s + r.count, 0);
      const unread = bySeverity.reduce((s, r) => s + (r.unread || 0), 0);
      const urgentCount = bySeverity
        .filter((r) => r.severity === 'CRITICAL' || r.severity === 'HIGH')
        .reduce((s, r) => s + r.count, 0);
      const scope = entity ? ` (${entity[0]})` : '';

      return {
        summary: total === 0
          ? `אין התראות${scope} במסד הנתונים.`
          : `${total} התראות${scope}, ${unread} לא נקראו, ${urgentCount} בחומרה גבוהה או קריטית.`,
        items: urgent.map((n) => ({
          title: n.title || n.id,
          detail: `${n.severity} · ${n.entity_type || ''} ${n.entity_id || ''} · ${n.created_at || ''}${n.is_read ? '' : ' · לא נקראה'}`,
        })),
        data: { total, unread, urgent: urgentCount, bySeverity },
      };
    } finally {
      db.close();
    }
  },
};

const TENDER_TOPICS = {
  telecom: [['תקשורת', 2], ['טלקום', 2], ['סיבים', 2]],
  equipment: [['ציוד תקשורת', 3], ['מכשירי קשר', 3], ['נתבים', 2], ['ציוד', 1]],
  infosec: [['אבטחת מידע', 3], ['סייבר', 3], ['cyber', 3]],
  it: [['מערכות מידע', 3], ['מחשוב', 2], ['תוכנה', 2], ['IT', 3]],
  ai: [['בינה מלאכותית', 3], ['AI', 3]],
};

const tendersAgent = {
  id: 'tenders',
  name: 'סוכן מכרזים',
  icon: '📑',
  role: 'ראדאר המכרזים: מכרזים פתוחים לפי תחום ומועד הגשה קרוב',
  terms: [['מכרז', 3], ['מכרזים', 3], ['tender', 3], ['tenders', 3], ['הגשה', 1],
          ['קול קורא', 2], ['פטור ממכרז', 2], ['ראדאר', 2]],
  examples: ['מכרזי סייבר שנסגרים השבוע', 'אילו מכרזים פתוחים בתקשורת?'],

  async handle(request, ctx) {
    const file = readJson(path.join(ctx.root, 'tenders/data/tenders.json'));
    if (!file || !Array.isArray(file.tenders)) {
      return { summary: 'קובץ המכרזים (tenders/data/tenders.json) חסר או פגום.', items: [] };
    }
    const today = todayIso(ctx.now());
    const topics = Object.entries(TENDER_TOPICS)
      .filter(([, terms]) => hits(request, terms).score > 0)
      .map(([id]) => id);
    let horizon = null;
    if (termRegex('היום').test(request)) horizon = 0;
    else if (['השבוע', 'דחוף', 'קרוב', 'בקרוב'].some((t) => termRegex(t).test(request))) horizon = 7;
    else if (termRegex('החודש').test(request)) horizon = 31;

    const open = file.tenders
      .map((t) => ({ ...t, daysLeft: t.deadlineAt ? daysBetween(today, t.deadlineAt) : null }))
      .filter((t) => t.daysLeft === null || t.daysLeft >= 0)
      .filter((t) => !topics.length || (t.topics || []).some((id) => topics.includes(id)))
      .filter((t) => horizon === null || (t.daysLeft !== null && t.daysLeft <= horizon))
      .sort((a, b) => (a.daysLeft ?? Infinity) - (b.daysLeft ?? Infinity));

    const label = (id) => (file.topics && file.topics[id] ? file.topics[id].label : id);
    const scope = [
      topics.length ? `בתחום ${topics.map(label).join(' / ')}` : '',
      horizon !== null ? `שנסגרים בתוך ${horizon} ימים` : '',
    ].filter(Boolean).join(' ');

    return {
      summary: open.length
        ? `${open.length} מכרזים פתוחים${scope ? ' ' + scope : ''} (עדכון ${file.generatedDate || '?'}).`
        : `אין מכרזים פתוחים${scope ? ' ' + scope : ''} (עדכון ${file.generatedDate || '?'}).`,
      items: open.slice(0, 10).map((t) => ({
        title: t.title,
        detail: `${t.publisher || t.sourceName || ''} · ${(t.topics || []).map(label).join(', ')}`
          + (t.deadlineAt ? ` · הגשה עד ${t.deadlineAt} (${t.daysLeft === 0 ? 'היום' : `עוד ${t.daysLeft} ימים`})` : ' · ללא מועד הגשה'),
        url: t.url,
      })),
      data: { count: open.length, topics, horizon },
    };
  },
};

const sourcesAgent = {
  id: 'sources',
  name: 'סוכן ניטור מקורות',
  icon: '📡',
  role: 'בריאות מקורות הסריקה: אילו אתרים נכשלו בסריקה האחרונה ולמה',
  terms: [['מקור', 2], ['מקורות', 3], ['סריקה', 3], ['סורק', 2], ['נכשל', 2], ['נכשלו', 2],
          ['תקלה', 2], ['תקלות', 2], ['בריאות', 2], ['source', 2], ['sources', 3]],
  examples: ['אילו מקורות נכשלו בסריקה?', 'מה מצב הסורק?'],

  async handle(request, ctx) {
    const status = readJson(path.join(ctx.root, 'tenders/data/status.json'));
    if (!status || !Array.isArray(status.sources)) {
      return { summary: 'אין נתוני סריקה (tenders/data/status.json).', items: [] };
    }
    const failed = status.sources.filter((s) => !s.ok);
    const ok = status.sources.length - failed.length;
    return {
      summary: `${ok} מתוך ${status.sources.length} מקורות נסרקו בהצלחה, ${failed.length} נכשלו (סריקה ${String(status.generatedAt || '').slice(0, 10)}).`,
      items: failed.slice(0, 15).map((s) => ({ title: s.name, detail: s.error || 'שגיאה לא ידועה', url: s.searchUrl })),
      data: { total: status.sources.length, ok, failed: failed.length },
    };
  },
};

const fxAgent = {
  id: 'fx',
  name: 'סוכן שער מטבע',
  icon: '💱',
  role: 'השער היציג של בנק ישראל והמרת סכומים בין דולר לשקל',
  terms: [['דולר', 3], ['שער', 2], ['שקל', 2], ['שקלים', 2], ['המרה', 2], ['להמיר', 2],
          ['מטבע', 2], ['USD', 3], ['ILS', 3], ['$', 3], ['₪', 2]],
  examples: ['מה השער היציג?', 'כמה זה 2,500 דולר בשקלים?'],

  async handle(request, ctx) {
    const fx = readJson(path.join(ctx.root, 'fx-rate.json'));
    if (!fx || !(fx.rate > 0)) return { summary: 'אין שער שמור (fx-rate.json).', items: [] };
    const age = daysBetween(fx.date, todayIso(ctx.now()));
    const stale = age > 4 ? ` — שימו לב: השער בן ${age} ימים` : '';
    const base = `שער יציג ${fx.rate} ₪ לדולר (${fx.date})${stale}.`;

    const m = request.match(/(\d[\d,]*(?:\.\d+)?)\s*(\$|₪|דולר|שקל|שקלים|ש"ח|ש״ח|usd|ils)?/i);
    if (!m) return { summary: base, items: [], data: { rate: fx.rate, date: fx.date } };
    const amount = parseFloat(m[1].replace(/,/g, ''));
    const unit = (m[2] || '').toLowerCase();
    const fromIls = ['₪', 'שקל', 'שקלים', 'ש"ח', 'ש״ח', 'ils'].includes(unit)
      || (!unit && /בדולר|לדולר|in usd|to usd/i.test(request));
    const fmt = (n) => n.toLocaleString('he-IL', { maximumFractionDigits: 2 });
    const line = fromIls
      ? `${fmt(amount)} ₪ = ${fmt(amount / fx.rate)} $`
      : `${fmt(amount)} $ = ${fmt(amount * fx.rate)} ₪`;
    return {
      summary: `${line}. ${base}`,
      items: [],
      data: { rate: fx.rate, date: fx.date, amount, converted: fromIls ? amount / fx.rate : amount * fx.rate },
    };
  },
};

const reportsAgent = {
  id: 'reports',
  name: 'סוכן דוחות',
  icon: '📊',
  role: 'הפקת דוחות Excel: התראות, מגמות לפי ישות והתפלגות חומרה',
  terms: [['דוח', 3], ['דוחות', 3], ['אקסל', 3], ['excel', 3], ['ייצוא', 3], ['לייצא', 3],
          ['report', 3], ['export', 3], ['מגמות', 1], ['התפלגות', 1]],
  examples: ['תוציא דוח התראות קריטיות לאקסל', 'דוח מגמות לפי ישות'],

  async handle(request) {
    let type = 'notifications';
    let label = 'דוח התראות';
    if (['מגמה', 'מגמות', 'ישות', 'ישויות', 'trend', 'trends'].some((t) => termRegex(t).test(request))) {
      type = 'trends'; label = 'דוח מגמות לפי ישות';
    } else if (['חומרה', 'התפלגות', 'severity'].some((t) => termRegex(t).test(request))) {
      type = 'severity'; label = 'דוח התפלגות חומרה';
    }
    const query = new URLSearchParams();
    if (type === 'notifications') {
      if (termRegex('קריטי').test(request) || termRegex('קריטיות').test(request)) query.set('severity', 'CRITICAL');
      else if (termRegex('גבוה').test(request) || termRegex('גבוהות').test(request)) query.set('severity', 'HIGH');
      if (termRegex('לא נקראו').test(request)) query.set('isRead', 'false');
    }
    const qs = query.toString();
    const url = `/api/export/${type}${qs ? '?' + qs : ''}`;
    return {
      summary: `${label} מוכן להורדה כקובץ Excel.`,
      items: [{ title: `⬇️ הורדת ${label}`, detail: url, url, download: true }],
      data: { type, url },
    };
  },
};

const decisionsAgent = {
  id: 'decisions',
  name: 'סוכן החלטות',
  icon: '🧠',
  role: 'הסוכן היוזם: מצב המערכת, חריגות, הסלמות והחלטות אחרונות',
  terms: [['החלטה', 3], ['החלטות', 3], ['חריגה', 3], ['חריגות', 3], ['הסלמה', 3],
          ['מצב', 1], ['דיוק', 2], ['anomaly', 3], ['decision', 3], ['decisions', 3]],
  examples: ['אילו החלטות התקבלו לאחרונה?', 'יש חריגות במערכת?'],

  async handle(request, ctx) {
    const agent = ctx.proactive;
    if (!agent) return { summary: 'הסוכן היוזם אינו מחובר לשרת הזה.', items: [] };
    const status = agent.getStatus();
    const s = status.situation || {};
    const decisions = status.recentDecisions || [];
    const running = status.isRunning ? 'פעיל' : 'עצור';
    const situation = status.situation
      ? `${s.criticalCount || 0} התראות קריטיות ו-${(s.anomalies || []).length} חריגות בחלון האחרון`
      : 'עדיין לא בוצע ניתוח מצב';
    return {
      summary: `הסוכן היוזם ${running}; ${situation}; ${decisions.length} החלטות אחרונות.`,
      items: decisions.slice(-5).reverse().map((d) => ({
        title: `${d.type || 'decision'} (${d.priority || '-'})`,
        detail: d.reason || d.action || '',
      })),
      data: { isRunning: status.isRunning, situation: status.situation, decisions: decisions.length },
    };
  },
};

const AGENTS = [notificationsAgent, tendersAgent, sourcesAgent, fxAgent, reportsAgent, decisionsAgent];

// ---------------------------------------------------------------------------
// הצוות: ניתוב, הרצה ומעקב
// ---------------------------------------------------------------------------

function route(request, agents = AGENTS) {
  return agents
    .map((a) => ({ agent: a, ...hits(request, a.terms) }))
    .filter((r) => r.score > 0)
    .sort((a, b) => b.score - a.score);
}

class AgentsTeam {
  constructor({ dbPath = 'notifications.db', root = __dirname, proactive = null, now = Date.now } = {}) {
    this.ctx = { dbPath, root, proactive, now };
    this.history = [];
    this.stats = Object.fromEntries(AGENTS.map((a) => [a.id, { handled: 0, failed: 0, lastAt: null, lastSummary: null }]));
  }

  list() {
    return AGENTS.map((a) => ({
      id: a.id, name: a.name, icon: a.icon, role: a.role,
      domain: [...new Set(a.terms.map(([t]) => t))].slice(0, 8),
      examples: a.examples,
      ...this.stats[a.id],
    }));
  }

  /**
   * מנתב בקשה ומריץ את הסוכנים המתאימים. agentId מכריח סוכן מסוים (לחיצה על כרטיס).
   */
  async ask(request, agentId) {
    const text = String(request || '').trim();
    if (!text) throw Object.assign(new Error('request is required'), { status: 400 });
    if (text.length > 500) throw Object.assign(new Error('request too long'), { status: 400 });

    let routed;
    if (agentId) {
      const forced = AGENTS.find((a) => a.id === agentId);
      if (!forced) throw Object.assign(new Error(`unknown agent: ${agentId}`), { status: 404 });
      routed = [{ agent: forced, score: 0, matched: [] }];
    } else {
      routed = route(text);
    }

    const task = { id: `t${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`,
                   request: text, at: new Date(this.ctx.now()).toISOString(), results: [] };

    if (!routed.length) {
      task.unrouted = true;
      task.message = 'הבקשה לא נוגעת בתחום של אף סוכן. בחרו סוכן מהרשימה או נסחו מחדש.';
    }

    task.results = await Promise.all(routed.map(async ({ agent, matched }) => {
      const st = this.stats[agent.id];
      const started = Date.now();
      try {
        const out = await agent.handle(text, this.ctx);
        st.handled++;
        st.lastAt = task.at;
        st.lastSummary = out.summary;
        return { agent: agent.id, name: agent.name, icon: agent.icon, matched, ok: true,
                 ms: Date.now() - started, ...out };
      } catch (e) {
        st.failed++;
        st.lastAt = task.at;
        st.lastSummary = `שגיאה: ${e.message}`;
        return { agent: agent.id, name: agent.name, icon: agent.icon, matched, ok: false,
                 ms: Date.now() - started, summary: `שגיאה: ${e.message}`, items: [] };
      }
    }));

    this.history.push(task);
    if (this.history.length > MAX_HISTORY) this.history.shift();
    return task;
  }

  recent(limit = 20) {
    return this.history.slice(-limit).reverse();
  }
}

module.exports = { AgentsTeam, AGENTS, route };
