// client/src/App.jsx
import React, { useEffect, useState } from 'react';
import axios from 'axios';
import VenueMap3D from './VenueMap3D';
import VideoFeeds from './VideoFeeds';
import './index.css';


const API_BASE = 'http://localhost:3001';

function App() {
    const [alerts, setAlerts] = useState([]);
    const [activeCamera, setActiveCamera] = useState(null);

    // Poll the backend every 2 seconds
    useEffect(() => {
        const interval = setInterval(async () => {
            try {
                const alertRes = await axios.get(`${API_BASE}/api/alerts`);
                setAlerts(alertRes.data);
            } catch (err) {
                console.error('Failed to fetch data', err);
            }
        }, 2000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="app-container">
            <h1 className="title">Project Sentinel Command Center</h1>
            <div className="dashboard">
                <div className="map-section">
                    <VenueMap3D alerts={alerts} onCameraClick={setActiveCamera} />
                    <VideoFeeds activeCamera={activeCamera} onClose={() => setActiveCamera(null)} />
                </div>
            </div>
        </div>
    );
}

export default App;
