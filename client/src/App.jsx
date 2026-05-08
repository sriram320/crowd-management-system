// client/src/App.jsx
import React, { useEffect, useState } from 'react';
import axios from 'axios';
import VenueMap3D from './VenueMap3D';
import VideoFeeds from './VideoFeeds';
import './index.css';


const API_BASE = 'http://localhost:8000';

function App() {
    const [alerts, setAlerts] = useState([]);
    const [activeCamera, setActiveCamera] = useState(null);
    const [systemStatus, setSystemStatus] = useState('NORMAL');
    const [volunteers, setVolunteers] = useState([]);

    // Poll the backend every 2 seconds
    useEffect(() => {
        const interval = setInterval(async () => {
            try {
                const alertRes = await axios.get(`${API_BASE}/counts`);
                // Simulate density (value) based on counts. Max capacity ~ 20.
                const stageDensity = Math.min((alertRes.data.stage || 0) / 20.0, 1.0);
                const webcamDensity = Math.min((alertRes.data.webcam || 0) / 20.0, 1.0);
                const foodDensity = Math.min((alertRes.data.food || 0) / 20.0, 1.0);
                // Calculate overall status
                let maxDensity = Math.max(stageDensity, webcamDensity, foodDensity);
                if (maxDensity > 0.75) setSystemStatus('CRITICAL');
                else if (maxDensity > 0.5) setSystemStatus('WARNING');
                else setSystemStatus('NORMAL');

                setAlerts([
                    { zone: 'Entry Gate', value: webcamDensity, rawCount: alertRes.data.webcam || 0 },
                    { zone: 'Stage', value: stageDensity, rawCount: alertRes.data.stage || 0 },
                    { zone: 'Food', value: foodDensity, rawCount: alertRes.data.food || 0 }
                ]);
                
                // Fetch volunteers
                const volRes = await axios.get(`${API_BASE}/api/volunteers`);
                setVolunteers(volRes.data);
            } catch (err) {
                console.error('Failed to fetch data', err);
            }
        }, 2000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="app-container">
            <header className="app-header">
                <div className="header-left">
                    <div className="logo-icon"></div>
                    <h1 className="title">Project Sentinel</h1>
                </div>
                <div className={`status-badge status-${systemStatus.toLowerCase()}`}>
                    <div className="status-dot"></div>
                    SYSTEM: {systemStatus}
                </div>
            </header>

            <div className="dashboard">
                <main className="map-section">
                    <VenueMap3D alerts={alerts} onCameraClick={setActiveCamera} />
                    <VideoFeeds activeCamera={activeCamera} onClose={() => setActiveCamera(null)} />
                </main>
                
                <aside className="sidebar">
                    <section className="glass-panel">
                        <h2>Zone Densities</h2>
                        <div className="zone-list">
                            {alerts.map((a, i) => (
                                <div key={i} className="zone-card">
                                    <div className="zone-header">
                                        <span className="zone-name">{a.zone}</span>
                                        <span className="zone-count">{a.rawCount} pax</span>
                                    </div>
                                    <div className="progress-bar-bg">
                                        <div 
                                            className="progress-bar-fill" 
                                            style={{ 
                                                width: `${a.value * 100}%`,
                                                background: a.value > 0.75 ? 'var(--critical)' : a.value > 0.5 ? 'var(--warning)' : 'var(--success)'
                                            }}
                                        ></div>
                                    </div>
                                    <div className="zone-footer">
                                        <span>Density: {Math.round(a.value * 100)}%</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </section>

                    <section className="glass-panel">
                        <h2>Active Volunteers ({volunteers.length})</h2>
                        <div className="volunteer-list">
                            {volunteers.length === 0 ? (
                                <div className="empty-state">No volunteers registered</div>
                            ) : (
                                volunteers.map((v, i) => (
                                    <div key={i} className="volunteer-card">
                                        <div className="vol-avatar">{v.name.charAt(0)}</div>
                                        <div className="vol-info">
                                            <div className="vol-name">{v.name}</div>
                                            <div className={`vol-status ${v.assigned_zone_id ? 'busy' : 'free'}`}>
                                                {v.assigned_zone_id ? `Assigned to ${v.assigned_zone_name}` : 'Available'}
                                            </div>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </section>
                </aside>
            </div>
        </div>
    );
}

export default App;
