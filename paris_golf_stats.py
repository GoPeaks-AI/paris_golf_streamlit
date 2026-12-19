"""Paris Chen golf game analysis dashboard.

Data: 6 Arccos rounds, Aug 16-Oct 18, 2026 (81 holes), as verified in the
October 2026 edition (v14) of the standing five-section report.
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
misses = load("shot_misses_rounds1_5.csv")

st.title("⛳ Paris Chen — Golf Game Analysis")
st.caption(
    "Arccos data · 6 rounds · Aug 16 – Oct 18, 2026 · 81 holes · "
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
    left.success("**Strengths** — Scoring 74.8 (mid-D1 window 75–77) · GIR 69% (D1 ≈65%) · "
                 "Fairways 62% (D1 ≈60%) · Proximity 23 ft (scratch 26 ft) · Par-5 scoring −0.4 SG/hole")
    right.error("**Gaps** — Driver 199 yds vs ≈250 D1 (−1.0 SG distance) · Up & down 42% vs ≈55% · "
                "Fairway approaches −0.9 SG · 150–200 yd shots −0.6 SG · 3-putts 1.1/rd vs ≈0.5")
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
    st.info("Zero doubles or worse and zero penalty strokes in all 81 holes. "
            "13 of 14 bogeys in rounds 1–5 started with a missed green.")

# ---------- 2 Driving ----------
# Report aggregates (October 2026 v14 report / Arccos cuts). Plotted-sample
# metrics below are recomputed from data/shot_misses_rounds1_5.csv in code.
DRIVING_REPORT = {
    "overall_pct": {"Fairway hit": 62, "Miss left": 19, "Miss right": 19},  # 6-round Arccos
    "outcome_sg": {"Fairway hit": -0.1, "Miss left": -0.5, "Miss right": -0.5},
    # Arccos aggregate hole-shape cut shown in the email report's shape visual.
    "shape_sg": {"Straight": (-0.5, 9.0), "Dogleg left": (0.1, 2.8),
                 "Dogleg right": (-0.3, 2.5)},  # (SG, shots/round)
}
FAIRWAY_HALF_WIDTH = 15  # yards; green dot = finished inside a 30-yd-wide fairway


def course_map(tee, shape):
    """Top-down course-map dispersion: tee at bottom, ending spots as dots."""
    fairway_paths = {
        "Overall": "M -15,128 L -15,228 Q 0,240 15,228 L 15,128 Z",
        "Straight": "M -15,128 L -15,228 Q 0,240 15,228 L 15,128 Z",
        "Dogleg left": ("M -15,128 L -15,185 Q -16,215 -38,228 Q -46,233 -40,238 "
                        "Q -20,242 -2,222 Q 14,205 15,185 L 15,128 Z"),
        "Dogleg right": ("M -15,128 L -15,185 Q -14,205 2,222 Q 20,242 40,238 "
                         "Q 46,233 38,228 Q 16,215 15,185 L 15,128 Z"),
    }
    fig = go.Figure()
    # Rough background, fairway, bunkers (drawn under the dots).
    shapes = [dict(type="rect", x0=-48, x1=48, y0=120, y1=245,
                   fillcolor="#8fbc7a", line_width=0, layer="below"),
              dict(type="path", path=fairway_paths[shape], fillcolor="#cfe6bd",
                   line=dict(color="white", width=1), layer="below"),
              dict(type="circle", x0=-42, x1=-24, y0=196, y1=212,
                   fillcolor="#e8d28a", line=dict(color="#c9a94e"), layer="below"),
              dict(type="circle", x0=24, x1=40, y0=182, y1=196,
                   fillcolor="#e8d28a", line=dict(color="#c9a94e"), layer="below")]
    for yd in (150, 175, 200, 225):  # yardage gridlines
        shapes.append(dict(type="line", x0=-48, x1=48, y0=yd, y1=yd,
                           line=dict(color="white", width=1, dash="dot"), layer="below"))
    fig.update_layout(shapes=shapes)
    for yd in (150, 175, 200, 225):
        fig.add_annotation(x=-47, y=yd + 2, text=f"{yd} yd", showarrow=False,
                           font=dict(size=10, color="white"), xanchor="left")
    fig.add_annotation(x=-33, y=192, text="bunker", showarrow=False,
                       font=dict(size=10, color="#7a6420"))
    fig.add_annotation(x=32, y=178, text="bunker", showarrow=False,
                       font=dict(size=10, color="#7a6420"))
    for is_fw, name, color in [(True, "Fairway (within 15 yd of center)", "#1b7a3d"),
                               (False, "Miss (rough / bunker side)", RED)]:
        d = tee[tee.fairway == is_fw]
        fig.add_scatter(
            x=d.signed_miss, y=d.shot_distance_yds, mode="markers", name=name,
            marker=dict(size=11, color=color, line=dict(color="white", width=1.5)),
            customdata=d[["hole_ref", "club", "shot_distance_yds", "miss_label", "outcome"]],
            hovertemplate=("%{customdata[0]} · %{customdata[1]}<br>%{customdata[2]:.0f} yd · "
                           "%{customdata[3]}<br>%{customdata[4]}<extra></extra>"))
    fig.add_scatter(x=[0], y=[126], mode="markers+text", name="Tee", text=["TEE"],
                    textposition="top center", textfont=dict(size=10, color="#123524"),
                    marker=dict(size=14, color="#123524", symbol="triangle-up"),
                    hoverinfo="skip")
    if shape == "Overall":
        title = "Driving dispersion — overall, all hole shapes (23 tee shots, rounds 1–5)"
    else:
        sg, per_rd = DRIVING_REPORT["shape_sg"][shape]
        title = (f"Driving dispersion — {shape.lower()} fairway shape "
                 f"({sg:+.1f} SG · {per_rd:g} shots/rd, Arccos aggregate)")
    fig.update_layout(
        title=title, height=640, margin=dict(t=60, b=70, l=10, r=10),
        xaxis=dict(title="Yards from fairway center (left ← → right)", range=[-48, 48],
                   zeroline=True, zerolinecolor="white", showgrid=False),
        yaxis=dict(title="Shot distance (yds)", range=[120, 245], showgrid=False),
        legend=dict(orientation="h", y=-0.09, x=0.5, xanchor="center"),  # below plot, on white
        plot_bgcolor="white", paper_bgcolor="white")
    return fig


with tabs[1]:
    a, b, c, d = st.columns(4)
    a.metric("Driver smart distance", "199 yds", "D1 benchmark ≈250")
    b.metric("Avg driving distance", "191 yds", "scratch 213")
    c.metric("Fairways hit", "62%", "D1 benchmark ≈60%")
    d.metric("Distance SG", "−1.0", "accuracy −0.1 SG")

    # --- Course-map dispersion with overall percentages regardless of shape ---
    st.subheader("Course-map dispersion — where tee shots finish")
    tee = misses[misses.shot_type == "Tee shot"].copy()
    tee["signed_miss"] = tee.miss_yds * tee.miss_side.map({"right": 1, "left": -1})
    tee["fairway"] = tee.signed_miss.abs() <= FAIRWAY_HALF_WIDTH
    tee["outcome"] = tee.fairway.map({True: "Fairway", False: "Miss"})
    tee["miss_label"] = [f"{abs(m):.1f} yd {'left' if m < 0 else 'right' if m > 0 else 'center'}"
                         for m in tee.signed_miss]
    n = len(tee)
    n_fw = int(tee.fairway.sum())
    n_ml = int((tee.signed_miss < -FAIRWAY_HALF_WIDTH).sum())
    n_mr = int((tee.signed_miss > FAIRWAY_HALF_WIDTH).sum())
    side_l, side_r = int((tee.signed_miss < 0).sum()), int((tee.signed_miss > 0).sum())

    st.markdown("**Overall driving percentages — regardless of hole shape**")
    pct = pd.DataFrame([
        {"Source": "Report aggregate (6 rounds, Arccos)",
         **{k: f"{v}%" for k, v in DRIVING_REPORT["overall_pct"].items()}},
        {"Source": f"Plotted shots below ({n} tee shots, rounds 1–5)",
         "Fairway hit": f"{n_fw / n:.0%} ({n_fw}/{n})",
         "Miss left": f"{n_ml / n:.0%} ({n_ml}/{n})",
         "Miss right": f"{n_mr / n:.0%} ({n_mr}/{n})"},
    ])
    st.dataframe(pct, width="stretch", hide_index=True)
    st.caption("The two rows measure different samples, so they need not match exactly: the report "
               "aggregate covers all 6 rounds; the plotted row counts only the 23 tee shots with "
               "measured ending spots (rounds 1–5), with “fairway” = within 15 yd of center "
               "(30-yd-wide fairway). SG cost by outcome (report): fairway −0.1, miss left −0.5, "
               "miss right −0.5.")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Fairway (plotted)", f"{n_fw / n:.0%}", f"{n_fw} of {n} tee shots")
    m2.metric("Avg drive (plotted)", f"{tee.shot_distance_yds.mean():.0f} yd",
              f"range {tee.shot_distance_yds.min():.0f}–{tee.shot_distance_yds.max():.0f} yd")
    m3.metric("Miss side (plotted)", f"L {side_l} · R {side_r}", "all plotted tee shots")
    m4.metric("Avg miss (plotted)", f"{tee.miss_yds.mean():.1f} yd", "from fairway center")

    shape = st.radio("Hole shape view", ["Overall", "Straight", "Dogleg left", "Dogleg right"],
                     horizontal=True,
                     help="Overall (default) shows all shapes together. Shape views redraw the "
                          "fairway and show the Arccos aggregate SG for that shape.")
    st.plotly_chart(course_map(tee, shape), width="stretch")
    if shape != "Overall":
        sg, per_rd = DRIVING_REPORT["shape_sg"][shape]
        st.caption(f"{shape}: {sg:+.1f} SG at {per_rd:g} shots/round (Arccos aggregate cut). "
                   "Dots are not yet tagged by hole shape, so this view reframes the same "
                   f"{n} ending spots against a {shape.lower()} fairway rather than filtering "
                   "to that shape's holes; per-shape dots need hole-shape tags from Arccos.")
    else:
        st.caption(f"All {n} measured tee-shot ending spots (rounds 1–5), tee at bottom. "
                   "Green = finished inside a 30-yd-wide fairway; red = missed. "
                   "Hover a dot for hole, club, distance, and miss. Round 6 (Oct 18) "
                   "shot-level spots are pending the next Arccos pull, not estimated.")

    st.caption("Shot-level pattern (rounds 1–5): longer tee shots miss by more "
               "(distance vs miss, r = 0.50) — the map above is the full picture.")
    st.plotly_chart(trend("sg_driving", "Driving strokes gained by round"), width="stretch")
    st.write("**What to improve:** distance is the story — accuracy already holds its own with zero "
             "penalty strokes. Add clubhead speed while protecting the 62% fairway rate; the miss "
             "split is even (19% left / 19% right) in the 6-round aggregate, and straight holes "
             "(−0.5 SG) are the shape to protect.")

# ---------- 3 Approach ----------
APPROACH_BANDS = ["<60 yd", "60–100 yd", "100–130 yd", "130+ yd"]
APPROACH_BAND_COLORS = {"<60 yd": "#2e7d32", "60–100 yd": "#0e7c7b",
                        "100–130 yd": "#c9a227", "130+ yd": "#c62828"}
# 6-round report aggregate miss directions (October 2026 v14).
APPROACH_DIRECTION_PCT = {"Long": 2, "Right": 8, "Short": 18, "Left": 3}


def approach_band(distance):
    if distance < 60:
        return "<60 yd"
    if distance < 100:
        return "60–100 yd"
    if distance < 130:
        return "100–130 yd"
    return "130+ yd"


def green_map(appr, band_filter):
    """Radial green map: pin center, dot radius = actual miss in yards.

    Per-shot miss direction is not in the source data, so dot angles are
    schematic (evenly spread) -- labeled on the chart. Only radius is real.
    """
    import math

    shown = appr if band_filter == "All" else appr[appr.band == band_filter]
    shown = shown.reset_index(drop=True)
    fig = go.Figure()
    shapes = [dict(type="rect", x0=-29, x1=29, y0=-29, y1=29,
                   fillcolor="#8fbc7a", line_width=0, layer="below"),
              dict(type="circle", x0=-18, x1=18, y0=-18, y1=18,
                   fillcolor="#cfe6bd", line=dict(color="white", width=1), layer="below")]
    for r in (10, 20):  # rings at 10 / 20 yd from pin
        shapes.append(dict(type="circle", x0=-r, x1=r, y0=-r, y1=r, fillcolor="rgba(0,0,0,0)",
                           line=dict(color="white", width=1.5, dash="dot"), layer="below"))
    fig.update_layout(shapes=shapes)
    for r in (10, 20):
        fig.add_annotation(x=r * 0.72, y=r * 0.72 + 1.2, text=f"{r} yd", showarrow=False,
                           font=dict(size=10, color="#0d3b1e"))
    # Compass labels: 6-round aggregate miss directions from the report.
    compass = {"Long": (0, 26.5), "Short": (0, -26.5), "Left": (-25, 0), "Right": (25, 0)}
    for label, (x, y) in compass.items():
        fig.add_annotation(x=x, y=y, showarrow=False,
                           text=f"<b>{label} {APPROACH_DIRECTION_PCT[label]}%</b>",
                           font=dict(size=12, color="#0d3b1e"),
                           bgcolor="rgba(255,255,255,0.75)", borderpad=3)
    fig.add_annotation(x=0, y=-23.5, showarrow=False, text="GIR 69% (6-round aggregate)",
                       font=dict(size=11, color="#0d3b1e"),
                       bgcolor="rgba(255,255,255,0.75)", borderpad=3)
    for band in APPROACH_BANDS:
        d = shown[shown.band == band]
        if d.empty:
            continue
        # Schematic angles: evenly spread (golden angle), NOT recorded direction.
        angles = [math.radians((i * 137.508) % 360) for i in d.index]
        fig.add_scatter(
            x=[r * math.cos(t) for r, t in zip(d.miss_yds, angles)],
            y=[r * math.sin(t) for r, t in zip(d.miss_yds, angles)],
            mode="markers", name=f"{band} (n={len(d)})",
            marker=dict(size=11, color=APPROACH_BAND_COLORS[band],
                        line=dict(color="white", width=1.5)),
            customdata=d[["hole_ref", "club", "shot_distance_yds", "miss_yds"]],
            hovertemplate=("%{customdata[0]} · %{customdata[1]}<br>"
                           "Approach %{customdata[2]:.0f} yd · finished "
                           "%{customdata[3]:.1f} yd from pin<extra></extra>"))
    fig.add_scatter(x=[0], y=[0], mode="markers", name="Pin",
                    marker=dict(size=13, color="#c62828", symbol="star",
                                line=dict(color="white", width=1.5)), hoverinfo="skip")
    fig.update_layout(
        title=(f"Approach finishing spots vs pin — {band_filter} "
               f"({len(shown)} shots, rounds 1–5)<br>"
               "<sub>Dot angle schematic — direction not recorded per shot; "
               "radius = actual miss</sub>"),
        height=620, margin=dict(t=80, b=70, l=10, r=10),
        xaxis=dict(range=[-29, 29], showgrid=False, zeroline=False, showticklabels=False,
                   title="← left · right → (aggregate % only)"),
        yaxis=dict(range=[-29, 29], showgrid=False, zeroline=False, showticklabels=False,
                   title="short ↓ · ↑ long (aggregate % only)", scaleanchor="x", scaleratio=1),
        legend=dict(orientation="h", y=-0.09, x=0.5, xanchor="center"),  # below plot, on white
        plot_bgcolor="white", paper_bgcolor="white")
    return fig


with tabs[2]:
    a, b, c, d = st.columns(4)
    a.metric("Greens in regulation", "69%", "12.5 / round · D1 ≈65%")
    b.metric("Proximity (GIR)", "23 ft", "scratch 26 ft")
    c.metric("Approach SG", "−0.2 / rd", "vs scratch")
    d.metric("SG 50–100 yds", "+0.8", "wedge range is elite")

    # --- Green-map radial visual: distance vs misses ---
    st.subheader("Green map — how far approach shots finish from the pin")
    appr = misses[misses.shot_type == "Approach"].copy()
    appr["band"] = appr.shot_distance_yds.map(approach_band)
    band_filter = st.radio("Approach distance band", ["All"] + APPROACH_BANDS, horizontal=True)
    shown = appr if band_filter == "All" else appr[appr.band == band_filter]
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Shots shown", len(shown), f"of {len(appr)} measured (rounds 1–5)")
    t2.metric("Avg miss", f"{shown.miss_yds.mean():.1f} yd", "from pin")
    t3.metric("Within 10 yd", f"{int((shown.miss_yds <= 10).sum())}/{len(shown)}",
              f"{(shown.miss_yds <= 10).mean():.0%}")
    t4.metric("Within 15 yd", f"{int((shown.miss_yds <= 15).sum())}/{len(shown)}",
              f"{(shown.miss_yds <= 15).mean():.0%}")
    band_summary = pd.DataFrame([
        {"Approach distance": band, "Shots": int((appr.band == band).sum()),
         "Avg miss (yd)": round(appr.loc[appr.band == band, "miss_yds"].mean(), 1),
         "Within 10 yd": int(((appr.band == band) & (appr.miss_yds <= 10)).sum())}
        for band in APPROACH_BANDS])
    st.dataframe(band_summary, width="stretch", hide_index=True)
    st.plotly_chart(green_map(appr, band_filter), width="stretch")
    st.caption("Radius is the real measured miss; dot angle is schematic (evenly spread) because "
               "per-shot miss direction is not recorded in the source data — do not read a dot's "
               "compass position as that shot's direction. Compass labels are the 6-round report "
               "aggregates (Short 18% · Right 8% · Left 3% · Long 2% · GIR 69%). Longer "
               "approaches finish farther from the pin: avg miss rises from 8.3 yd inside 60 yd "
               "to 17.8 yd from 130+ yd (recomputed from the 24 measured shots).")
    fig = px.scatter(appr, x="shot_distance_yds", y="miss_yds",
                     hover_data=["hole_ref", "par", "club"],
                     title="Approach misses — miss in yards vs approach distance (24 shots, rounds 1–5)",
                     labels={"shot_distance_yds": "Approach distance (yds)",
                             "miss_yds": "Miss from pin (yds)"})
    fig.update_traces(marker=dict(size=10, color=RED))
    fig.update_layout(height=360, margin=dict(t=50, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Longer approaches miss by more (r = 0.57). Round-6 (Oct 18) shot-level "
               "measurements are pending the next Arccos pull and are not estimated.")
    st.plotly_chart(trend("sg_approach", "Approach strokes gained by round"), width="stretch")
    sg_bars(["50–100 yds", "100–150 yds", "150–200 yds", "200+ yds"], [0.8, -0.3, -0.6, -0.5],
            "Approach SG by distance to pin (Arccos aggregate, rounds 1–5)")
    sg_bars(["Fairway (10.6/rd)", "Tee, par 3 (3.6/rd)", "Rough (5.6/rd)", "Sand (0.4/rd)"],
            [-0.9, 0.3, -0.2, 0.3], "Approach SG by lie / terrain (Arccos aggregate, rounds 1–5)")
    fig = px.pie(names=["GIR 69%", "Short 18%", "Right 8%", "Left 3%", "Long 2%"],
                 values=[69, 18, 8, 3, 2], hole=0.45,
                 title="Approach results — green vs miss direction (6 rounds)",
                 color_discrete_sequence=[GREEN, "#ef6c00", RED, "#6a1b9a", "#1565c0"])
    fig.update_layout(height=360, margin=dict(t=50, b=10))
    st.plotly_chart(fig, width="stretch")
    st.write("**What to improve:** mid-iron strike quality and start lines — 150–200 yds (−0.6 SG) "
             "and approaches from the fairway (−0.9 SG) are the leaks; short misses dominate, "
             "so club up and favor the fat side of pins.")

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
    a.metric("Putts / hole", "1.8")
    b.metric("Putts / GIR", "1.9")
    c.metric("3-putts / round", "1.1", "scratch benchmark 0.4")
    d.metric("SG 0–10 ft", "−0.5", "lag putting +0.5 SG (25–50 ft)")
    st.plotly_chart(trend("sg_putting", "Putting strokes gained by round"), width="stretch")
    sg_bars(["0–10 ft", "10–25 ft", "25–50 ft", "50+ ft"], [-0.5, 0.1, 0.5, 0.0],
            "Putting SG by first-putt distance (6-round mean)")
    paired(["1-putts", "2-putts", "3-putts+"], [5.1, 11.8, 1.1], [2.5, 11.5, 0.4],
           "Scratch benchmark", "Putts per round by outcome (exact counts: 23 / 53 / 5 over 81 holes)",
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
st.caption("Source: Arccos rounds Aug 16 – Oct 18, 2026, verified against the October 2026 (v14) "
           "five-section report. Small sample — trends sharpen as rounds accumulate. "
           "Nothing here is estimated; where Arccos reports nothing, the metric is omitted.")
