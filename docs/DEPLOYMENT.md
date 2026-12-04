# Deployment plan and launch checklist

> **Point-in-time report (written for the first deployment-prep pass).** Figures below were correct for that phase and have been superseded. Current, reconciled numbers and definitions: [docs/STATS.md](STATS.md).


> **Update:** the product site is now the Next.js app in `web/` (a static export). The Streamlit-specific sections below describe the research lab. For the product site, any static host works: **Vercel (Hobby)**, **Cloudflare Pages**, or **Netlify** all deploy it from the private GitHub repo with root directory `web`, build command `npm run build`, output directory `out`. Recommended: **Cloudflare Pages or Vercel**, because both connect to private repos on their free plans, serve from a CDN, and never sleep. GitHub Pages is free only for public repositories on a free account. Verify current free-plan limits at launch. Because the site is static, there is no server, database or secret to protect.

*Status: the product site deploys to GitHub Pages from `main` (the repository is public).*

## Recommended free host: Streamlit Community Cloud

Why: it is built for Streamlit apps, deploys directly from a GitHub repository with no Dockerfile, reads `requirements.txt`, and is free. The app is small (about 3 MB of app data, no secrets, no live API calls) and fits comfortably.

| Option | Fit | Catch |
|---|---|---|
| **Streamlit Community Cloud (recommended)** | Zero-config; connects to a private GitHub repo; one click to redeploy on push | Sleeps after inactivity (first visit after idle is slow). Free private apps appear limited to one per account, and apps are public by default; confirm both in Streamlit's current docs before launch |
| Hugging Face Spaces | Free, supports Streamlit | A Space is its own git repo (a second copy of the code to maintain); free Spaces sleep after about 48 h idle and free-tier terms have changed before |
| Render free web service | Standard web hosting | Spins down after about 15 min idle with a 30–60 s cold start; needs a start command and Dockerfile or build settings |

Sources for the hosting comparison are third-party summaries and forum posts, so verify limits on each provider's own pricing page at launch time.

## What was prepared

- `requirements.txt` is now **app-only** (streamlit, pandas, numpy, plotly, networkx, pyvis). The research pipeline's heavier dependencies moved to `requirements-research.txt`.
- `.streamlit/config.toml` turns off usage statistics and error details, and enables XSRF protection.
- The deprecated `st.components.v1.html` call was replaced by `st.iframe`.
- A **clean-clone test** passed: a fresh clone, a fresh virtual environment with only `requirements.txt`, and all three pages ran without errors. The app does not need any gitignored file (the 983 MB filing cache and extraction files stay local).
- No secrets or personal contact details are in the repository (the SEC contact email is read from an environment variable at run time and only used by the data-collection scripts, not the app).

## Deploy steps (when you decide to launch)

1. Push `main` (already done through the last commit; push the newest one).
2. On share.streamlit.io, sign in with GitHub, authorize access to the private repo, choose `<your-github-user>/market-domino`, branch `main`, main file `app.py`.
3. In Advanced settings choose Python 3.12 or 3.13 (the app was tested on 3.14 locally; the dependency ranges allow earlier versions but only 3.14 was tested).
4. Set sharing. Public means anyone with the link can view it, so decide this deliberately.
5. Open the live URL and repeat the checks in `docs/QA_REPORT.md`.

## Remaining before launch

1. **Human audit** of about 50 reviewed rows. Both accuracy reviewers were AI models.
2. **Data licensing decision on the event study.** `app_data/events.csv` contains abnormal returns computed from Yahoo Finance prices (via yfinance). Yahoo's terms restrict redistribution, so publishing derived per-event data in a public app is a risk. Options: show only the aggregate results in the public version, or replace the source with a licensed dataset. SEC filing data is public.
3. **Choose public vs. private access** (see step 4 above) and whether to add a short "About / contact" line with your name or a project email.
4. **Decide whether to expose the lower-confidence page publicly.** It is clearly labeled, but you may prefer to keep it out of the first public release.
5. **Refresh plan.** The data is a snapshot of 10-Ks filed June 2025 to November 2026. There is no scheduled refresh; state the snapshot date in the app or add a rebuild routine.
6. **Optional polish:** a custom domain, a feedback link, and a favicon.
