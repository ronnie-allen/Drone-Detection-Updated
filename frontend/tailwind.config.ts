/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#0a0e1a',
          secondary: '#141724',
          card: '#1a1f35',
        },
        accent: {
          primary: '#00ff88',
          secondary: '#0088ff',
          danger: '#ff3366',
        },
      },
    },
  },
  plugins: [],
}
