import type { Config } from "tailwindcss";

const config: Config = {
    content: [
        "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
        "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
        "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
    ],
    darkMode: "class",
    theme: {
        extend: {
            colors: {
                brand: {
                    50: "#eef2ff",
                    100: "#e0e7ff",
                    200: "#c7d2fe",
                    300: "#a5b4fc",
                    400: "#818cf8",
                    500: "#6366f1",
                    600: "#4f46e5",
                    700: "#4338ca",
                    800: "#3730a3",
                    900: "#312e81",
                    950: "#1e1b4b",
                },
                surface: {
                    900: "#0b0f1a",
                    800: "#111827",
                    700: "#1a2234",
                    600: "#1f2a3d",
                    500: "#253047",
                },
                buy: { DEFAULT: "#10b981", light: "#d1fae5" },
                sell: { DEFAULT: "#ef4444", light: "#fee2e2" },
                neutral: { DEFAULT: "#f59e0b", light: "#fef3c7" },
            },
            fontFamily: {
                sans: ["Inter", "system-ui", "sans-serif"],
                mono: ["JetBrains Mono", "monospace"],
            },
            animation: {
                "fade-in": "fadeIn 0.3s ease-out",
                "slide-in": "slideIn 0.25s ease-out",
                pulse2: "pulse2 2s cubic-bezier(0.4,0,0.6,1) infinite",
            },
            keyframes: {
                fadeIn: { from: { opacity: "0" }, to: { opacity: "1" } },
                slideIn: { from: { transform: "translateY(8px)", opacity: "0" }, to: { transform: "translateY(0)", opacity: "1" } },
                pulse2: { "0%,100%": { opacity: "1" }, "50%": { opacity: "0.4" } },
            },
        },
    },
    plugins: [],
};

export default config;
