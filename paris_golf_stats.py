"""Paris Chen golf game analysis dashboard.

Data: 6 Arccos rounds, Aug 16-Oct 18, 2026 (99 holes, 411 shots), re-extracted
shot-by-shot from Arccos web on Dec 18, 2026. Driving 79, Approach 114,
Short 33 (Player page shows 32 -- discrepancy noted), Recovery 2, Putting 183.
Benchmarks are labeled as benchmarks throughout -- never Paris's stats.
No credentials, emails, addresses, or birthdates are stored in this app.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"
NAVY, TEAL, GREEN, RED, GOLD, GRAY = "#0b2a4a", "#0e7c7b", "#2e7d32", "#c62828", "#c9a227", "#9e9e9e"

st.set_page_config(page_title="Paris Chen — Golf Game Analysis", page_icon="⛳", layout="wide")
st.markdown(
    f"""<style>
    .block-container {{padding-top: 1.2rem; max-width: 1100px;}}
    h1, h2, h3 {{color: {NAVY};}}
    [data-testid="stMetricValue"] {{color: {TEAL};}}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def load(name):
    return pd.read_csv(DATA / name)


rounds = load("rounds.csv")
rounds["date"] = pd.to_datetime(rounds["date"])
clubs = load("club_distances.csv")
bench = load("d1_benchmarks.csv")
driving = load("driving_shots.csv")
approach = load("approach_shots.csv")

st.title("⛳ Paris Chen — Golf Game Analysis")
st.caption(
    "Arccos data · 6 rounds · Aug 16 – Oct 18, 2026 · 99 holes · 411 shots · "
    "Strokes gained (SG) vs scratch (0 handicap) unless labeled otherwise. "
    "Mid-D1 figures are approximate external benchmarks, not Paris's stats."
)

# ---------- Round / date filter ----------
labels = [f"{d:%b %-d} — {c} ({s})" for d, c, s in zip(rounds.date, rounds.course, rounds.score)]
picked = st.multiselect("Rounds included", labels, default=labels,
                        help="Filter applies to round trends and averages. Category cuts labeled "
                             "'5 rounds' are Arccos aggregates and do not change with this filter.")
sel = rounds[[l in picked for l in labels]].copy()
if sel.empty:
    st.warning("Select at least one round.")
    st.stop()
sel["label"] = [f"{d:%b %-d} {c}" for d, c in zip(sel.date, sel.course)]

full18 = sel[sel.holes == 18]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rounds shown", len(sel), f"{int(sel.holes.sum())} holes")
c2.metric("Scoring avg (18-hole)", f"{full18.score.mean():.1f}" if len(full18) else "—",
          "mid-D1 benchmark ≈ 76" if len(full18) else None)
c3.metric("Total SG / round", f"{sel.sg_total.mean():+.1f}", "vs scratch")
c4.metric("Low round", int(full18.score.min()) if len(full18) else "—")


def trend(col, title):
    fig = px.bar(sel, x="label", y=col, title=title, text=col,
                 color=sel[col] >= 0, color_discrete_map={True: GREEN, False: RED},
                 labels={col: "Strokes gained", "label": ""})
    fig.update_traces(texttemplate="%{text:+.1f}", textposition="outside", showlegend=False)
    fig.add_hline(y=0, line_color="#333")
    fig.update_layout(height=340, margin=dict(t=50, b=10), xaxis_tickangle=-20)
    return fig


def sg_bars(cats, vals, title, note=None):
    fig = go.Figure(go.Bar(x=cats, y=vals, text=[f"{v:+.1f} SG" for v in vals],
                           textposition="outside",
                           marker_color=[GREEN if v >= 0 else RED for v in vals]))
    fig.add_hline(y=0, line_color="#333")
    fig.update_layout(title=title, yaxis_title="Strokes gained", height=340,
                      margin=dict(t=50, b=10), xaxis_tickangle=-15)
    st.plotly_chart(fig, width="stretch")
    if note:
        st.caption(note)


def paired(cats, paris, other, other_name, title, unit="%"):
    fig = go.Figure()
    fig.add_bar(name="Paris", x=cats, y=paris, marker_color=TEAL,
                text=[f"{v:g}{unit}" for v in paris], textposition="outside")
    fig.add_bar(name=other_name, x=cats, y=other, marker_color=GOLD,
                text=[f"{v:g}{unit}" for v in other], textposition="outside")
    fig.update_layout(title=title, barmode="group", height=350, margin=dict(t=50, b=10),
                      legend=dict(orientation="h", y=-0.18), xaxis_tickangle=-15)
    st.plotly_chart(fig, width="stretch")


