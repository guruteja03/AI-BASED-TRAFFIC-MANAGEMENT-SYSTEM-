/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        surface: "#0f172a",
        panel: "#172033",
        accent: "#2dd4bf",
        warning: "#f97316",
      },
      boxShadow: {
        soft: "0 18px 50px rgba(15, 23, 42, 0.22)",
      },
    },
  },
  plugins: [],
};
