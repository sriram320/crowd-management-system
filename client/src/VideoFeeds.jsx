// client/src/VideoFeeds.jsx
import React, { useEffect, useState } from 'react';
import axios from 'axios';

const FASTAPI_BASE = 'http://localhost:8000';

function VideoFeeds({ activeCamera, onClose }) {
    const [counts, setCounts] = useState({ webcam: 0, stage: 0 });
    const [isConnected, setIsConnected] = useState(false);

    useEffect(() => {
        const interval = setInterval(async () => {
            try {
                const res = await axios.get(`${FASTAPI_BASE}/counts`);
                setCounts(res.data);
                setIsConnected(true);
            } catch (err) {
                console.error('Failed to fetch counts', err);
                setIsConnected(false);
            }
        }, 1000);
        return () => clearInterval(interval);
    }, []);

    if (!activeCamera) return null;

    return (
        <div className="video-modal-container">
            <div className="video-modal-header">
                <h3>
                    {activeCamera === 'webcam' ? 'Entry Gate (Live)' : 
                     activeCamera === 'stage' ? 'Stage Feed (Heatmap)' : 
                     'Food Zone (Heatmap)'}
                </h3>
                <button className="close-btn" onClick={onClose}>&times;</button>
            </div>
            
            <div className="video-feed-wrapper">
                {isConnected ? (
                    <>
                        <img
                            src={`${FASTAPI_BASE}/video/${activeCamera}?t=${Date.now()}`}
                            alt={`${activeCamera} Feed`}
                            className="video-feed"
                        />
                        <div className="video-overlay-badges">
                            <span className="badge badge-live">✓ Live</span>
                            <span className="badge badge-count">
                                Count: {activeCamera === 'webcam' ? counts.webcam : counts.stage}
                            </span>
                        </div>
                    </>
                ) : (
                    <div className="video-placeholder">
                        <div className="spinner"></div>
                        <p>Connecting to Stream...</p>
                    </div>
                )}
            </div>
        </div>
    );
}

export default VideoFeeds;
