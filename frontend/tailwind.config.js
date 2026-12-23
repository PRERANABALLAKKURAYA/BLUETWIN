export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: { extend: {
    colors: { abyss: "#020b17", midnight: "#06192e", ocean: "#0b4f7c", cyan: { DEFAULT: "#4fd8ee" }, teal: { DEFAULT: "#1fb5a6" }, amber: { DEFAULT: "#e7c45b" } },
    fontFamily: { serif: ["Fraunces", "Georgia", "serif"], sans: ["Manrope", "system-ui", "sans-serif"] },
  } },
  plugins: [],
};
