import type { Config } from "tailwindcss";

export default {
  theme: {
    extend: {
      colors: {
        /* ── Backgrounds ───────────────────────────── */
        "bg-primary": "#0a0a14",
        "bg-secondary": "#0f0f1e",
        "bg-tertiary": "#13131f",
        "bg-glass": "rgba(13, 13, 28, 0.75)",
        "bg-glass-hover": "rgba(20, 20, 40, 0.90)",

        /* ── Surfaces ──────────────────────────────── */
        "surface": "#0f0f1e",
        "surface-light": "#13131f",
        "surface-elevated": "#181828",

        /* ── Sidebar ──────────────────────────────── */
        "sidebar-bg": "rgba(10, 10, 20, 0.92)",
        "sidebar-border": "rgba(99, 102, 241, 0.12)",

        /* ── Accent ────────────────────────────────── */
        "accent": "#6366f1",
        "accent-hover": "#818cf8",
        "accent-glow": "rgba(99, 102, 241, 0.18)",
        "accent-border": "rgba(99, 102, 241, 0.25)",

        /* ── Button gradient ──────────────────────── */
        "btn-gradient-start": "#6366f1",
        "btn-gradient-mid": "#818cf8",
        "btn-gradient-end": "#a5b4fc",

        /* ── User bubble ───────────────────────────── */
        "user-bubble": "rgba(99, 102, 241, 0.18)",
        "user-bubble-border": "rgba(99, 102, 241, 0.30)",
        "user-accent": "#a5b4fc",

        /* ── Assistant bubble ──────────────────────── */
        "assistant-bubble": "rgba(13, 13, 28, 0.96)",
        "assistant-bubble-border": "rgba(148, 163, 184, 0.14)",
        "assistant-accent": "#94a3b8",

        /* ── Graph ─────────────────────────────────── */
        "graph-accent": "#a5b4fc",
        "graph-border": "rgba(165, 180, 252, 0.15)",

        /* ── Status ────────────────────────────────── */
        "success": "#34d399",
        "warning": "#fbbf24",
        "error": "#f87171",

        /* ── Text ──────────────────────────────────── */
        "text-primary": "#f1f5f9",
        "text-secondary": "#cbd5e1",
        "text-muted": "#64748b",

        /* ── Borders ───────────────────────────────── */
        "border-base": "rgba(148, 163, 184, 0.12)",
        "border-accent": "rgba(99, 102, 241, 0.25)",
      },
      fontFamily: {
        sans: '"Inter", system-ui, -apple-system, sans-serif',
      },
      borderRadius: {
        sm: "6px",
        md: "10px",
        lg: "14px",
        xl: "18px",
        "2xl": "22px",
        "3xl": "28px",
        full: "9999px",
      },
    },
  },
  plugins: [],
} satisfies Config;
