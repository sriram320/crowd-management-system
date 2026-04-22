// backend/server.js
/**
 * Express server for Phase 3 – receives alerts from Phase 2,
 * persists them, auto-generates tasks via taskEngine, and serves
 * data to the React frontend.
 */
const express = require('express');
const cors = require('cors');

const app = express();
app.use(cors({ origin: "http://localhost:5173" }));
app.use(express.json());


// In-memory alert store
const alerts = [];

// ── Webhook receiver (Step 3.4) ──────────────────────────────
app.post('/api/alert', (req, res) => {
    const alert = req.body;
    if (!alert || !alert.type) {
        return res.status(400).json({ error: 'Invalid alert payload' });
    }
    alert.receivedAt = new Date().toISOString();
    alerts.push(alert);
    console.log('Received alert:', alert);

    res.json({ status: 'ok' });
});

// Frontend polls for alerts
app.get('/api/alerts', (_req, res) => {
    res.json(alerts);
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => {
    console.log(`Phase-3 backend listening on http://localhost:${PORT}`);
});

