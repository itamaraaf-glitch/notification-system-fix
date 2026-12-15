const { test, before } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const sqlite3 = require('sqlite3');

const { AgentsTeam, AGENTS, route } = require('../agents-team');
const { ensureSchema } = require('../db-schema');

const NOW = Date.parse('2026-12-15T10:00:00Z');
let root;
let dbPath;

const run = (db, sql, params = []) => new Promise((res, rej) => {
  db.run(sql, params, (e) => (e ? rej(e) : res()));
});

// fixture data instead of the live tenders/ files, which change every day
before(async () => {
  root = fs.mkdtempSync(path.join(os.tmpdir(), 'agents-team-'));
  fs.mkdirSync(path.join(root, 'tenders/data'), { recursive: true });
  fs.writeFileSync(path.join(root, 'tenders/data/tenders.json'), JSON.stringify({
    generatedDate: '2026-12-15',
    topics: { telecom: { label: 'תקשורת' }, infosec: { label: 'אבטחת מידע' }, it: { label: 'IT ומערכות מידע' } },
    tenders: [
      { title: 'מכרז סייבר', publisher: 'משרד א', topics: ['infosec'], deadlineAt: '2026-12-18', url: 'https://a.example/1' },
      { title: 'מכרז סיבים', publisher: 'עירייה ב', topics: ['telecom'], deadlineAt: '2027-01-30', url: 'https://a.example/2' },
      { title: 'מכרז שפג', publisher: 'משרד ג', topics: ['it'], deadlineAt: '2026-12-01', url: 'https://a.example/3' },
      { title: 'מכרז ללא מועד', publisher: 'משרד ד', topics: ['it'], deadlineAt: '', url: 'https://a.example/4' },
    ],
  }));
  fs.writeFileSync(path.join(root, 'tenders/data/status.json'), JSON.stringify({
    generatedAt: '2026-12-15T05:00:00Z',
    sources: [
      { name: 'מקור תקין', ok: true },
      { name: 'מקור חסום', ok: false, error: 'HTTP 403', searchUrl: 'https://b.example/' },
    ],
  }));
  fs.writeFileSync(path.join(root, 'fx-rate.json'), JSON.stringify({ rate: 3.3, date: '2026-12-14' }));

  dbPath = path.join(root, 'notifications.db');
  const db = await new Promise((res, rej) => { const d = new sqlite3.Database(dbPath, (e) => (e ? rej(e) : res(d))); });
  await ensureSchema(db);
  const rows = [['n1', 'deals', 'CRITICAL', 0], ['n2', 'deals', 'HIGH', 1], ['n3', 'clients', 'HIGH', 0], ['n4', 'clients', 'LOW', 0]];
  for (const [id, entity, sev, read] of rows) {
    await run(db, `INSERT INTO notifications (id, entity_type, entity_id, severity, title, is_read, created_at)
                   VALUES (?, ?, 'x', ?, ?, ?, datetime('now'))`, [id, entity, sev, `כותרת ${id}`, read]);
  }
  await new Promise((res) => db.close(res));
});

const team = (extra = {}) => new AgentsTeam({ dbPath, root, now: () => NOW, ...extra });
const ids = (q) => route(q).map((r) => r.agent.id);

test('every agent has a distinct id, a role and examples that route back to it', () => {
  assert.strictEqual(new Set(AGENTS.map((a) => a.id)).size, AGENTS.length);
  for (const a of AGENTS) {
    assert.ok(a.name && a.role && a.icon, `${a.id} is described`);
    for (const ex of a.examples) {
      assert.ok(ids(ex).includes(a.id), `example "${ex}" does not reach ${a.id}`);
    }
  }
});

test('a request is routed by domain, with Hebrew prefixes', () => {
  assert.deepStrictEqual(ids('מה קורה בהתראות?'), ['notifications']);
  assert.deepStrictEqual(ids('מהמכרזים של השבוע'), ['tenders']);
  assert.deepStrictEqual(ids('כמה זה 100 דולר'), ['fx']);
  assert.deepStrictEqual(ids('אילו מקורות נכשלו בסריקה'), ['sources']);
});

