# Paris Chen — Golf Game Analysis Dashboard

Interactive Streamlit dashboard mirroring the standing five-section Arccos report.
Six tabs: 1 Summary (D1 benchmarks) · 2 Driving · 3 Approach · 4 Short Game ·
5 Putting · Club Distances. Shot-level visuals live inside their tabs: the
driving course map in Driving, the approach green map and distance-vs-miss
scatter in Approach.

**Driving tab (updated Dec 18, 2026):** course-map dispersion as one Plotly
figure — tee at the bottom, top-down fairway with rough, bunkers, and yardage
gridlines (150/175/200/225), with all 23 measured tee-shot ending spots
(rounds 1–5) as dots (green = inside a 30-yd-wide fairway, red = miss; hover
for hole/club/distance/miss). A shape selector (Overall / Straight / Dogleg
left / Dogleg right, Overall default) redraws the fairway shape and shows the
Arccos aggregate shape SG (straight −0.5, dogleg left +0.1, dogleg right −0.3).
Overall driving percentages regardless of shape are shown prominently above the
map from both sources, clearly labeled: report aggregate (6 rounds: fairway
62%, miss left 19%, miss right 19%) and the plotted sample (23 shots: fairway
61% 14/23, miss left 9% 2/23, miss right 30% 7/23), with metric tiles
(fairway %, avg drive, miss side L/R, avg miss) recomputed from the CSV in
code. Dots are not yet tagged by hole shape, so shape views reframe the same
shots — captioned as such in the app.

**Approach tab (updated Dec 18, 2026):** green-map radial visual — pin at
center, rings at 10/20 yd, all 24 measured approach shots (rounds 1–5) as
dots at radius = actual miss, colored by approach-distance band
(<60 / 60–100 / 100–130 / 130+ yd) with a band selector that filters dots and
recomputes tiles (avg miss 11.0 yd overall; within 10 yd 11/24; within 15 yd
17/24; per-band avg miss 8.3 / 7.5 / 11.8 / 17.8 yd — all recomputed from the
CSV in code). Per-shot miss direction is not in the source data, so dot angle
is schematic/evenly spread and labeled as such on the chart; compass labels
show the 6-round aggregate directions (Short 18%, Right 8%, Left 3%, Long 2%,
GIR 69%).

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
- The Driving course map plots measured ending spots (distance + signed miss),
  not GPS traces, and dots carry no hole-shape tag yet — shape views reframe
  the same shots against each fairway shape (shape SG is the Arccos aggregate
  cut). True map views for other facets still need per-shot coordinates
  exported from Arccos; the email report's other map dots are representative
  positions matched to measured percentages, so the dashboard does not
  reproduce them as fake locations.
- 3 wood and 6 iron have smart distance only in Arccos (no Low/High band);
  6-iron longest (113) disagrees with its smart distance (145) in Arccos
  itself — both shown as displayed.
- Mid-D1 benchmarks are approximate external proxies, not exact NCAA statistics.
