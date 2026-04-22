// client/src/CameraNode3D.jsx
import React, { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import * as THREE from 'three';

function CameraNode3D({ position, rotation, cameraId, label, onClick }) {
    const groupRef = useRef();
    const [hovered, setHover] = useState(false);

    // Slight floating animation
    useFrame((state) => {
        if (groupRef.current) {
            groupRef.current.position.y = position[1] + Math.sin(state.clock.elapsedTime * 2 + position[0]) * 0.1;
        }
    });

    return (
        <group 
            ref={groupRef} 
            position={position} 
            rotation={rotation}
            onClick={(e) => {
                e.stopPropagation();
                onClick(cameraId);
            }}
            onPointerOver={() => setHover(true)}
            onPointerOut={() => setHover(false)}
        >
            {/* Camera Body (Box) */}
            <mesh castShadow>
                <boxGeometry args={[0.5, 0.4, 0.8]} />
                <meshStandardMaterial color={hovered ? "#ffbe0b" : "#4a4a5e"} />
            </mesh>

            {/* Lens (Cylinder) */}
            <mesh position={[0, 0, 0.45]} rotation={[Math.PI / 2, 0, 0]} castShadow>
                <cylinderGeometry args={[0.2, 0.2, 0.2, 16]} />
                <meshStandardMaterial color="#111" />
            </mesh>

            {/* Glowing red LED on the camera */}
            <mesh position={[0.15, 0.1, 0.55]}>
                <sphereGeometry args={[0.05, 8, 8]} />
                <meshBasicMaterial color="#ff0000" />
            </mesh>
            <pointLight position={[0.15, 0.1, 0.6]} intensity={0.5} color="#ff0000" distance={2} />

            {/* HTML Label Floating Above */}
            <Html position={[0, 0.8, 0]} center zIndexRange={[100, 0]}>
                <div style={{
                    background: hovered ? 'rgba(255, 190, 11, 0.9)' : 'rgba(0, 0, 0, 0.7)',
                    color: hovered ? '#000' : '#fff',
                    padding: '4px 8px',
                    borderRadius: '4px',
                    fontSize: '12px',
                    fontWeight: 'bold',
                    pointerEvents: 'none',
                    transition: 'all 0.2s',
                    whiteSpace: 'nowrap',
                    border: hovered ? '1px solid #fff' : '1px solid rgba(255,255,255,0.2)',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.5)'
                }}>
                    {label} {hovered && ' (Click to View)'}
                </div>
            </Html>
        </group>
    );
}

export default CameraNode3D;
