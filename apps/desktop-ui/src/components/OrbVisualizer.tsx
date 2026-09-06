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

    let width = window.innerWidth;
    let height = window.innerHeight;

    // 1. Scene & Camera
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(48, width / height, 0.1, 1000);
    camera.position.z = 5.0;

    // 2. WebGL Renderer
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // 3. Immersive Globe Particle System (3,000 points)
    const particleCount = 3000;
    const particleGeometry = new THREE.BufferGeometry();
    const particlePositions = new Float32Array(particleCount * 3);
    const originalPositions = new Float32Array(particleCount * 3);
    const particleColors = new Float32Array(particleCount * 3);

    const radius = 1.7;
    for (let i = 0; i < particleCount; i++) {
      // Golden Spiral spherical distribution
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

      particleColors[i * 3] = 0.0;
      particleColors[i * 3 + 1] = 0.9;
      particleColors[i * 3 + 2] = 1.0;
    }

    particleGeometry.setAttribute('position', new THREE.BufferAttribute(particlePositions, 3));
    particleGeometry.setAttribute('color', new THREE.BufferAttribute(particleColors, 3));

    const particleMaterial = new THREE.PointsMaterial({
      size: 0.045,
      vertexColors: true,
      transparent: true,
      opacity: 0.92,
      blending: THREE.AdditiveBlending,
    });

    const particleSphere = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particleSphere);

    // 4. Outer Space Ambient Starfield (700 stars)
    const starCount = 700;
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(starCount * 3);
    for (let i = 0; i < starCount; i++) {
      starPos[i * 3] = (Math.random() - 0.5) * 24;
      starPos[i * 3 + 1] = (Math.random() - 0.5) * 24;
      starPos[i * 3 + 2] = (Math.random() - 0.5) * 18 - 4;
    }
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    const starMat = new THREE.PointsMaterial({
      size: 0.03,
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.4,
      blending: THREE.AdditiveBlending,
    });
    const stars = new THREE.Points(starGeo, starMat);
    scene.add(stars);

    // 5. Holographic Wireframe Grid Core
    const coreGeometry = new THREE.IcosahedronGeometry(1.2, 3);
    const coreMaterial = new THREE.MeshBasicMaterial({
      color: 0x00d4ff,
      wireframe: true,
      transparent: true,
      opacity: 0.22,
      blending: THREE.AdditiveBlending,
    });
    const coreMesh = new THREE.Mesh(coreGeometry, coreMaterial);
    scene.add(coreMesh);

    // 6. Glowing Inner Energy Core
    const innerGeometry = new THREE.SphereGeometry(0.7, 32, 32);
    const innerMaterial = new THREE.MeshBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.6,
      blending: THREE.AdditiveBlending,
    });
    const innerMesh = new THREE.Mesh(innerGeometry, innerMaterial);
    scene.add(innerMesh);

    // 7. Tactical Holographic HUD Target Rings
    const createRing = (ringRadius: number, color: number, tiltX: number, tiltY: number, opacity: number = 0.45) => {
      const ringGeo = new THREE.RingGeometry(ringRadius - 0.015, ringRadius + 0.015, 128);
      const ringMat = new THREE.MeshBasicMaterial({
        color,
        side: THREE.DoubleSide,
        transparent: true,
        opacity,
        blending: THREE.AdditiveBlending,
      });
      const ringMesh = new THREE.Mesh(ringGeo, ringMat);
      ringMesh.rotation.x = tiltX;
      ringMesh.rotation.y = tiltY;
      return ringMesh;
    };

    const ring1 = createRing(2.2, 0x00f0ff, Math.PI / 3, 0.25, 0.5);
    const ring2 = createRing(2.5, 0x9900ff, -Math.PI / 4, 0.4, 0.4);
    const ring3 = createRing(2.85, 0x0070f3, Math.PI / 6, -0.3, 0.35);
    scene.add(ring1);
    scene.add(ring2);
    scene.add(ring3);

    // State Color Palettes
    const stateColors = {
      idle: { core: new THREE.Color(0x00d4ff), ring: new THREE.Color(0x0070f3), pR: 0.0, pG: 0.88, pB: 1.0 },
      listening: { core: new THREE.Color(0xff007f), ring: new THREE.Color(0xaa00ff), pR: 1.0, pG: 0.05, pB: 0.55 },
      thinking: { core: new THREE.Color(0xffaa00), ring: new THREE.Color(0xff4400), pR: 1.0, pG: 0.72, pB: 0.05 },
      speaking: { core: new THREE.Color(0x00ff88), ring: new THREE.Color(0x00d4ff), pR: 0.0, pG: 1.0, pB: 0.55 },
    };

    // Mouse Tracking & Parallax
    let mouseX = 0;
    let mouseY = 0;
    let targetRotationX = 0;
    let targetRotationY = 0;

    const onMouseMove = (e: MouseEvent) => {
      const x = (e.clientX / window.innerWidth) * 2 - 1;
      const y = -(e.clientY / window.innerHeight) * 2 + 1;
      mouseX = x * 0.35;
      mouseY = y * 0.35;
    };

    window.addEventListener('mousemove', onMouseMove);

    // Handle Window Resize
    const onResize = () => {
      width = window.innerWidth;
      height = window.innerHeight;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
    };

    window.addEventListener('resize', onResize);

    // Animation Loop
    let clock = new THREE.Clock();
    let animationFrameId: number;

    const animate = () => {
      animationFrameId = requestAnimationFrame(animate);
      const elapsedTime = clock.getElapsedTime();
      const currentState = stateRef.current;
      const colors = stateColors[currentState] || stateColors.idle;

      // Smooth Color Transitions
      coreMaterial.color.lerp(colors.core, 0.06);
      innerMaterial.color.lerp(colors.core, 0.06);
      (ring1.material as THREE.MeshBasicMaterial).color.lerp(colors.ring, 0.06);
      (ring2.material as THREE.MeshBasicMaterial).color.lerp(colors.core, 0.06);
      (ring3.material as THREE.MeshBasicMaterial).color.lerp(colors.ring, 0.06);

      // Speed Multipliers
      const speedMult =
        currentState === 'thinking'
          ? 2.8
          : currentState === 'speaking'
          ? 1.7
          : currentState === 'listening'
          ? 1.4
          : 0.8;

      particleSphere.rotation.y += 0.004 * speedMult;
      particleSphere.rotation.x += 0.0018 * speedMult;

      stars.rotation.y -= 0.0006;

      coreMesh.rotation.y -= 0.006 * speedMult;
      coreMesh.rotation.x -= 0.0025 * speedMult;

      ring1.rotation.z += 0.012 * speedMult;
      ring2.rotation.z -= 0.014 * speedMult;
      ring3.rotation.z += 0.008 * speedMult;

      // Smooth Parallax
      targetRotationY += (mouseX - targetRotationY) * 0.05;
      targetRotationX += (mouseY - targetRotationX) * 0.05;
      scene.rotation.y = targetRotationY;
      scene.rotation.x = -targetRotationX;

      // 3D Sine Audio Reactive Displacement
      const posAttr = particleGeometry.attributes.position as THREE.BufferAttribute;
      const colAttr = particleGeometry.attributes.color as THREE.BufferAttribute;
      const posArr = posAttr.array as Float32Array;
      const colArr = colAttr.array as Float32Array;

      const waveSpeed = currentState === 'speaking' ? 8.5 : currentState === 'listening' ? 5.5 : 2.0;
      const waveAmp = currentState === 'speaking' ? 0.28 : currentState === 'listening' ? 0.20 : 0.08;

      for (let i = 0; i < particleCount; i++) {
        const ox = originalPositions[i * 3];
        const oy = originalPositions[i * 3 + 1];
        const oz = originalPositions[i * 3 + 2];

        const wave =
          Math.sin(ox * 2.8 + oy * 2.2 + elapsedTime * waveSpeed) *
          Math.cos(oz * 2.2 + elapsedTime * (waveSpeed * 0.85));

        const displacement = 1.0 + wave * waveAmp;

        posArr[i * 3] = ox * displacement;
        posArr[i * 3 + 1] = oy * displacement;
        posArr[i * 3 + 2] = oz * displacement;

        colArr[i * 3] = THREE.MathUtils.lerp(colArr[i * 3], colors.pR + wave * 0.12, 0.06);
        colArr[i * 3] = THREE.MathUtils.lerp(colArr[i * 3 + 1], colors.pG, 0.06);
        colArr[i * 3 + 2] = THREE.MathUtils.lerp(colArr[i * 3 + 2], colors.pB, 0.06);
      }

      posAttr.needsUpdate = true;
      colAttr.needsUpdate = true;

      // Core Pulsing
      const innerScale = 1.0 + Math.sin(elapsedTime * (waveSpeed * 1.15)) * (waveAmp * 1.5);
      innerMesh.scale.set(innerScale, innerScale, innerScale);

      renderer.render(scene, camera);
    };

    animate();

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('resize', onResize);
      renderer.dispose();
      particleGeometry.dispose();
      particleMaterial.dispose();
      starGeo.dispose();
      starMat.dispose();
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
        return 'border-rose-500/60 shadow-rose-500/30 text-rose-300 glass-panel-glow';
      case 'thinking':
        return 'border-amber-500/60 shadow-amber-500/30 text-amber-300 glass-panel-glow';
      case 'speaking':
        return 'border-emerald-500/60 shadow-emerald-500/30 text-emerald-300 glass-panel-glow';
      default:
        return 'border-cyan-500/40 shadow-cyan-500/20 text-cyan-300 glass-panel';
    }
  };

  return (
    <>
      {/* Full-Screen 3D WebGL Canvas Layer */}
      <div
        ref={containerRef}
        className="fixed inset-0 w-full h-full pointer-events-none z-0 overflow-hidden"
      />

      {/* Holographic Ambient Backlight */}
      <div
        className={`fixed inset-0 w-full h-full blur-[150px] opacity-25 pointer-events-none transition-all duration-1000 z-0 ${
          state === 'listening'
            ? 'bg-rose-600'
            : state === 'thinking'
            ? 'bg-amber-600'
            : state === 'speaking'
            ? 'bg-emerald-600'
            : 'bg-cyan-600'
        }`}
      />

      {/* Clickable Holographic State Badge with Animated Equalizer Bars */}
      <div
        onClick={onClick}
        className={`cursor-pointer z-10 flex items-center gap-3 px-6 py-2.5 rounded-full border text-xs font-mono tracking-wider transition-all duration-500 shadow-2xl hover:scale-105 ${getGlowBorder()}`}
      >
        <span
          className={`w-2.5 h-2.5 rounded-full animate-pulse ${
            state === 'listening'
              ? 'bg-rose-400'
              : state === 'thinking'
              ? 'bg-amber-400'
              : state === 'speaking'
              ? 'bg-emerald-400'
              : 'bg-cyan-400'
          }`}
        />

        {/* Mini Audio Equalizer Visualizer */}
        <div className="flex items-center gap-0.5 h-4">
          <span className={`w-0.5 rounded-full bg-current ${state !== 'idle' ? 'audio-bar' : 'h-1'}`} />
          <span className={`w-0.5 rounded-full bg-current ${state !== 'idle' ? 'audio-bar' : 'h-2'}`} />
          <span className={`w-0.5 rounded-full bg-current ${state !== 'idle' ? 'audio-bar' : 'h-3'}`} />
          <span className={`w-0.5 rounded-full bg-current ${state !== 'idle' ? 'audio-bar' : 'h-2'}`} />
          <span className={`w-0.5 rounded-full bg-current ${state !== 'idle' ? 'audio-bar' : 'h-1'}`} />
        </div>

        <span className="font-semibold">{getStatusLabel()}</span>
      </div>
    </>
  );
};
export default OrbVisualizer;
