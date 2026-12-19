# Paris Chen — Golf Game Analysis Dashboard

Interactive Streamlit dashboard mirroring the standing five-section Arccos report.
Six tabs: 1 Summary (D1 benchmarks) · 2 Driving · 3 Approach · 4 Short Game ·
5 Putting · Club Distances. Shot-level visuals live inside their tabs: the
driving course map in Driving, the approach green map and SG scatter in Approach.

**Data (re-extracted Dec 18, 2026):** all 6 Arccos rounds shot-by-shot —
99 holes, 411 shots (Driving 79 · Approach 114 · Short 33, Player page shows
32 · Recovery 2 · Putting 183), plus **exact hole-by-hole View/Edit reads**
for hole shape, tee-shot ending side/lateral, and final-approach direction
vs pin (98 holes). Per-hole shape/side/lateral/direction in the CSVs are
those exact reads. This replaces the
old 23-tee-shot / 24-approach subset from the October report. Corrections vs
the old dashboard: fairways 62% → **63.3% (50/79)**, miss left 17.7% (14),
miss right 19.0% (15), avg drive **192 yd** (median 194), GIR **69.7%
(69/99)**, proximity **30 ft on GIR / 41 ft overall** (was 23/38), approach
SG by band <100 +0.6 / 100–150 +0.6 / 150–200 −0.9 / 200+ −0.2 per round.
Benchmarks are labeled as benchmarks everywhere — never Paris's stats. No
credentials, email addresses, home address, or birthdate are in this repo.

**Driving tab:** course-map dispersion, all **79 tee shots** as dots
(y = actual distance, x = signed lateral estimate, green/purple/red =
fairway/miss left/miss right; hover hole/club/distance/lie/SG). Overall
percentages regardless of shape sit above the map (Arccos aggregate
63.3/17.7/19.0). Shape selector Overall / Straight / Dogleg left / Dogleg
right filters true subsets — **Straight 50 + Dogleg left 15 + Dogleg right
14 = 79** — and tiles (shots, fairway %, miss L/R, avg distance, SG/shot)
recompute per subset. A per-shape stats table sits above the selector:
Straight 68.0% fairways / −0.04 SG per shot, Dogleg left 66.7% / −0.06,
Dogleg right 42.9% / −0.17 (the leak). Lateral yards are **estimated from
Arccos hole-map scale** (Arccos displays no lateral number; `lateral_source`
column says so, with fairway side-of-center noted); distance, outcome, and
shape are exact hole-view reads. Map dot sides read 50/15/14 vs the Arccos
aggregate 50/14/15 — Rocky River Sep 27 H13 reads left (30 yd) on the hole
map against the round L/R summary; headline percentages keep the Arccos
aggregate. Low-confidence reads (Monroe H3, Colonial H13 — lateral read
0–10 yd, plotted at 5 — Rocky River Oct 4 H3, Greensboro H3/H15) and slight
bends (Quail H1, Colonial H1, Rocky H11) are flagged in the `confidence`
column of `data/driving_shots.csv`.

**Approach tab:** green-map radial visual, all **114 approach shots**,
distance-band selector (<100 / 100–150 / 150–200 / 200+ yd) with subsets
summing to 114 and tiles recomputing. Filled dots are the **98 final
approaches** (one per hole except Rocky River Sep 27 H17, which had none):
radius = proximity to pin — **measured** from first-putt feet when on the
green (67), **estimated** from next-shot distance when the green was missed
(31). **Dot angle is the exact hole-view direction vs pin** (`pin_direction`
column: short 47 · short-right 18 · short-left 15 · long-right 8 ·
long-left 6 · long 4; short below, long above, combos diagonal, small
deterministic jitter within each sector so dots separate). Open dots are
the 16 non-final approaches at schematic angle/radius. Compass labels are
Arccos aggregate miss counts (Short 16 · Right 8 · Left 3 · Long 2 of 99
holes, +1 unclassified; GIR 69.7%).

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

Append rounds to `data/rounds.csv` and shot rows to `data/all_shots.csv`,
`data/driving_shots.csv`, and `data/approach_shots.csv` from a fresh Arccos
pull (shot-by-shot + hole-by-hole View/Edit), refresh
`data/club_distances.csv`, then push. Keep subset math closed: shape counts
must sum to total tee shots, band counts to total approaches. Label every
estimated value as estimated in its source column.

## Known data limits / omitted metrics

- Tee-shot lateral yards are estimated from Arccos hole-map scale — Arccos
  displays no lateral number. Ending side (F/L/R), hole shape, and
  final-approach pin direction are exact hole-view reads; low-confidence
  reads are flagged per row.
- One-hole discrepancy: map dot sides total 50 fairway / 15 left / 14 right
  vs Arccos aggregate 50/14/15 (Rocky River Sep 27 H13). Headline
  percentages use the Arccos aggregate.
- Final-approach proximity on the green is measured (first-putt feet);
  missed-green proximity is a next-shot-distance proxy (estimated).
  Final-approach dot angle is the exact hole-view direction vs pin;
  non-final approaches (16) have schematic angle/radius only. Compass
  miss-direction counts are Arccos aggregates.
- Short-game count: shot-by-shot sums to 33, Arccos Player page shows 32 —
  noted, not resolved. Sep 27 approach story GIR (65%) disagrees with its
  scorecard (11/18); dashboard uses 69/99 overall.
- 3 wood and 6 iron have smart distance only in Arccos (no Low/High band);
  6-iron longest disagrees with its smart distance in Arccos itself — both
  shown as displayed.
- Mid-D1 benchmarks are approximate external proxies, not exact NCAA statistics.
