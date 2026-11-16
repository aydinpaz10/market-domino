# Frontend: why Next.js, and how it fits the project

## Could Streamlit deliver this experience?

Not realistically. Streamlit was the right tool for the research phase (fast iteration on data and statistics), and it is kept for that. For a product experience it hit hard limits:

| Need | Streamlit | Next.js + React |
|---|---|---|
| A company-centered graph you can hover, drag and click, with a synced evidence panel | Only through embedded iframes with no two-way state; every click reruns the whole script | Native SVG/canvas components with shared state, no page reloads |
| Branded design system, typography, motion | Theme colors and CSS overrides on top of Streamlit's widgets | Full control of layout, type, spacing and animation |
| A real homepage with typeahead search, shareable URLs per company (`/company/WMT`) | Single-page app; no per-company URLs or SEO | One static page per company, instant client-side navigation |
| Speed | Python server round trip per interaction; cold starts on free hosts | Pre-built static files served from a CDN; interaction is local |
| Hosting | Needs a running Python server | Static files: any free static host works, no server to keep alive |
| Mobile | Wide tables and sidebars degrade | Responsive layouts designed per breakpoint |

## What was built

- `web/`: a Next.js 16 / React 19 / TypeScript app, exported as static HTML (`output: "export"`), styled with Tailwind v4 design tokens and Geist fonts. The graph is custom SVG driven by `d3-force` (no heavy graph framework), so the encoding is exact: distance from the center is the share of revenue, node size is the share, dashed ring means XBRL-only evidence, color is industry.
- `exposure_pilot/scripts/16_export_web_data.py`: turns the verified CSV, the lower-confidence candidates and the event-study aggregates into static JSON in `web/public/data/`. No server or database at runtime.
- `web/scripts/check-data.mjs`: integrity tests on that JSON (see QA below).

## What was preserved

- All research code, datasets, reviews and reports are untouched (`exposure_pilot/`, `scripts/`, `data/`, `docs/`).
- The original Streamlit app (`app.py`, `views/`) still runs and is now the **research lab**: it keeps the per-event event-study explorer. The new site shows only aggregate event-study results (see licensing note in `DEPLOYMENT.md`).

## Product structure

| Old (research) name | Product feature |
|---|---|
| Company network | **Dependency explorer** (home search and `/company/<ticker>`) |
| Concentration screener | **Screener** (suppliers by concentration, or most depended-on customers) |
| Revenue at risk | **Shock simulator** |
| Lower-confidence candidates | **Unverified leads** (separate page, never feeds other features) |
| Event study | **Spillover study** |
| Coverage and limits | **Method** (confidence tiers, accuracy, limits) |

## Honesty constraints built into the UI

- Verified and unverified data live in different JSON files and on different pages; a test asserts no lead duplicates a verified pair.
- Every relationship carries its SEC filing link; text-confirmed points show the excerpt with the percentage highlighted, and a test asserts each such excerpt actually contains the figure.
- Coverage is described as partial in the hero, footer, explorer footnote, search "not covered" state and the Method page, without a wall of disclaimers.
- No page predicts stock prices; the shock simulator is labeled first-order arithmetic.
