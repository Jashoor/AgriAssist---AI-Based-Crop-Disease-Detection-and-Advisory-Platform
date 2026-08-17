/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Playfair Display'", "Georgia", "serif"],
        body: ["'DM Sans'", "system-ui", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      colors: {
        forest: {
          50: "#f0fdf4",
          100: "#dcfce7",
          200: "#bbf7d0",
          300: "#86efac",
          400: "#4ade80",
          500: "#22c55e",
          600: "#16a34a",
          700: "#15803d",
          800: "#166534",
          900: "#14532d",
          950: "#052e16",
        },
        earth: {
          50: "#fdf8f0",
          100: "#fbefd8",
          200: "#f6ddb0",
          300: "#efc47e",
          400: "#e6a54b",
          500: "#de8b28",
          600: "#cf731e",
          700: "#ac5a1a",
          800: "#89471c",
          900: "#6f3b1a",
        },
        leaf: {
          light: "#d9f99d",
          mid: "#84cc16",
          dark: "#365314",
        },
      },
      backgroundImage: {
        "leaf-pattern": "radial-gradient(circle at 20% 50%, rgba(34,197,94,0.08) 0%, transparent 60%), radial-gradient(circle at 80% 20%, rgba(132,204,22,0.06) 0%, transparent 50%)",
      },
      boxShadow: {
        card: "0 2px 20px rgba(0,0,0,0.08), 0 1px 4px rgba(0,0,0,0.06)",
        glow: "0 0 30px rgba(34,197,94,0.15)",
      },
      animation: {
        "fade-up": "fadeUp 0.5s ease forwards",
        "pulse-slow": "pulse 3s ease-in-out infinite",
        shimmer: "shimmer 2s infinite",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
      },
    },
  },
  plugins: [],
};
