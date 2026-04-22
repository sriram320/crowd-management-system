// webhook_server.js
/**
 * Node.js Express server with Socket.io for receiving alerts from FastAPI (Layer 2)
 * and broadcasting real‑time events to connected frontend clients.
 * Port: 3000
 */

const express = require('express');
const http = require('http');
const { Server } = require('socket.io');
const cors = require('cors');
const { v4: uuidv4 } = require('uuid');

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
    cors: {
        origin: ['http://localhost:3000', 'http://localhost:3001'],
        methods: ['GET', 'POST']
    }
});

app.use(cors({ origin: ['http://localhost:3000', 'http://localhost:3001'] }));
app.use(express.json());

// In‑memory data structures
const activeAlerts = [];
const alertHistory = [];

// Helper to emit density updates (mock values) every 3 seconds
function emitDensityUpdate() {
    const payload = {
        cam_02_density: parseFloat((Math.random()).toFixed(3)),
        cam_03_density: parseFloat((Math.random()).toFixed(3)),
        timestamp: new Date().toISOString()
    };
    io.emit('density_update', payload);
}
setInterval(emitDensityUpdate, 3000);

// Routes
app.post('/webhook', (req, res) => {
    const { alert_id, alert_type } = req.body;
    if (!alert_id || !alert_type) {
        return res.status(400).json({ error: 'alert_id and alert_type are required' });
    }
    const webhook_id = uuidv4();
    const timestamp = new Date().toISOString();
    const alert = { ...req.body, webhook_id, timestamp };
    activeAlerts.push(alert);
    alertHistory.push(alert);

    // Emit to all connected clients
    io.emit('task_alert', {
        alert_id,
        zone: alert.zone || null,
        zone_coords: alert.zone_coordinates || null,
        volunteers_needed: alert.required_volunteers || alert.required_volunteers || null,
        severity: alert.severity,
        timestamp
    });

    res.json({ status: 'received', webhook_id, timestamp });
});

app.get('/status', (req, res) => {
    const uptime = Date.now() - serverStartTime;
    const connected_clients = io.engine.clientsCount;
    const active_alerts = activeAlerts.length;
    res.json({ uptime, connected_clients, active_alerts });
});

// Socket.io listeners from frontend
io.on('connection', (socket) => {
    console.log('Client connected', socket.id);

    socket.on('disconnect', () => {
        console.log('Client disconnected', socket.id);
    });
});

const serverStartTime = Date.now();
const PORT = 3000;
server.listen(PORT, () => {
    console.log(`Webhook server listening on http://localhost:${PORT}`);
});
