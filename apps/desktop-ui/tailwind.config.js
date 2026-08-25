/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        hud: {
          bg: 'rgba(10, 15, 29, 0.85)',
          border: 'rgba(59, 130, 246, 0.25)',
          cyan: '#06b6d4',
          blue: '#3b82f6',
          purple: '#8b5cf6',
        }
      },
      animation: {
        'pulse-glow': 'pulseGlow 2.5s infinite ease-in-out',
        'spin-slow': 'spin 12s linear infinite',
      },
      keyframes: {
        pulseGlow: {
          '0%, 100%': { transform: 'scale(1)', opacity: '0.85', filter: 'drop-shadow(0 0 15px rgba(6,182,212,0.6))' },
          '50%': { transform: 'scale(1.08)', opacity: '1', filter: 'drop-shadow(0 0 25px rgba(59,130,246,0.9))' },
        }
      }
    },
  },
  plugins: [],
}