tabs = st.tabs(["1 · Summary", "2 · Driving", "3 · Approach", "4 · Short Game",
                "5 · Putting", "Club Distances"])

# ---------- 1 Summary ----------
with tabs[0]:
    st.subheader("At / above D1 level vs biggest gaps")
    left, right = st.columns(2)
    left.success("**Strengths** — Scoring 74.8 (mid-D1 window 75–77) · GIR 69.7% (69/99, D1 ≈65%) · "
                 "Fairways 63.3% (50/79, D1 ≈60%) · Proximity 30 ft on GIR / 41 ft overall")
    right.error("**Gaps** — Avg drive 192 yds (median 194) vs ≈250 D1 · Up & down 42% vs ≈55% · "
                "150–200 yd approaches −0.9 SG/round · Driving −0.07 SG/shot")
    facets = pd.DataFrame({
        "Facet": ["Overall", "Driving", "Approach", "Short game", "Putting"],
        "SG / round (selected)": [sel.sg_total.mean(), sel.sg_driving.mean(), sel.sg_approach.mean(),
                                  sel.sg_short.mean(), sel.sg_putting.mean()],
    })
    fig = px.bar(facets, x="SG / round (selected)", y="Facet", orientation="h",
                 title="Strokes gained vs scratch — mean of selected rounds",
                 color=facets["SG / round (selected)"] >= 0,
                 color_discrete_map={True: GREEN, False: RED}, text="SG / round (selected)")
    fig.update_traces(texttemplate="%{text:+.1f}", textposition="outside", showlegend=False)
    fig.add_vline(x=0, line_color="#333")
    fig.update_layout(height=320, margin=dict(t=50, b=10), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, width="stretch")
    st.plotly_chart(trend("sg_total", "Total strokes gained by round (vs scratch)"), width="stretch")
    st.subheader("Paris vs mid-D1 benchmarks (benchmarks labeled, approximate)")
    show = bench.rename(columns={"metric": "Metric", "paris": "Paris",
                                 "mid_d1_benchmark": "Mid-D1 benchmark", "unit": "Unit",
                                 "better_when": "Better when"})
    st.dataframe(show, width="stretch", hide_index=True)
    st.info("Zero penalty strokes in 99 holes (Arccos). Category counts: Driving 79 · "
            "Approach 114 · Short 33 (Player page shows 32) · Recovery 2 · Putting 183 = 411 shots.")

# ---------- 2 Driving ----------
# All 79 tee shots (par-4/5 first shots), Arccos shot-by-shot Dec 18, 2026.
# Hole shape, ending side and lateral estimate are exact Arccos hole-by-hole
# View/Edit reads (Dec 18, 2026) stored in data/driving_shots.csv.
SHAPE_OPTIONS = ["Overall", "Straight", "Dogleg left", "Dogleg right"]


def driving_xy(d):
    """x = lateral yards (negative left). Uses measured lateral_yds if present."""
    import math
    if "lateral_yds" in d.columns and d.lateral_yds.notna().all():
        return d.lateral_yds, True
    xs = []
    counters = {}
    for _, r in d.iterrows():
        key = r.outcome
        i = counters.get(key, 0); counters[key] = i + 1
        spread = ((i * 37) % 13) - 6  # deterministic -6..+6
        if r.outcome == "Fairway":
            xs.append(spread * 1.8)
        elif r.outcome == "Miss left":
            xs.append(-24 + spread)
        else:
            xs.append(24 + spread)
    return xs, False


