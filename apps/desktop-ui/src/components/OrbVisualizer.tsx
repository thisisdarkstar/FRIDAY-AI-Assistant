import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';

export type AssistantState = 'idle' | 'listening' | 'thinking' | 'speaking';

interface OrbVisualizerProps {
  state: AssistantState;
  onClick?: () => void;
}

export const OrbVisualizer: React.FC<OrbVisualizerProps> = ({ state, onClick }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const stateRef = useRef<AssistantState>(state);

  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // Dimensions
    const width = 280;
    const height = 280;

    // 1. Scene & Camera
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000);
    camera.position.z = 5.2;

    // 2. WebGL Renderer
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // 3. Globe Particle System (Point Cloud Sphere)
    const particleCount = 1400;
    const particleGeometry = new THREE.BufferGeometry();
    const particlePositions = new Float32Array(particleCount * 3);
    const originalPositions = new Float32Array(particleCount * 3);
    const particleColors = new Float32Array(particleCount * 3);

    const radius = 1.45;
    for (let i = 0; i < particleCount; i++) {
      // Golden Spiral distribution on sphere
      const phi = Math.acos(-1 + (2 * i) / particleCount);
      const theta = Math.sqrt(particleCount * Math.PI) * phi;

      const x = radius * Math.cos(theta) * Math.sin(phi);
      const y = radius * Math.sin(theta) * Math.sin(phi);
      const z = radius * Math.cos(phi);

      particlePositions[i * 3] = x;
      particlePositions[i * 3 + 1] = y;
      particlePositions[i * 3 + 2] = z;

      originalPositions[i * 3] = x;
      originalPositions[i * 3 + 1] = y;
      originalPositions[i * 3 + 2] = z;

      // Initial Cyan/Blue Tint
      particleColors[i * 3] = 0.1;
      particleColors[i * 3 + 1] = 0.8;
      particleColors[i * 3 + 2] = 1.0;
    }

    particleGeometry.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    particleGeometry.setAttribute('color', new THREE.BufferAttribute(particleColors, 3));

    // Particle Material
    const particleMaterial = new THREE.PointsMaterial({
      size: 0.045,
      vertexColors: true,
      transparent: true,
      opacity: 0.85,
      blending: THREE.AdditiveBlending,
    });

    const particleSphere = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particleSphere);

    // 4. Wireframe Holographic Core
    const coreGeometry = new THREE.IcosahedronGeometry(1.0, 3);
    const coreMaterial = new THREE.MeshBasicMaterial({
      color: 0x00d4ff,
      wireframe: true,
      transparent: true,
      opacity: 0.25,
      blending: THREE.AdditiveBlending,
    });
    const coreMesh = new THREE.Mesh(coreGeometry, coreMaterial);
    scene.add(coreMesh);

    // 5. Inner Pulsing Core
    const innerGeometry = new THREE.SphereGeometry(0.55, 24, 24);
    const innerMaterial = new THREE.MeshBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.5,
      blending: THREE.AdditiveBlending,
    });
    const innerMesh = new THREE.Mesh(innerGeometry, innerMaterial);
    scene.add(innerMesh);

    // 6. Gyroscopic Concentric Orbit Rings
    const createRing = (ringRadius: number, color: number, tiltX: number, tiltY: number) => {
      const ringGeo = new THREE.RingGeometry(ringRadius - 0.015, ringRadius + 0.015, 64);
      const ringMat = new THREE.MeshBasicMaterial({
        color,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.4,
        blending: THREE.AdditiveBlending,
      });
      const ringMesh = new THREE.Mesh(ringGeo, ringMat);
      ringMesh.rotation.x = tiltX;
      ringMesh.rotation.y = tiltY;
      return ringMesh;
    };

    const ring1 = createRing(1.85, 0x00ffff, Math.PI / 3, 0.2);
    const ring2 = createRing(2.1, 0x7928ca, -Math.PI / 4, 0.4);
    const ring3 = createRing(2.35, 0x0070f3, Math.PI / 6, -0.3);
    scene.add(ring1);
    scene.add(ring2);
    scene.add(ring3);

    // Color Targets for Dynamic State Morphing
    const stateColors = {
      idle: { core: new THREE.Color(0x00d4ff), ring: new THREE.Color(0x0070f3), pR: 0.1, pG: 0.8, pB: 1.0 },
      listening: { core: new THREE.Color(0xff007f), ring: new THREE.Color(0xaa00ff), pR: 1.0, pG: 0.1, pB: 0.6 },
      thinking: { core: new THREE.Color(0xffaa00), ring: new THREE.Color(0xff4400), pR: 1.0, pG: 0.7, pB: 0.1 },
      speaking: { core: new THREE.Color(0x00ff88), ring: new THREE.Color(0x00d4ff), pR: 0.1, pG: 1.0, pB: 0.5 },
    };

    // Mouse Interaction
    let mouseX = 0;
    let mouseY = 0;
    let targetRotationX = 0;
    let targetRotationY = 0;

    const onMouseMove = (e: MouseEvent) => {
      const rect = container.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / width) * 2 - 1;
      const y = -(((e.clientY - rect.top) / height) * 2 - 1);
      mouseX = x * 0.5;
      mouseY = y * 0.5;
    };

    container.addEventListener('mousemove', onMouseMove);

    // Animation Loop
    let clock = new THREE.Clock();
    let animationFrameId: number;

    const animate = () => {
      animationFrameId = requestAnimationFrame(animate);
      const elapsedTime = clock.getElapsedTime();
      const currentState = stateRef.current;
      const colors = stateColors[currentState] || stateColors.idle;

      // 1. Color Lerping
      coreMaterial.color.lerp(colors.core, 0.05);
      innerMaterial.color.lerp(colors.core, 0.05);
      (ring1.material as THREE.MeshBasicMaterial).color.lerp(colors.ring, 0.05);
      (ring2.material as THREE.MeshBasicMaterial).color.lerp(colors.core, 0.05);
      (ring3.material as THREE.MeshBasicMaterial).color.lerp(colors.ring, 0.05);

      // 2. Rotations based on State
      const speedMult = currentState === 'thinking' ? 2.8 : currentState === 'speaking' ? 1.6 : currentState === 'listening' ? 1.4 : 0.8;

      particleSphere.rotation.y += 0.006 * speedMult;
      particleSphere.rotation.x += 0.003 * speedMult;

      coreMesh.rotation.y -= 0.008 * speedMult;
      coreMesh.rotation.x -= 0.004 * speedMult;

      ring1.rotation.z += 0.012 * speedMult;
      ring2.rotation.z -= 0.015 * speedMult;
      ring3.rotation.z += 0.008 * speedMult;

      // Mouse Parallax Smooth Damping
      targetRotationY += (mouseX - targetRotationY) * 0.05;
      targetRotationX += (mouseY - targetRotationX) * 0.05;
      scene.rotation.y = targetRotationY;
      scene.rotation.x = -targetRotationX;

      // 3. Dynamic Waveform & Audio Reactivity Displacement
      const posAttr = particleGeometry.attributes.position as THREE.BufferAttribute;
      const colAttr = particleGeometry.attributes.color as THREE.BufferAttribute;
      const posArr = posAttr.array as Float32Array;
      const colArr = colAttr.array as Float32Array;

      const waveSpeed = currentState === 'speaking' ? 8.0 : currentState === 'listening' ? 5.0 : 2.5;
      const waveAmp = currentState === 'speaking' ? 0.22 : currentState === 'listening' ? 0.16 : 0.06;

      for (let i = 0; i < particleCount; i++) {
        const ox = originalPositions[i * 3];
        const oy = originalPositions[i * 3 + 1];
        const oz = originalPositions[i * 3 + 2];

        // Complex 3D sine noise modulation
        const wave = Math.sin(ox * 3.0 + oy * 2.0 + elapsedTime * waveSpeed) *
                     Math.cos(oz * 2.5 + elapsedTime * (waveSpeed * 0.8));

        const displacement = 1.0 + wave * waveAmp;

        posArr[i * 3] = ox * displacement;
        posArr[i * 3 + 1] = oy * displacement;
        posArr[i * 3 + 2] = oz * displacement;

        // Dynamic Color Shift
        colArr[i * 3] = THREE.MathUtils.lerp(colArr[i * 3], colors.pR + (wave * 0.1), 0.05);
        colArr[i * 3 + 1] = THREE.MathUtils.lerp(colArr[i * 3 + 1], colors.pG, 0.05);
        colArr[i * 3 + 2] = THREE.MathUtils.lerp(colArr[i * 3 + 2], colors.pB, 0.05);
      }

      posAttr.needsUpdate = true;
      colAttr.needsUpdate = true;

      // Core Pulsing
      const innerScale = 1.0 + Math.sin(elapsedTime * (waveSpeed * 1.2)) * (waveAmp * 1.5);
      innerMesh.scale.set(innerScale, innerScale, innerScale);

      renderer.render(scene, camera);
    };

    animate();

    return () => {
      cancelAnimationFrame(animationFrameId);
      container.removeEventListener('mousemove', onMouseMove);
      renderer.dispose();
      particleGeometry.dispose();
      particleMaterial.dispose();
      coreGeometry.dispose();
      coreMaterial.dispose();
      innerGeometry.dispose();
      innerMaterial.dispose();
      ring1.geometry.dispose();
      (ring1.material as THREE.Material).dispose();
      ring2.geometry.dispose();
      (ring2.material as THREE.Material).dispose();
      ring3.geometry.dispose();
      (ring3.material as THREE.Material).dispose();
    };
  }, []);

  const getStatusLabel = () => {
    switch (state) {
      case 'listening':
        return 'VOICE ACTIVE • LISTENING...';
      case 'thinking':
        return 'NEURAL PROCESSING • REASONING...';
      case 'speaking':
        return 'SYNTHESIZING • SPEAKING...';
      default:
        return 'SYSTEM ONLINE • READY';
    }
  };

  const getGlowBorder = () => {
    switch (state) {
      case 'listening':
        return 'border-rose-500/50 shadow-rose-500/20 text-rose-300';
      case 'thinking':
        return 'border-amber-500/50 shadow-amber-500/20 text-amber-300';
      case 'speaking':
        return 'border-emerald-500/50 shadow-emerald-500/20 text-emerald-300';
      default:
        return 'border-cyan-500/40 shadow-cyan-500/20 text-cyan-300';
    }
  };

  return (
    <div className="flex flex-col items-center justify-center cursor-pointer select-none group" onClick={onClick}>
      {/* 3D Canvas Container */}
      <div className="relative w-72 h-72 flex items-center justify-center">
        {/* Holographic Ambient Glow */}
        <div
          className={`absolute inset-6 rounded-full blur-3xl opacity-40 transition-all duration-700 pointer-events-none ${
            state === 'listening'
              ? 'bg-rose-600'
              : state === 'thinking'
              ? 'bg-amber-600'
              : state === 'speaking'
              ? 'bg-emerald-600'
              : 'bg-cyan-600'
          }`}
        />

        {/* WebGL Canvas */}
        <div ref={containerRef} className="relative z-10 w-[280px] h-[280px]" />
      </div>

      {/* Cyberpunk Hologram State Badge */}
      <div
        className={`mt-1 flex items-center gap-2 px-4 py-1.5 rounded-full glass-panel border text-[11px] font-mono tracking-wider transition-all duration-500 shadow-xl ${getGlowBorder()}`}
      >
        <span
          className={`w-2 h-2 rounded-full animate-pulse ${
            state === 'listening'
              ? 'bg-rose-400'
              : state === 'thinking'
              ? 'bg-amber-400'
              : state === 'speaking'
              ? 'bg-emerald-400'
              : 'bg-cyan-400'
          }`}
        />
        <span>{getStatusLabel()}</span>
      </div>
    </div>
  );
};
export default OrbVisualizer;
