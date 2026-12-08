/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        kisan: {
          50: '#f2fbf3',
          100: '#e0f5e3',
          200: '#c2ebc8',
          300: '#92da9f',
          400: '#5ac16e',
          500: '#33a44a',
          600: '#238438',
          700: '#1d692f',
          800: '#1a5428',
          900: '#164522',
        },
        haldi: {
          50: '#fefce8',
          100: '#fef9c3',
          200: '#fef08a',
          300: '#fde047',
          400: '#facc15',
          500: '#eab308',
          600: '#ca8a04',
        },
        soil: {
          50: '#faf7f2',
          100: '#f2ebe0',
          200: '#e3d5c0',
          600: '#85603f',
          800: '#5a3f28',
        }
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', '"Noto Sans Devanagari"', '"Noto Sans Telugu"', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
