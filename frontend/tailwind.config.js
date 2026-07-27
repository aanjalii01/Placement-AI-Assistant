/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#12141C",       // near-black surface / primary text
        paper: "#EDF1F5",     // cool light background
        slate: "#4B5468",     // secondary text
        mist: "#CBD3E1",      // borders / dividers
        emerald: {
          DEFAULT: "#1F9D6E",
          dark: "#187D58",
        },
        indigo: {
          DEFAULT: "#4F5DFF",
          dark: "#3B47D6",
        },
        amber: {
          DEFAULT: "#E8A33D",
          dark: "#C9861F",
        },
        success: "#2FBF71",
        danger: "#E5484D",
      },
      fontFamily: {
        display: ["Manrope", "sans-serif"],
        body: ["Inter", "sans-serif"],
        mono: ["IBM Plex Mono", "monospace"],
      },
    },
  },
  plugins: [],
};