def course_map(tee, shape):
    fairway_paths = {
        "Overall": "M -15,128 L -15,228 Q 0,240 15,228 L 15,128 Z",
        "Straight": "M -15,128 L -15,228 Q 0,240 15,228 L 15,128 Z",
        "Unknown": "M -15,128 L -15,228 Q 0,240 15,228 L 15,128 Z",
        "Dogleg left": ("M -15,128 L -15,185 Q -16,215 -38,228 Q -46,233 -40,238 "
                        "Q -20,242 -2,222 Q 14,205 15,185 L 15,128 Z"),
        "Dogleg right": ("M -15,128 L -15,185 Q -14,205 2,222 Q 20,242 40,238 "
                         "Q 46,233 38,228 Q 16,215 15,185 L 15,128 Z"),
    }
    fig = go.Figure()
    shapes = [dict(type="rect", x0=-48, x1=48, y0=120, y1=245,
                   fillcolor="#8fbc7a", line_width=0, layer="below"),
              dict(type="path", path=fairway_paths[shape], fillcolor="#cfe6bd",
                   line=dict(color="white", width=1), layer="below"),
              dict(type="circle", x0=-42, x1=-24, y0=196, y1=212,
                   fillcolor="#e8d28a", line=dict(color="#c9a94e"), layer="below"),
              dict(type="circle", x0=24, x1=40, y0=182, y1=196,
                   fillcolor="#e8d28a", line=dict(color="#c9a94e"), layer="below")]
    for yd in (150, 175, 200, 225):
        shapes.append(dict(type="line", x0=-48, x1=48, y0=yd, y1=yd,
                           line=dict(color="white", width=1, dash="dot"), layer="below"))
    fig.update_layout(shapes=shapes)
    for yd in (150, 175, 200, 225):
        fig.add_annotation(x=-47, y=yd + 2, text=f"{yd} yd", showarrow=False,
                           font=dict(size=10, color="white"), xanchor="left")
    tee = tee.copy()
    tee["x"], measured = driving_xy(tee)
    for outcome, color in [("Fairway", "#1b7a3d"), ("Miss left", "#6a1b9a"),
                           ("Miss right", RED)]:
        d = tee[tee.outcome == outcome]
        if d.empty:
            continue
        fig.add_scatter(
            x=d.x, y=d.distance_yds, mode="markers",
            name=f"{outcome} ({len(d)})",
            marker=dict(size=10, color=color, line=dict(color="white", width=1.2)),
            customdata=d[["course", "hole", "club", "distance_yds", "result_lie", "sg"]],
            hovertemplate=("%{customdata[0]} H%{customdata[1]} · %{customdata[2]}<br>"
                           "%{customdata[3]:.0f} yd · finished %{customdata[4]} · "
                           "SG %{customdata[5]:+.2f}<extra></extra>"))
    fig.add_scatter(x=[0], y=[126], mode="markers+text", name="Tee", text=["TEE"],
                    textposition="top center", textfont=dict(size=10, color="#123524"),
                    marker=dict(size=14, color="#123524", symbol="triangle-up"),
                    hoverinfo="skip")
    sub = ("exact Arccos hole-view reads: shape, ending side and lateral estimate "
           "from hole maps; distance and outcome actual")
    fig.update_layout(
        title=(f"Driving dispersion — {shape} ({len(tee)} tee shots)<br><sub>{sub}</sub>"),
        height=640, margin=dict(t=70, b=70, l=10, r=10),
        xaxis=dict(title="Yards from fairway center (left ← → right)", range=[-48, 48],
                   zeroline=True, zerolinecolor="white", showgrid=False),
        yaxis=dict(title="Shot distance (yds)", range=[120, 245], showgrid=False),
        legend=dict(orientation="h", y=-0.09, x=0.5, xanchor="center"),
        plot_bgcolor="white", paper_bgcolor="white")
    return fig


