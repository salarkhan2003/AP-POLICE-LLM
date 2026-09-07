import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        cyber: {
          50: "#e0fff0",
          100: "#b3ffd9",
          200: "#80ffc2",
          300: "#4dffab",
          400: "#1aff94",
          500: "#00e67d",
          600: "#00b361",
          700: "#008046",
          800: "#004d2b",
          900: "#001a0f",
        },
        neon: {
          green: "#00ff88",
          cyan: "#00f0ff",
          blue: "#0066ff",
          purple: "#9d00ff",
          pink: "#ff0080",
          red: "#ff0033",
          orange: "#ff6600",
          yellow: "#ffcc00",
        },
        dark: {
          50: "#1a1f2e",
          100: "#151922",
          200: "#11151c",
          300: "#0d1016",
          400: "#0a0d11",
          500: "#080a0e",
          600: "#06080b",
          700: "#040507",
          800: "#020304",
          900: "#000000",
        },
        terminal: {
          bg: "#0a0e14",
          border: "#1a2332",
          highlight: "#1a2a3a",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
        sans: ["Inter", "sans-serif"],
        telugu: ["Noto Sans Telugu", "sans-serif"],
      },
      boxShadow: {
        "neon-green": "0 0 5px rgba(0, 255, 136, 0.3), 0 0 10px rgba(0, 255, 136, 0.2), 0 0 20px rgba(0, 255, 136, 0.1)",
        "neon-cyan": "0 0 5px rgba(0, 240, 255, 0.3), 0 0 10px rgba(0, 240, 255, 0.2), 0 0 20px rgba(0, 240, 255, 0.1)",
        "neon-blue": "0 0 5px rgba(0, 102, 255, 0.3), 0 0 10px rgba(0, 102, 255, 0.2), 0 0 20px rgba(0, 102, 255, 0.1)",
        "neon-purple": "0 0 5px rgba(157, 0, 255, 0.3), 0 0 10px rgba(157, 0, 255, 0.2), 0 0 20px rgba(157, 0, 255, 0.1)",
        "cyber-glow": "0 0 15px rgba(0, 255, 136, 0.15), 0 0 30px rgba(0, 255, 136, 0.1)",
        "card-hover": "0 8px 32px rgba(0, 255, 136, 0.12), 0 2px 8px rgba(0, 0, 0, 0.5)",
      },
      backgroundImage: {
        "cyber-grid": "linear-gradient(rgba(0, 255, 136, 0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 136, 0.03) 1px, transparent 1px)",
        "cyber-gradient": "linear-gradient(135deg, #0a0e14 0%, #0d1a2a 50%, #0a0e14 100%)",
        "terminal-gradient": "linear-gradient(180deg, #0a0e14 0%, #111922 100%)",
      },
      backgroundSize: {
        "cyber-grid": "40px 40px",
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "glow": "glow 2s ease-in-out infinite alternate",
        "scan": "scan 3s linear infinite",
        "flicker": "flicker 0.15s infinite",
        "text-shimmer": "textShimmer 2s linear infinite",
        "border-flow": "borderFlow 3s linear infinite",
        "fade-in": "fadeIn 0.5s ease-out",
        "slide-up": "slideUp 0.3s ease-out",
      },
      keyframes: {
        glow: {
          "0%": { opacity: "0.5" },
          "100%": { opacity: "1" },
        },
        scan: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100%)" },
        },
        flicker: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.8" },
        },
        textShimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        borderFlow: {
          "0%": { backgroundPosition: "0% 50%" },
          "50%": { backgroundPosition: "100% 50%" },
          "100%": { backgroundPosition: "0% 50%" },
        },
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        slideUp: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
