// client/src/VenueMap3D.jsx
import React, { useMemo } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, ContactShadows, Text } from '@react-three/drei';
import * as THREE from 'three';
import CameraNode3D from './CameraNode3D';
import { StageModel, EntryGates } from './VenueComponents3D';

function VenueFloor({ alerts }) {
    // A dark stylized floor
    return (
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[80, 80]} />
            <meshStandardMaterial color="#0f0f1a" roughness={0.8} />
        </mesh>
    );
}

function Wall({ position, args, color = "#1a1a2e" }) {
    return (
        <mesh position={position} castShadow receiveShadow>
            <boxGeometry args={args} />
            <meshStandardMaterial color={color} roughness={0.5} opacity={0.8} transparent />
        </mesh>
    );
}

function HeatmapZone({ position, size, densityScore, label }) {
    // Convert 0.0 - 1.0 density score to a color (Green -> Yellow -> Red)
    const color = useMemo(() => {
        let r, g, b = 0;
        if (densityScore < 0.5) {
            // green to yellow
            r = Math.floor(255 * (densityScore * 2));
            g = 255;
        } else {
            // yellow to red
            r = 255;
            g = Math.floor(255 * (1 - (densityScore - 0.5) * 2));
        }
        return `rgb(${r}, ${g}, ${b})`;
    }, [densityScore]);

    return (
        <group position={position}>
            {/* The Heatmap Plane Overlay */}
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.05, 0]}>
                <planeGeometry args={size} />
                <meshBasicMaterial color={color} transparent opacity={0.6} side={THREE.DoubleSide} />
            </mesh>
        </group>
    );
}

function VenueMap3D({ alerts, onCameraClick }) {
    // Extract densities from alerts array securely
    const getDensity = (zoneName) => {
        const alert = alerts.find(a => a.zone === zoneName);
        if (alert) return alert.value; // Assuming value holds density (0-1)
        return 0.05; // Default low density
    };

    return (
        <div className="venue-map-container" style={{ width: '100%', height: '100%', background: '#050508' }}>
            <Canvas shadows camera={{ position: [0, 15, 15], fov: 45 }}>
                <color attach="background" args={['#050508']} />
                
                {/* Lighting */}
                <ambientLight intensity={0.4} />
                <directionalLight position={[10, 20, 10]} intensity={1} castShadow shadow-mapSize={[1024, 1024]} />
                <Environment preset="city" />

                {/* Venue Layout */}
                <VenueFloor alerts={alerts} />
                
                {/* Exterior Walls */}
                <Wall position={[0, 1, -40]} args={[80, 2, 0.5]} />
                <Wall position={[0, 1, 40]} args={[80, 2, 0.5]} />
                <Wall position={[-40, 1, 0]} args={[0.5, 2, 80]} />
                <Wall position={[40, 1, 0]} args={[0.5, 2, 80]} />

                {/* Highly Detailed 3D Architectural Models */}
                <StageModel position={[0, 0, -25]} rotation={[0, 0, 0]} />
                <EntryGates position={[0, 0, 30]} />

                {/* Heatmap Zones (Floor Overlay under the models) */}
                <HeatmapZone position={[0, 0, -25]} size={[24, 12]} densityScore={getDensity('Stage')} label="STAGE" />
                <HeatmapZone position={[0, 0, 30]} size={[20, 8]} densityScore={getDensity('Entry Gate')} label="ENTRY" />
                <HeatmapZone position={[-20, 0, 0]} size={[15, 15]} densityScore={getDensity('Food')} label="FOOD" />

                {/* Interactive Camera Nodes */}
                <CameraNode3D position={[0, 7, 30]} rotation={[0, Math.PI, 0]} cameraId="webcam" label="Gate Scanner" onClick={() => onCameraClick('webcam')} />
                <CameraNode3D position={[0, 9, -23]} rotation={[0, 0, 0]} cameraId="stage" label="Stage Camera" onClick={() => onCameraClick('stage')} />
                <CameraNode3D position={[-18, 5, 0]} rotation={[0, Math.PI/2, 0]} cameraId="food" label="Food Camera" onClick={() => onCameraClick('food')} />

                {/* Soft shadows under objects */}
                <ContactShadows position={[0, 0.01, 0]} opacity={0.5} scale={80} blur={2} />

                {/* Camera Controls */}
                <OrbitControls 
                    makeDefault 
                    minPolarAngle={0} 
                    maxPolarAngle={Math.PI / 2 - 0.1} 
                    minDistance={5} 
                    maxDistance={80} 
                    target={[0, 0, 0]}
                />
            </Canvas>
        </div>
    );
}

export default VenueMap3D;
