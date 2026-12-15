#!/usr/bin/env node
/**Dashboard & Agent Startup Script*/

const express = require('express');
const ExcelExportService = require('./excel-export-service');
const ProactiveAIAgent = require('./ai-proactive-agent');
const { AgentsTeam } = require('./agents-team');
const path = require('path');

const app = express();
// מסד הנתונים ניתן להחלפה דרך AI_DB_PATH — קודם היה קבוע, ולכן אי אפשר היה
// להריץ מופע שני או לבדוק את השרת מול מסד נתונים נפרד
const DB_PATH = process.env.AI_DB_PATH || 'notifications.db';
const exportService = new ExcelExportService(DB_PATH);
let agent = new ProactiveAIAgent({
  dbPath: DB_PATH,
  decisionInterval: 30000,
  batchSize: 20
});

// צוות הסוכנים קורא את מצב הסוכן היוזם שהשרת הזה מריץ — לא מופע נפרד שלו
const team = new AgentsTeam({ dbPath: DB_PATH, root: __dirname, proactive: agent });

const { secure, HOST } = require('./server-security');
const PORT = process.env.PORT || 3000;

app.use(express.json());
secure(app, PORT);   // לפני הגשת הקבצים — ראו server-security.js
app.use(express.static('.'));

// ============ EXPORT ENDPOINTS ============
app.post('/api/export', async (req, res) => {
  try {
    const { reportType, filters } = req.body;
    if (!reportType) {
      return res.status(400).json({ error: 'reportType is required' });
    }

    const workbook = await exportService.createCustomReport(reportType, filters || {});
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename="report-${reportType}-${Date.now()}.xlsx"`);
    await workbook.xlsx.write(res);
    res.end();
  } catch (error) {
    console.error('Export error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/export/:type', async (req, res) => {
  try {
    const { type } = req.params;
    const filters = {
      entityType: req.query.entityType,
      entityId: req.query.entityId,
      severity: req.query.severity,
      startDate: req.query.startDate,
      endDate: req.query.endDate,
      isRead: req.query.isRead === 'true' ? true : req.query.isRead === 'false' ? false : undefined
    };

    const workbook = await exportService.createCustomReport(type, filters);
    res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
    res.setHeader('Content-Disposition', `attachment; filename="report-${type}-${Date.now()}.xlsx"`);
    await workbook.xlsx.write(res);
    res.end();
  } catch (error) {
    console.error('Export error:', error);
    res.status(500).json({ error: error.message });
  }
});

// ============ AGENT ENDPOINTS ============
app.get('/api/agent/status', (req, res) => {
  try {
    const status = agent.getStatus();
    res.json(status);
  } catch (error) {
    console.error('Status error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/agent/start', (req, res) => {
  try {
    if (!agent.isRunning) {
      agent.startProactive();
      res.json({ success: true, message: 'Agent started' });
    } else {
      res.json({ success: false, message: 'Agent already running' });
    }
  } catch (error) {
    console.error('Start error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.post('/api/agent/stop', (req, res) => {
  try {
    if (agent.isRunning) {
      agent.stopProactive();
      res.json({ success: true, message: 'Agent stopped' });
    } else {
      res.json({ success: false, message: 'Agent not running' });
    }
  } catch (error) {
    console.error('Stop error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/agent/metrics', (req, res) => {
  try {
    const status = agent.getStatus();
    res.json({
      analyzed: status.stats?.analyzed || 0,
      learned: status.stats?.learned || 0,
      anomalies: status.stats?.anomalies || 0,
      accuracy: status.stats?.accuracy || 0,
      feedbackCount: 0,
      overallAccuracy: status.stats?.accuracy || 0,
      improvement: 0,
      mae: 0,
      criticalCount: status.situation?.criticalCount || 0,
      highCount: status.situation?.highCount || 0,
      systemAnomalies: status.situation?.anomalies?.length || 0,
      isRunning: status.isRunning
    });
  } catch (error) {
    console.error('Metrics error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/agent/decisions', (req, res) => {
  try {
    const status = agent.getStatus();
    res.json(status.recentDecisions || []);
  } catch (error) {
    console.error('Decisions error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/agent/actions', (req, res) => {
  try {
    const status = agent.getStatus();
    res.json(status.recentActions || []);
  } catch (error) {
    console.error('Actions error:', error);
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/agent/logs', (req, res) => {
  try {
    const limit = parseInt(req.query.limit) || 20;
    const status = agent.getStatus();
    const logs = status.logs || [];
    res.json(logs.slice(-limit));
  } catch (error) {
    console.error('Logs error:', error);
    res.status(500).json({ error: error.message });
  }
});

// ============ AGENTS TEAM ENDPOINTS ============
app.get('/api/agents', (req, res) => {
  res.json(team.list());
});

app.get('/api/agents/history', (req, res) => {
  const limit = Math.min(parseInt(req.query.limit) || 20, 50);
  res.json(team.recent(limit));
});

app.post('/api/agents/ask', async (req, res) => {
  try {
    const { request, agent: agentId } = req.body || {};
    res.json(await team.ask(request, agentId));
  } catch (error) {
    res.status(error.status || 500).json({ error: error.message });
  }
});

// Root endpoint
app.get('/', (req, res) => {
  res.send(`
    <!DOCTYPE html>
    <html dir="rtl">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>סוכן AI</title>
      <style>
        body {
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
          max-width: 600px;
          margin: 50px auto;
          padding: 20px;
          text-align: center;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          min-height: 100vh;
          color: white;
        }
        h1 { font-size: 2.5em; margin-bottom: 10px; }
        .links {
          display: flex;
          flex-direction: column;
          gap: 15px;
          margin-top: 30px;
        }
        a {
          padding: 15px 20px;
          background: white;
          color: #667eea;
          text-decoration: none;
          border-radius: 8px;
          font-weight: 600;
          transition: transform 0.2s;
        }
        a:hover { transform: scale(1.05); }
        .status {
          background: rgba(255,255,255,0.2);
          padding: 20px;
          border-radius: 8px;
          margin: 20px 0;
          font-size: 1.1em;
        }
      </style>
    </head>
    <body>
      <h1>🤖 סוכן AI</h1>
      <div class="status">
        <p>שרת API פעיל ודשבורד זמין</p>
      </div>
      <div class="links">
        <a href="/agents-dashboard.html">🧑‍🤝‍🧑 צוות הסוכנים</a>
        <a href="/ai-dashboard.html">📊 דשבורד בזמן אמת</a>
        <a href="/export.html">📁 ייצוא דוחות</a>
        <a href="/api/agent/status">📋 API Status</a>
      </div>
    </body>
    </html>
  `);
});

app.listen(PORT, HOST, () => {
  console.log(`
╔════════════════════════════════════════════╗
║           🤖 סוכן AI - דשבורד              ║
╚════════════════════════════════════════════╝

🌐 שרת דשבורד: http://localhost:${PORT}
🗄️  מסד נתונים:  ${DB_PATH}
📊 דשבורד:     http://localhost:${PORT}/ai-dashboard.html
🧑‍🤝‍🧑 סוכנים:     http://localhost:${PORT}/agents-dashboard.html
📁 ייצוא:      http://localhost:${PORT}/export.html

API Endpoints:
  GET  /api/agent/status    - מצב המערכת המלא
  GET  /api/agent/metrics   - מדדים עיקריים
  GET  /api/agent/decisions - החלטות אחרונות
  GET  /api/agent/actions   - פעולות שבוצעו
  GET  /api/agent/logs      - לוגים
  POST /api/agent/start     - הפעלת סוכן
  POST /api/agent/stop      - עצירת סוכן
  GET  /api/agents          - צוות הסוכנים ותפקידיהם
  POST /api/agents/ask      - בקשה לצוות (מנותבת לפי תחום)
  GET  /api/agents/history  - משימות אחרונות

Press Ctrl+C to stop server
`);
  // הדשבורד מציג את הסוכן שהוא עצמו מריץ. בלי הפעלה אוטומטית הדף נראה ריק גם
  // כשסוכן אחר רץ בטרמינל אחר — שני תהליכים נפרדים. AUTO_START=0 מבטל.
  if (process.env.AUTO_START !== '0') {
    try {
      agent.startProactive();
      console.log('🟢 הסוכן הופעל אוטומטית — הדשבורד יציג נתונים חיים');
    } catch (e) {
      console.error('⚠️ הפעלת הסוכן נכשלה:', e.message);
    }
  }
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\n🛑 Shutting down...');
  if (agent.isRunning) {
    agent.stopProactive();
  }
  process.exit(0);
});
