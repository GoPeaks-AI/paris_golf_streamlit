# Paris Chen — Golf Game Analysis Dashboard

Interactive Streamlit dashboard mirroring the standing five-section Arccos report
(Summary with D1 benchmarks · Driving · Approach · Short Game · Putting), plus a
club-distance explorer and shot-level miss plots.

**Data:** 6 Arccos rounds, Aug 16 – Oct 18, 2026 (81 holes), verified against the
October 2026 edition (v14) of the report. Benchmarks (scratch / mid-D1) are labeled
as benchmarks everywhere — never shown as Paris's stats. No credentials, email
addresses, home address, or birthdate are in this repo.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run paris_golf_stats.py
```

Then open http://localhost:8501.

## Deploy to Streamlit Community Cloud

This package replaces the contents of the existing public repository
`GoPeaks-AI/paris_golf_stats_dashboard` (default branch `main`). The entry file
keeps the name `paris_golf_stats.py`, so an existing Streamlit Cloud app
pointing at that file keeps working after the push — no entry-point change
needed. The old `paris_golf_data_subset.py` and `viz.py` are superseded by
`data/*.csv` and can be removed in the same commit; keep the existing
`LICENSE`.

**Public by design:** the repository and app are intentionally public per the
owner. Personal contact details, home address, and birthdate are deliberately
excluded from the app and data. This app needs **no secrets** — never commit
credentials of any kind; `.gitignore` already excludes
`.streamlit/secrets.toml`.

1. Push this folder's contents to `main` in
   `GoPeaks-AI/paris_golf_stats_dashboard` (`paris_golf_stats.py`,
   `requirements.txt`, `.streamlit/config.toml`, `data/*.csv`, this README),
   removing the superseded files above.
2. If the Streamlit Cloud app already exists and points at
   `paris_golf_stats.py`, it redeploys automatically on push — nothing else
   to do.
3. If creating it fresh: go to https://share.streamlit.io, sign in, connect
   GitHub (you must have admin rights on the repo), click **Create app**,
   choose the repository, branch `main`, main file `paris_golf_stats.py`,
   Python 3.12 in Advanced settings, Secrets left empty, then **Deploy**.
4. Free-tier notes: apps sleep after ~12 hours without a visitor (one click
   wakes them); no custom domain (`<name>.streamlit.app`).

## Updating the data

New rounds are added by appending a row to `data/rounds.csv` (and refreshing
`data/club_distances.csv` / `data/shot_misses_rounds1_5.csv` when new Arccos
pulls land), then pushing. Category cuts labeled "rounds 1–5" in the app are
Arccos aggregates hardcoded from the v14 report; update them in
`paris_golf_stats.py` when a new report edition recomputes them. Never estimate a
metric Arccos does not report — omit it instead.

## Known data limits / omitted metrics

- Shot-level miss plots cover rounds 1–5 only (23 tee misses, 24 approach
  misses, measured hole-by-hole). Round 6 (Oct 18) shot-level measurements were
  pending the next Arccos pull in the source report and are **not estimated**.
- SG-by-cut charts (hole shape, approach distance/terrain, up-and-down) are
  Arccos 5-round aggregates; no round-6 cut was published.
- Per-round driving distance/accuracy exists for only 5 of 6 rounds (Rocky
  River Oct 4 never published one), so that scatter is omitted rather than
  shown with a gap filled in.
- True map-view shot plots need per-shot coordinates exported from Arccos; the
  email report's map dots are representative positions matched to measured
  percentages, not GPS traces, so the dashboard shows a labeled placeholder
  explaining this instead of fake locations.
- 3 wood and 6 iron have smart distance only in Arccos (no Low/High band);
  6-iron longest (113) disagrees with its smart distance (145) in Arccos
  itself — both shown as displayed.
- Mid-D1 benchmarks are approximate external proxies, not exact NCAA statistics.