test('a request that spans two domains reaches both agents', () => {
  const r = ids('דוח התראות קריטיות לאקסל');
  assert.ok(r.includes('notifications') && r.includes('reports'), r.join(','));
});

test('a request outside every domain is not guessed', async () => {
  const t = await team().ask('מה מזג האוויר מחר?');
  assert.strictEqual(t.unrouted, true);
  assert.strictEqual(t.results.length, 0);
});

test('the notifications agent counts and filters by entity', async () => {
  const all = (await team().ask('כמה התראות יש?')).results[0];
  assert.strictEqual(all.data.total, 4);
  assert.strictEqual(all.data.unread, 3);
  assert.strictEqual(all.data.urgent, 3);
  assert.strictEqual(all.items[0].title, 'כותרת n1', 'unread critical first');

  const deals = (await team().ask('התראות על עסקאות')).results[0];
  assert.strictEqual(deals.data.total, 2);
});

test('the tenders agent drops expired tenders and filters by topic and horizon', async () => {
  const open = (await team().ask('אילו מכרזים פתוחים?')).results[0];
  assert.strictEqual(open.data.count, 3, 'the expired one is gone');
  assert.strictEqual(open.items[0].title, 'מכרז סייבר', 'nearest deadline first');

  const cyber = (await team().ask('מכרזי סייבר')).results[0];
  assert.deepStrictEqual(cyber.items.map((i) => i.title), ['מכרז סייבר']);

  const week = (await team().ask('מכרזים שנסגרים השבוע')).results[0];
  assert.deepStrictEqual(week.items.map((i) => i.title), ['מכרז סייבר']);
});

test('the sources agent lists the failed sources', async () => {
  const r = (await team().ask('אילו מקורות נכשלו?')).results[0];
  assert.deepStrictEqual(r.data, { total: 2, ok: 1, failed: 1 });
  assert.strictEqual(r.items[0].detail, 'HTTP 403');
});

test('the fx agent converts in both directions', async () => {
  const usd = (await team().ask('כמה זה 1,000 דולר?')).results[0];
  assert.strictEqual(Math.round(usd.data.converted), 3300);
  const ils = (await team().ask('330 שקל לדולר')).results[0];
  assert.strictEqual(Math.round(ils.data.converted), 100);
});

test('the reports agent picks the report type and filters', async () => {
  const crit = (await team().ask('דוח התראות קריטיות')).results.find((r) => r.agent === 'reports');
  assert.strictEqual(crit.data.url, '/api/export/notifications?severity=CRITICAL');
  const trends = (await team().ask('דוח מגמות')).results[0];
  assert.strictEqual(trends.data.type, 'trends');
});

test('the decisions agent reads the proactive agent it is given', async () => {
  const proactive = { getStatus: () => ({ isRunning: true, situation: { criticalCount: 6, anomalies: [] },
    recentDecisions: [{ type: 'escalate', priority: 'high', reason: '6 critical alerts' }] }) };
  const r = (await team({ proactive }).ask('אילו החלטות התקבלו?')).results[0];
  assert.match(r.summary, /פעיל/);
  assert.strictEqual(r.items[0].detail, '6 critical alerts');
});

test('a failing agent is reported, not thrown, and counted', async () => {
  const t = new AgentsTeam({ dbPath: path.join(root, 'no-such-dir', 'x.db'), root, now: () => NOW });
  const task = await t.ask('כמה התראות יש?');
  assert.strictEqual(task.results[0].ok, false);
  assert.strictEqual(t.list().find((a) => a.id === 'notifications').failed, 1);
});

test('forcing an agent bypasses routing; history and stats are kept', async () => {
  const t = team();
  const task = await t.ask('משהו כללי', 'fx');
  assert.deepStrictEqual(task.results.map((r) => r.agent), ['fx']);
  assert.strictEqual(t.recent()[0].id, task.id);
  assert.strictEqual(t.list().find((a) => a.id === 'fx').handled, 1);
  await assert.rejects(t.ask('x', 'nope'), /unknown agent/);
  await assert.rejects(t.ask('   '), /request is required/);
});
