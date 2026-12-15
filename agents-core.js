/**
 * ליבת צוות הסוכנים — רצה גם בשרת (agents-team.js) וגם בדפדפן (agents-dashboard.html
 * מאתר ה-Pages, בלי שרת). כאן נמצאים הניתוב, הגדרת כל הסוכנים, והטיפול של הסוכנים
 * שצריכים רק קבצי JSON מפורסמים (מכרזים, מקורות, שער). סוכנים שקוראים את מסד הנתונים
 * המקומי או את הסוכן היוזם מסומנים serverOnly, והשרת מספק להם handler משלו.
 *
 * ctx: { load(relPath) → Promise<json|null>, now() → ms, server: boolean }
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./agent/core/match'));
  else root.AgentsCore = factory(root.AgentMatch);
})(typeof globalThis !== 'undefined' ? globalThis : this, function (match) {
  'use strict';

  const { termRegex, acronymRegex } = match;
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

  const has = (text, ...terms) => terms.some((t) => termRegex(t).test(text));
  const todayIso = (now) => new Date(now).toISOString().slice(0, 10);
  const daysBetween = (fromIso, toIso) => Math.round((Date.parse(toIso) - Date.parse(fromIso)) / DAY);

  // -------------------------------------------------------------------------
  // הסוכנים
  // -------------------------------------------------------------------------

  const notificationsAgent = {
    id: 'notifications',
    name: 'סוכן התראות',
    icon: '🔔',
    role: 'מיון התראות ה-CRM: כמה יש, כמה לא נקראו, ומה דחוף לטפל בו עכשיו',
    serverOnly: true,
    terms: [['התראה', 3], ['התראות', 3], ['notification', 3], ['notifications', 3],
            ['דחוף', 1], ['קריטי', 2], ['קריטיות', 2], ['לא נקראו', 2], ['עסקה', 1],
            ['עסקאות', 1], ['לקוח', 1], ['לקוחות', 1], ['משימה', 1], ['משימות', 1]],
    examples: ['כמה התראות קריטיות יש?', 'התראות על עסקאות שלא נקראו'],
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
      const file = await ctx.load('tenders/data/tenders.json');
      if (!file || !Array.isArray(file.tenders)) {
        return { summary: 'קובץ המכרזים (tenders/data/tenders.json) חסר או פגום.', items: [] };
      }
      const today = todayIso(ctx.now());
      const topics = Object.entries(TENDER_TOPICS)
        .filter(([, terms]) => hits(request, terms).score > 0)
        .map(([id]) => id);
      let horizon = null;
      if (has(request, 'היום')) horizon = 0;
      else if (has(request, 'השבוע', 'דחוף', 'קרוב', 'בקרוב')) horizon = 7;
      else if (has(request, 'החודש')) horizon = 31;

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
      const status = await ctx.load('tenders/data/status.json');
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
      const fx = await ctx.load('fx-rate.json');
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
    // הקישור שהוא מחזיר מוריד דוח שהשרת מפיק ממסד הנתונים המקומי
    serverOnly: true,
    terms: [['דוח', 3], ['דוחות', 3], ['אקסל', 3], ['excel', 3], ['ייצוא', 3], ['לייצא', 3],
            ['report', 3], ['export', 3], ['מגמות', 1], ['התפלגות', 1]],
    examples: ['תוציא דוח התראות קריטיות לאקסל', 'דוח מגמות לפי ישות'],

    async handle(request) {
      let type = 'notifications';
      let label = 'דוח התראות';
      if (has(request, 'מגמה', 'מגמות', 'ישות', 'ישויות', 'trend', 'trends')) {
        type = 'trends'; label = 'דוח מגמות לפי ישות';
      } else if (has(request, 'חומרה', 'התפלגות', 'severity')) {
        type = 'severity'; label = 'דוח התפלגות חומרה';
      }
      const query = new URLSearchParams();
      if (type === 'notifications') {
        if (has(request, 'קריטי', 'קריטיות')) query.set('severity', 'CRITICAL');
        else if (has(request, 'גבוה', 'גבוהות')) query.set('severity', 'HIGH');
        if (has(request, 'לא נקראו')) query.set('isRead', 'false');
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
    serverOnly: true,
    terms: [['החלטה', 3], ['החלטות', 3], ['חריגה', 3], ['חריגות', 3], ['הסלמה', 3],
            ['מצב', 1], ['דיוק', 2], ['anomaly', 3], ['decision', 3], ['decisions', 3]],
    examples: ['אילו החלטות התקבלו לאחרונה?', 'יש חריגות במערכת?'],
  };

  const AGENTS = [notificationsAgent, tendersAgent, sourcesAgent, fxAgent, reportsAgent, decisionsAgent];

  // -------------------------------------------------------------------------
  // הצוות: ניתוב, הרצה ומעקב
  // -------------------------------------------------------------------------

  function route(request, agents = AGENTS) {
    return agents
      .map((a) => ({ agent: a, ...hits(request, a.terms) }))
      .filter((r) => r.score > 0)
      .sort((a, b) => b.score - a.score);
  }

  const httpError = (message, status) => Object.assign(new Error(message), { status });

  class Team {
    /**
     * handlers: מימושים לסוכני serverOnly (רק בשרת). בלי שרת, סוכן כזה עונה שהוא
     * דורש שרת מקומי — הבקשה עדיין מנותבת אליו, כדי שיהיה ברור מי היה מטפל בה.
     */
    constructor({ ctx, handlers = {}, state = null }) {
      this.ctx = ctx;
      this.handlers = handlers;
      this.history = (state && state.history) || [];
      const saved = (state && state.stats) || {};
      this.stats = Object.fromEntries(AGENTS.map((a) => [a.id,
        { handled: 0, failed: 0, lastAt: null, lastSummary: null, ...saved[a.id] }]));
    }

    available(agent) {
      return !agent.serverOnly || !!this.ctx.server;
    }

    list() {
      return AGENTS.map((a) => ({
        id: a.id, name: a.name, icon: a.icon, role: a.role,
        available: this.available(a),
        domain: [...new Set(a.terms.map(([t]) => t))].slice(0, 8),
        examples: a.examples,
        ...this.stats[a.id],
      }));
    }

    /** מנתב בקשה ומריץ את הסוכנים המתאימים. agentId מכריח סוכן מסוים (לחיצה על כרטיס). */
    async ask(request, agentId) {
      const text = String(request || '').trim();
      if (!text) throw httpError('request is required', 400);
      if (text.length > 500) throw httpError('request too long', 400);

      let routed;
      if (agentId) {
        const forced = AGENTS.find((a) => a.id === agentId);
        if (!forced) throw httpError(`unknown agent: ${agentId}`, 404);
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
        const base = { agent: agent.id, name: agent.name, icon: agent.icon, matched };
        if (!this.available(agent)) {
          return { ...base, ok: true, needsServer: true, ms: 0, items: [],
                   summary: 'הסוכן הזה קורא את הנתונים שבמחשב שלך, ולכן עונה רק כשהשרת המקומי פועל (npm run dashboard).' };
        }
        const st = this.stats[agent.id];
        const started = Date.now();
        try {
          const out = await (this.handlers[agent.id] || agent.handle)(text, this.ctx);
          st.handled++;
          st.lastAt = task.at;
          st.lastSummary = out.summary;
          return { ...base, ok: true, ms: Date.now() - started, ...out };
        } catch (e) {
          st.failed++;
          st.lastAt = task.at;
          st.lastSummary = `שגיאה: ${e.message}`;
          return { ...base, ok: false, ms: Date.now() - started, summary: `שגיאה: ${e.message}`, items: [] };
        }
      }));

      this.history.push(task);
      if (this.history.length > MAX_HISTORY) this.history.shift();
      return task;
    }

    recent(limit = 20) {
      return this.history.slice(-limit).reverse();
    }

    state() {
      return { history: this.history, stats: this.stats };
    }
  }

  return { AGENTS, Team, route, hits, termRegex };
});
