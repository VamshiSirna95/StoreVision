# KMFStoreVision — Claude Code Rules

## Project Structure
- Monorepo: `/frontend` (React+Vite+TS+Tailwind) + `/backend` (Python FastAPI+SQLite)
- Frontend runs on port 5173, backend on port 8000
- Backend proxied through Vite dev server at `/api`

## Git Rules
- ONLY push to `main` branch
- Push command: `git add -A && git commit -m "..." && git branch -M main && git push origin main --force`
- NEVER create feature branches
- Push after EVERY phase

## Frontend Rules
- TypeScript strict mode — run `npx tsc --noEmit` before every push
- All colors via CSS custom properties from `src/index.css` — NEVER hardcode hex values
- Font families: `var(--font-display)` for headings/metrics, `var(--font-body)` for body, `var(--font-mono)` for codes/timestamps
- Theme toggle via `data-theme` attribute on `<html>` element
- Use Tailwind utilities WHERE POSSIBLE. Use inline `style` with CSS vars for theme-aware colors that Tailwind can't express
- Indian number formatting: ₹18,42,300 not ₹1,842,300
- Canvas art: HTML5 Canvas API for animated module card headers

## Backend Rules
- Python 3.x + FastAPI + aiosqlite
- Database file: `backend/storevision.db`
- All IDs are UUIDs (TEXT type in SQLite)
- Dates stored as ISO 8601 strings

## Design System
- Dark theme is DEFAULT
- Background scale: base #0B0B0D → surface #101012 → elevated #151517 → card #1A1A1D → input #1F1F22
- 8 accent colors with semantic meaning: blue=counts, green=success, amber=money/compliance, red=alerts/absent, purple=compliance, teal=secondary, pink=HR, cyan=info
- Plus Jakarta Sans 700/800/900 for headings and metrics ONLY
- DM Sans 400/500/600/700 for body text and labels
- JetBrains Mono for timestamps and codes
- Cards: 12-14px border-radius, card-shadow with 1px ring, hover translateY(-3px)
- Tags: dim background + solid text color, never outline-only
