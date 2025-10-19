/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        japanese: {
          50: '#fef7f7',
          100: '#feecec',
          200: '#fddada',
          300: '#fbb9b9',
          400: '#f68989',
          500: '#e85a5a',
          600: '#d43a3a',
          700: '#b22c2c',
          800: '#932626',
          900: '#7a2525',
        },
      },
    },
  },
  plugins: [],
}
