/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        bgDark: "#050816",
        bgLight: "#f9fafb",
        accent: "#6366f1",
      },
      boxShadow: {
        soft: "0 18px 45px rgba(15, 23, 42, 0.35)",
      },
      borderRadius: {
        "2xl": "1.5rem",
      },
    },
  },
  plugins: [],
};

