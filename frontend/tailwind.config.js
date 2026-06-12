export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canopy: "#0f6b4a",
        leaf: "#2f9b64",
        mist: "#eef7f1",
        bark: "#27342f",
      },
      boxShadow: {
        soft: "0 12px 36px rgba(23, 64, 45, 0.10)",
      },
    },
  },
  plugins: [],
};
