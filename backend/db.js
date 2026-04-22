// backend/db.js
const sqlite3 = require('sqlite3').verbose();
const path = require('path');

// Database file in the backend folder
const dbPath = path.resolve(__dirname, 'sentinel.db');
const db = new sqlite3.Database(dbPath, (err) => {
    if (err) {
        console.error('Failed to open SQLite DB:', err.message);
    } else {
        console.log('Connected to SQLite DB at', dbPath);
    }
});

// Initialize tables if they don't exist
const initSql = `
CREATE TABLE IF NOT EXISTS alerts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  type TEXT NOT NULL,
  payload TEXT NOT NULL,
  received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS assignments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  alert_id INTEGER NOT NULL,
  volunteer_id INTEGER NOT NULL,
  assigned_at TEXT NOT NULL,
  FOREIGN KEY(alert_id) REFERENCES alerts(id)
);
`;

db.exec(initSql, (err) => {
    if (err) {
        console.error('Failed to create tables:', err.message);
    } else {
        console.log('SQLite tables ensured');
    }
});

module.exports = db;