with tabs[1]:
    tee_all = driving.copy()
    tee_all["outcome"] = [{"F": "Fairway", "L": "Miss left", "R": "Miss right"}[s]
                          for s in tee_all.end_side]
    a, b, c, d = st.columns(4)
    a.metric("Tee shots", len(tee_all), "6 rounds, par-4/5 first shots")
    b.metric("Avg drive", f"{tee_all.distance_yds.mean():.0f} yds",
             f"median {tee_all.distance_yds.median():.0f} yds")
    c.metric("Fairways hit", "63.3%", "50/79 · D1 benchmark ≈60%")
    d.metric("Driving SG / shot", f"{tee_all.sg.mean():+.2f}", "Arccos rounds SG −0.1")

    st.subheader("Course-map dispersion — where tee shots finish")
    st.markdown("**Overall driving percentages — regardless of hole shape (79 tee shots)**")
    pct = pd.DataFrame([{
        "Fairway hit": "63.3% (50/79)",
        "Miss left": "17.7% (14/79)",
        "Miss right": "19.0% (15/79)",
    }])
    st.dataframe(pct, width="stretch", hide_index=True)
    shape_counts = tee_all.hole_shape.value_counts()
    st.caption("Shape subsets sum to overall: " + " · ".join(
        f"{k} {int(shape_counts.get(k,0))}" for k in SHAPE_OPTIONS[1:]) +
        f" = {len(tee_all)}. Hole shape, ending side and lateral estimate are exact "
        "Arccos hole-by-hole View/Edit reads (Dec 18, 2026); lateral yards are estimated "
        "from hole-map scale — Arccos displays no lateral number. Headline percentages "
        "are the Arccos aggregate (50 fairway / 14 left / 15 right); exact map dot sides "
        "read 50/15/14 — Rocky River Sep 27 H13 reads left on the hole map against the "
        "round L/R summary. Low-confidence reads (Monroe H3, Colonial H13, Rocky River "
        "Oct 4 H3, Greensboro H3/H15) are flagged in data/driving_shots.csv.")
    shape_stats = pd.DataFrame([
        {"Hole shape": k, "Tee shots": len(g),
         "Fairway %": round((g.end_side == "F").mean() * 100, 1),
         "Miss L": int((g.end_side == "L").sum()), "Miss R": int((g.end_side == "R").sum()),
         "Avg distance (yd)": round(g.distance_yds.mean(), 1),
         "Avg |lateral| (yd, est.)": round(g.lateral_yds.abs().mean(), 1),
         "SG / shot": round(g.sg.mean(), 2)}
        for k, g in [("Overall", tee_all)] +
        [(k, tee_all[tee_all.hole_shape == k]) for k in SHAPE_OPTIONS[1:]]])
    st.dataframe(shape_stats, width="stretch", hide_index=True)
    st.caption("Per-shape stats from exact hole-view reads; shape subsets sum to the "
               "79-shot overall. Dogleg right is the leak: 42.9% fairways, −0.17 SG/shot.")
    shape = st.radio("Hole shape view", SHAPE_OPTIONS, horizontal=True)
    tee = tee_all if shape == "Overall" else tee_all[tee_all.hole_shape == shape]
    m1, m2, m3, m4 = st.columns(4)
    n = len(tee)
    m1.metric("Shots shown", n, f"of {len(tee_all)} tee shots")
    m2.metric("Fairway", f"{(tee.outcome=='Fairway').mean():.1%}" if n else "—",
              f"{int((tee.outcome=='Fairway').sum())} of {n}")
    m3.metric("Miss L / R", f"{int((tee.outcome=='Miss left').sum())} / "
              f"{int((tee.outcome=='Miss right').sum())}")
    m4.metric("Avg distance · SG/shot",
              f"{tee.distance_yds.mean():.0f} yd" if n else "—",
              f"SG {tee.sg.mean():+.2f}" if n else None)
    if n:
        st.plotly_chart(course_map(tee, shape), width="stretch")
    else:
        st.info("No tee shots classified in this shape yet.")
    st.plotly_chart(trend("sg_driving", "Driving strokes gained by round"), width="stretch")
    st.write("**What to improve:** distance is the story — 63.3% fairways with zero penalty "
             "strokes, but a 192-yd average drive. Add clubhead speed while protecting the "
             "fairway rate; miss split is balanced (17.7% left / 19.0% right).")

# ---------- 3 Approach ----------
APPROACH_BANDS = ["<100 yd", "100-150 yd", "150-200 yd", "200+ yd"]
APPROACH_BAND_COLORS = {"<100 yd": "#2e7d32", "100-150 yd": "#0e7c7b",
                        "150-200 yd": "#c9a227", "200+ yd": "#c62828"}
APPROACH_DIRECTION = {"Long": 2, "Right": 8, "Short": 16, "Left": 3}  # counts of 99 holes


