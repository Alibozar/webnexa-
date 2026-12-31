import type { Config } from 'tailwindcss';
const config: Config = { content: ['./app/**/*.{js,ts,jsx,tsx,mdx}','./components/**/*.{js,ts,jsx,tsx,mdx}'], theme: { extend: { colors: { ink:'#07111F', blue:'#3978F6', cyan:'#5CE1E6' }, boxShadow: { glow:'0 20px 80px rgba(57,120,246,.22)' } } }, plugins: [] };
export default config;
