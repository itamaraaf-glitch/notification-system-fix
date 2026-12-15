// הדשבורד באתר ה-Pages טוען את agent/core/match.js ואת agents-core.js כסקריפטים רגילים,
// בלי module/require. כאן הם נטענים בדיוק כך, בהקשר נפרד — שבירה של נתיב הדפדפן
// (למשל require חדש בליבה) תיכשל כאן ולא רק אצל מי שפותח את הקישור.
const { test } = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');

function loadLikeTheBrowser(files) {
  const sandbox = { URLSearchParams, console };
  sandbox.globalThis = sandbox;
  vm.createContext(sandbox);
  for (const f of ['agent/core/match.js', 'agents-core.js']) {
    vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), sandbox, { filename: f });
  }
  const load = async (rel) => (rel in files ? JSON.parse(JSON.stringify(files[rel])) : null);
  return { core: sandbox.AgentsCore, load };
}

test('the page loads both scripts, in order, before its own code', () => {
  const html = fs.readFileSync(path.join(ROOT, 'agents-dashboard.html'), 'utf8');
  const a = html.indexOf('src="agent/core/match.js"');
  const b = html.indexOf('src="agents-core.js"');
  const c = html.indexOf('new AgentsCore.Team');
  assert.ok(a > 0 && a < b && b < c);
});

test('without a server the file-based agents answer and the others say they need one', async () => {
  const { core, load } = loadLikeTheBrowser({
    'fx-rate.json': { rate: 3.5, date: '2026-12-14' },
    'tenders/data/tenders.json': { generatedDate: '2026-12-15', topics: {},
      tenders: [{ title: 'מכרז א', topics: ['it'], deadlineAt: '2026-12-20' }] },
  });
  assert.ok(core, 'AgentsCore was exported to the page');
  const team = new core.Team({ ctx: { server: false, now: () => Date.parse('2026-12-15T10:00:00Z'), load } });

  const avail = Object.fromEntries(team.list().map((a) => [a.id, a.available]));
  assert.deepStrictEqual(avail, { notifications: false, tenders: true, sources: true, fx: true, reports: false, decisions: false });

  const fx = (await team.ask('כמה זה 100 דולר?')).results[0];
  assert.strictEqual(Math.round(fx.data.converted), 350);
  const tenders = (await team.ask('אילו מכרזים פתוחים?')).results[0];
  assert.strictEqual(tenders.data.count, 1);

  const both = await team.ask('דוח התראות קריטיות');
  assert.strictEqual(both.results.map((r) => `${r.agent}:${!!r.needsServer}`).sort().join(','),
    'notifications:true,reports:true');
  assert.strictEqual(team.list().find((a) => a.id === 'notifications').handled, 0, 'nothing ran');
});

test('the team state survives a reload (what the page keeps in localStorage)', async () => {
  const { core, load } = loadLikeTheBrowser({ 'fx-rate.json': { rate: 3.5, date: '2026-12-14' } });
  const ctx = { server: false, now: Date.now, load };
  const first = new core.Team({ ctx });
  await first.ask('מה השער?');
  const second = new core.Team({ ctx, state: JSON.parse(JSON.stringify(first.state())) });
  assert.strictEqual(second.recent().length, 1);
  assert.strictEqual(second.list().find((a) => a.id === 'fx').handled, 1);
});
