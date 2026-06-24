import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./features/**/*.{ts,tsx}",
    "./shared/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Aldrich", "sans-serif"],
      },
      colors: {
        navy: {
          950: "#172554",
        },
        tech: {
          blue: "#4E68B7",
        },
      },
      keyframes: {
        spinY: {
          "0%": { transform: "rotateY(0deg)" },
          "100%": { transform: "rotateY(360deg)" },
        },
      },
      animation: {
        spinY: "spinY 3s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