def green_map(appr, band_filter):
    """Radial green map, all 114 approach shots.

    Final approaches (98): angle from exact Arccos hole-view pin_direction
    (short below, long above, left/right, combos diagonal; small deterministic
    jitter within each direction sector so dots separate), radius = proximity
    (measured first-putt ft on green, next-shot proxy if missed). Non-final
    approaches (16): schematic angle/radius, open markers.
    """
    import math
    shown = appr if band_filter == "All" else appr[appr.distance_band == band_filter]
    shown = shown.reset_index(drop=True)
    fig = go.Figure()
    shapes = [dict(type="rect", x0=-29, x1=29, y0=-29, y1=29,
                   fillcolor="#8fbc7a", line_width=0, layer="below"),
              dict(type="circle", x0=-18, x1=18, y0=-18, y1=18,
                   fillcolor="#cfe6bd", line=dict(color="white", width=1), layer="below")]
    for r in (10, 20):
        shapes.append(dict(type="circle", x0=-r, x1=r, y0=-r, y1=r, fillcolor="rgba(0,0,0,0)",
                           line=dict(color="white", width=1.5, dash="dot"), layer="below"))
    fig.update_layout(shapes=shapes)
    for r in (10, 20):
        fig.add_annotation(x=r * 0.72, y=r * 0.72 + 1.2, text=f"{r} yd", showarrow=False,
                           font=dict(size=10, color="#0d3b1e"))
    compass = {"Long": (0, 26.5), "Short": (0, -26.5), "Left": (-25, 0), "Right": (25, 0)}
    for label, (x, y) in compass.items():
        fig.add_annotation(x=x, y=y, showarrow=False,
                           text=f"<b>{label} {APPROACH_DIRECTION[label]}</b>",
                           font=dict(size=12, color="#0d3b1e"),
                           bgcolor="rgba(255,255,255,0.75)", borderpad=3)
    fig.add_annotation(x=0, y=-23.5, showarrow=False,
                       text="GIR 69.7% (69/99) · miss counts of 99 holes (+1 unclassified)",
                       font=dict(size=11, color="#0d3b1e"),
                       bgcolor="rgba(255,255,255,0.75)", borderpad=3)
    for band in APPROACH_BANDS:
        d = shown[shown.distance_band == band]
        if d.empty:
            continue
        angles, radii = [], []
        sector = {"short": -90, "long": 90, "left": 180, "right": 0,
                  "short-left": -135, "short-right": -45,
                  "long-left": 135, "long-right": 45}
        seen = {}
        for i, (_, r) in enumerate(d.iterrows()):
            direction = r.get("pin_direction")
            if isinstance(direction, str) and direction in sector:
                k = seen.get(direction, 0); seen[direction] = k + 1
                jitter = ((k * 37) % 25) - 12  # deterministic ±12° within sector
                angles.append(math.radians(sector[direction] + jitter))
            else:  # non-final approach: schematic angle
                angles.append(math.radians((i * 137.508) % 360))
            if pd.notna(r.get("proximity_yds")):
                radii.append(min(float(r.proximity_yds), 27.0))
            else:  # non-final approach: schematic radius, open marker
                radii.append(22 + ((i * 29) % 5))
        fig.add_scatter(
            x=[rr * math.cos(t) for rr, t in zip(radii, angles)],
            y=[rr * math.sin(t) for rr, t in zip(radii, angles)],
            mode="markers", name=f"{band} (n={len(d)})",
            marker=dict(size=9, color=APPROACH_BAND_COLORS[band],
                        symbol=["circle" if f else "circle-open" for f in d.is_final_approach],
                        line=dict(color=APPROACH_BAND_COLORS[band], width=1.6)),
            customdata=d[["course", "hole", "club", "distance_yds", "result_lie", "sg",
                          "proximity_yds", "proximity_source", "pin_direction"]],
            hovertemplate=("%{customdata[0]} H%{customdata[1]} · %{customdata[2]}<br>"
                           "Approach %{customdata[3]:.0f} yd · finished %{customdata[4]} · "
                           "SG %{customdata[5]:+.2f}<br>Proximity %{customdata[6]} yd "
                           "(%{customdata[7]})<br>Direction vs pin: "
                           "%{customdata[8]}<extra></extra>"))
    fig.add_scatter(x=[0], y=[0], mode="markers", name="Pin",
                    marker=dict(size=13, color="#c62828", symbol="star",
                                line=dict(color="white", width=1.5)), hoverinfo="skip")
    fig.update_layout(
        title=(f"Approach finishing spots vs pin — {band_filter} ({len(shown)} shots)<br>"
               "<sub>Filled = final approach (98): angle = exact hole-view direction vs "
               "pin (short below, long above), radius = proximity — measured first-putt "
               "ft on green, next-shot proxy if missed. Open = non-final approach (16), "
               "schematic. Compass counts are Arccos aggregates</sub>"),
        height=620, margin=dict(t=80, b=70, l=10, r=10),
        xaxis=dict(range=[-29, 29], showgrid=False, zeroline=False, showticklabels=False,
                   title="← left · right → (compass = aggregate miss counts)"),
        yaxis=dict(range=[-29, 29], showgrid=False, zeroline=False, showticklabels=False,
                   title="short ↓ · ↑ long (compass = aggregate miss counts)",
                   scaleanchor="x", scaleratio=1),
        legend=dict(orientation="h", y=-0.09, x=0.5, xanchor="center"),
        plot_bgcolor="white", paper_bgcolor="white")
    return fig


