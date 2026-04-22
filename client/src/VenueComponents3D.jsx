// client/src/VenueComponents3D.jsx
import React from 'react';
import { Text, SpotLight } from '@react-three/drei';
import * as THREE from 'three';

const FONT_URL = "https://fonts.gstatic.com/s/inter/v12/UcCO3FwrK3iLTeHuS_fvQtMwCp50KnMw2boKoduKmMEVuLyfMZhrib2Bg-4.ttf";

// Stage Component
export function StageModel({ position, rotation = [0, 0, 0] }) {
    const targetLeft = new THREE.Object3D();
    targetLeft.position.set(position[0], position[1], position[2] + 4);
    
    const targetRight = new THREE.Object3D();
    targetRight.position.set(position[0], position[1], position[2] + 4);

    return (
        <group position={position} rotation={rotation}>
            {/* Main Stage Platform */}
            <mesh position={[0, 0.5, 0]} castShadow receiveShadow>
                <boxGeometry args={[14, 1, 8]} />
                <meshStandardMaterial color="#1a1a24" roughness={0.4} metalness={0.6} />
            </mesh>
            
            {/* LED Screen Back */}
            <mesh position={[0, 4, -3.8]} castShadow>
                <boxGeometry args={[12, 6, 0.4]} />
                <meshStandardMaterial emissive="#3a86ff" emissiveIntensity={1.5} color="#000" />
            </mesh>

            {/* Stage Truss Framework */}
            <mesh position={[-6.8, 4.5, -2]} castShadow>
                <cylinderGeometry args={[0.08, 0.08, 9, 8]} />
                <meshStandardMaterial color="#222" metalness={0.8} />
            </mesh>
            <mesh position={[6.8, 4.5, -2]} castShadow>
                <cylinderGeometry args={[0.08, 0.08, 9, 8]} />
                <meshStandardMaterial color="#222" metalness={0.8} />
            </mesh>
            <mesh position={[0, 8.5, -2]} rotation={[0, 0, Math.PI/2]} castShadow>
                <cylinderGeometry args={[0.08, 0.08, 14, 8]} />
                <meshStandardMaterial color="#222" metalness={0.8} />
            </mesh>

            {/* Concert Lights */}
            <SpotLight position={[-4, 8, -2]} angle={0.5} penumbra={0.5} castShadow intensity={150} color="#ff006e" distance={20} />
            <SpotLight position={[4, 8, -2]} angle={0.5} penumbra={0.5} castShadow intensity={150} color="#00f5d4" distance={20} />
            <SpotLight position={[0, 8, -2]} angle={0.6} penumbra={0.8} castShadow intensity={100} color="#fee440" distance={20} />

            <Text position={[0, 4.5, -3.5]} fontSize={1.2} color="#fff" font={FONT_URL} outlineWidth={0.02} outlineColor="#000">
                MAIN STAGE
            </Text>
        </group>
    );
}


export function EntryGates({ position, rotation = [0, 0, 0] }) {
    return (
        <group position={position} rotation={rotation}>
            {/* Main Arch structure */}
            <mesh position={[-4.5, 2.5, 0]} castShadow>
                <boxGeometry args={[0.8, 5, 1.5]} />
                <meshStandardMaterial color="#222" metalness={0.4} />
            </mesh>
            <mesh position={[4.5, 2.5, 0]} castShadow>
                <boxGeometry args={[0.8, 5, 1.5]} />
                <meshStandardMaterial color="#222" metalness={0.4} />
            </mesh>
            <mesh position={[0, 4.8, 0]} castShadow>
                <boxGeometry args={[9.8, 1, 1.5]} />
                <meshStandardMaterial color="#1a1a1a" metalness={0.6} />
            </mesh>
            
            <Text position={[0, 4.8, 0.8]} fontSize={0.6} color="#00ffcc" font={FONT_URL}>
                ENTRY GATE TERMINAL
            </Text>
            
            {/* Turnstile Scanners */}
            {[-2.5, 0, 2.5].map((x, i) => (
                <group key={i} position={[x, 0.6, 0]}>
                    <mesh castShadow>
                        <boxGeometry args={[1, 1.2, 0.6]} />
                        <meshStandardMaterial color="#333" roughness={0.6} />
                    </mesh>
                    <mesh position={[0, 0.65, 0.1]} rotation={[-0.2, 0, 0]}>
                        <boxGeometry args={[0.8, 0.4, 0.1]} />
                        <meshStandardMaterial emissive="#00ffcc" emissiveIntensity={0.8} color="#000" />
                    </mesh>
                    <pointLight position={[0, 1, 0.5]} intensity={0.5} color="#00ffcc" distance={2} />
                </group>
            ))}
        </group>
    );
}
