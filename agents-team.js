'use strict';
/**
 * צוות הסוכנים בצד השרת. הניתוב והסוכנים עצמם ב-agents-core.js, שרץ גם בדפדפן;
 * כאן רק מה שדורש את המחשב המקומי: קריאת קבצים מהדיסק, מסד ההתראות, והסוכן היוזם
 * שהשרת מריץ.
 *
 * הסוכנים קוראים נתונים בלבד. הם אינם מפעילים או עוצרים את הסוכן היוזם ואינם משנים
 * את מסד הנתונים — לכך יש את נקודות הקצה הקיימות של /api/agent.
 */

const fs = require('fs');
const path = require('path');
const sqlite3 = require('sqlite3');
const { AGENTS, Team, route, termRegex } = require('./agents-core');
const { ensureSchema } = require('./db-schema');

function openDb(dbPath) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(dbPath, (e) => (e ? reject(e) : resolve(db)));
  }).then((db) => ensureSchema(db));
}

const all = (db, sql, params = []) => new Promise((resolve, reject) => {
  db.all(sql, params, (e, rows) => (e ? reject(e) : resolve(rows)));
});

async function notifications(request, ctx) {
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
}

async function decisions(request, ctx) {
  const agent = ctx.proactive;
  if (!agent) return { summary: 'הסוכן היוזם אינו מחובר לשרת הזה.', items: [] };
  const status = agent.getStatus();
  const s = status.situation || {};
  const recent = status.recentDecisions || [];
  const running = status.isRunning ? 'פעיל' : 'עצור';
  const situation = status.situation
    ? `${s.criticalCount || 0} התראות קריטיות ו-${(s.anomalies || []).length} חריגות בחלון האחרון`
    : 'עדיין לא בוצע ניתוח מצב';
  return {
    summary: `הסוכן היוזם ${running}; ${situation}; ${recent.length} החלטות אחרונות.`,
    items: recent.slice(-5).reverse().map((d) => ({
      title: `${d.type || 'decision'} (${d.priority || '-'})`,
      detail: d.reason || d.action || '',
    })),
    data: { isRunning: status.isRunning, situation: status.situation, decisions: recent.length },
  };
}

class AgentsTeam extends Team {
  constructor({ dbPath = 'notifications.db', root = __dirname, proactive = null, now = Date.now } = {}) {
    const load = async (rel) => {
      try { return JSON.parse(fs.readFileSync(path.join(root, rel), 'utf8')); } catch (e) { return null; }
    };
    super({ ctx: { dbPath, root, proactive, now, load, server: true }, handlers: { notifications, decisions } });
  }
}

module.exports = { AgentsTeam, AGENTS, route };