with tabs[2]:
    appr_all = approach.copy()
    a, b, c, d = st.columns(4)
    a.metric("Approach shots", len(appr_all), "incl. 20 par-3 tee shots")
    b.metric("Greens in regulation", "69.7%", "69/99 · D1 ≈65%")
    c.metric("Proximity", "30 ft GIR", "41 ft all approaches")
    d.metric("Approach SG / shot", f"{appr_all.sg.mean():+.2f}", "Arccos ≈0.0/round")
    st.subheader("Green map — approach shots by distance band")
    band_counts = appr_all.distance_band.value_counts()
    st.caption("Band subsets sum to overall: " + " · ".join(
        f"{k} {int(band_counts.get(k,0))}" for k in APPROACH_BANDS) +
        f" = {len(appr_all)} approach shots.")
    band_filter = st.radio("Approach distance band", ["All"] + APPROACH_BANDS, horizontal=True)
    shown = appr_all if band_filter == "All" else appr_all[appr_all.distance_band == band_filter]
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Shots shown", len(shown), f"of {len(appr_all)} approach shots")
    t2.metric("Finished on green", f"{(shown.result_lie=='Green').mean():.1%}",
              f"{int((shown.result_lie=='Green').sum())} of {len(shown)}")
    t3.metric("Avg shot distance", f"{shown.distance_yds.mean():.0f} yd")
    t4.metric("SG / shot", f"{shown.sg.mean():+.2f}")
    band_summary = pd.DataFrame([
        {"Approach distance": band, "Shots": int((appr_all.distance_band == band).sum()),
         "Finished on green %": round(
             (appr_all.loc[appr_all.distance_band == band, "result_lie"] == "Green").mean() * 100, 1),
         "SG / shot": round(appr_all.loc[appr_all.distance_band == band, "sg"].mean(), 2),
         "Arccos SG / round": {"<100 yd": 0.6, "100-150 yd": 0.6,
                               "150-200 yd": -0.9, "200+ yd": -0.2}[band]}
        for band in APPROACH_BANDS])
    st.dataframe(band_summary, width="stretch", hide_index=True)
    st.plotly_chart(green_map(appr_all, band_filter), width="stretch")
    fig = px.scatter(appr_all, x="distance_yds", y="sg", color="result_lie",
                     hover_data=["course", "hole", "club"],
                     title="All 114 approach shots — SG vs shot distance",
                     labels={"distance_yds": "Shot distance (yds)", "sg": "Strokes gained",
                             "result_lie": "Finished"})
    fig.update_traces(marker=dict(size=9))
    fig.add_hline(y=0, line_color="#333")
    fig.update_layout(height=380, margin=dict(t=50, b=10),
                      legend=dict(orientation="h", y=-0.18))
    st.plotly_chart(fig, width="stretch")
    st.plotly_chart(trend("sg_approach", "Approach strokes gained by round"), width="stretch")
    sg_bars(["<100 yds", "100–150 yds", "150–200 yds", "200+ yds"], [0.6, 0.6, -0.9, -0.2],
            "Approach SG by distance (Arccos aggregate, per round)")
    st.write("**What to improve:** 150–200 yd approaches (−0.9 SG/round, 24 shots in Arccos "
             "focus cut) and short misses (16 of 99 holes) — club up and favor the fat side "
             "of pins. Inside 150 yds she gains strokes.")

