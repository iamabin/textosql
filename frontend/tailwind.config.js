/** @type {import('tailwindcss').Config} */
/*This file indicates which files
Tailwind should scan, as well as
the theme configurations to use.*/
export default {

  content: ['./index.html', './src/**/*.{ts,tsx}'],  // go to these web file and find where you have used css and generate them
  theme: {
    extend: {},
  },
  plugins: [],
}