# ---------- 4 Short game ----------
with tabs[3]:
    a, b, c, d = st.columns(4)
    a.metric("Up & down 0–25 yds", "42%", "scratch benchmark 57%")
    b.metric("Up & down 25–50 yds", "9%", "scratch benchmark 35%")
    c.metric("Sand up & down", "0%", "scratch benchmark 39%")
    d.metric("Short-game SG", "0.0 / rd", "vs scratch, 6-round mean")
    st.plotly_chart(trend("sg_short", "Short-game strokes gained by round"), width="stretch")
    paired(["0–25 yds", "25–50 yds", "Sand 0–25 yds"], [42, 9, 0], [57, 35, 39],
           "Scratch benchmark", "Up-and-down conversion % (Arccos aggregate, rounds 1–5; "
           "Oct 18 round converted 2 of 6)")
    st.write("**What to improve:** fastest SG win in the bag — proximity already matches scratch, so "
             "it's technique reps (low-point control, landing-spot discipline). Sand is the "
             "emergency. Target: 42% → 50%+ from 0–25 yds.")

# ---------- 5 Putting ----------
with tabs[4]:
    a, b, c, d = st.columns(4)
    a.metric("Putts / hole", "1.85", "183 putts / 99 holes")
    b.metric("Putts / GIR", "1.9")
    c.metric("3-putts", "2 total", "0.4 per 18 holes")
    d.metric("SG 0–10 ft", "−0.5", "lag putting +0.5 SG (25–50 ft)")
    st.plotly_chart(trend("sg_putting", "Putting strokes gained by round"), width="stretch")
    sg_bars(["0–10 ft", "10–25 ft", "25–50 ft", "50+ ft"], [-0.5, 0.1, 0.5, 0.0],
            "Putting SG by first-putt distance (6-round mean)")
    paired(["1-putts", "2-putts", "3-putts+"], [3.1, 14.5, 0.4], [2.5, 11.5, 0.4],
           "Scratch benchmark", "Putts per 18 holes by outcome (exact counts: 17 / 80 / 2 over 99 holes)",
           unit="")
    st.write("**What to improve:** protect the strong lag putting; attack 3-putt avoidance and "
             "short putts inside 10 ft (−0.5 SG).")

# ---------- Club distances ----------
with tabs[5]:
    st.subheader("Club-distance explorer (Arccos Club Analysis, Oct 18, 2026 pull)")
    chosen = st.multiselect("Clubs", clubs.club.tolist(), default=clubs.club.tolist())
    cdf = clubs[clubs.club.isin(chosen)]
    fig = go.Figure()
    fig.add_bar(name="Smart distance", x=cdf.club, y=cdf.smart_yds, marker_color=TEAL,
                text=cdf.smart_yds, textposition="outside")
    fig.add_scatter(name="Longest", x=cdf.club, y=cdf.longest_yds, mode="markers",
                    marker=dict(color=GOLD, size=11, symbol="diamond"))
    band = cdf.dropna(subset=["low_yds", "high_yds"])
    fig.add_scatter(name="Low–High band", x=band.club, y=band.high_yds, mode="markers",
                    marker=dict(color=GRAY, size=8),
                    error_y=dict(type="data", symmetric=False,
                                 array=band.high_yds - band.high_yds,
                                 arrayminus=band.high_yds - band.low_yds))
    fig.update_layout(title="Smart distance, Low–High band, and longest (yards)", height=420,
                      margin=dict(t=50, b=10), legend=dict(orientation="h", y=-0.22),
                      xaxis_tickangle=-25)
    st.plotly_chart(fig, width="stretch")
    st.dataframe(cdf.rename(columns={"club": "Club", "smart_yds": "Smart (yds)",
                                     "low_yds": "Low", "high_yds": "High",
                                     "longest_yds": "Longest"}),
                 width="stretch", hide_index=True)
    st.caption("“Smart” is Arccos's modeled expected distance, not the midpoint of the Low–High band; "
               "on four clubs it sits slightly outside the band, shown exactly as Arccos displays it. "
               "3 wood and 6 iron show smart distance only (6-iron longest, 113, is below its smart "
               "145 — the two Arccos views disagree; shown as displayed). The earlier 7i/8i gapping "
               "inversion is resolved: 148 vs 134 yds.")

st.divider()
st.caption("Source: Arccos shot-by-shot re-extraction Dec 18, 2026 (6 rounds, 99 holes, 411 shots). "
           "Small sample — trends sharpen as rounds accumulate. "
           "Hole shape, tee-shot ending side/lateral and final-approach direction are exact Arccos hole-by-hole View/Edit reads (Dec 18, 2026); lateral yards and missed-green proximities are estimated from hole maps and labeled as such.")
