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
                "5 · Putting", "Club Distances", "Shot Plots"])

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
with tabs[1]:
    a, b, c, d = st.columns(4)
    a.metric("Driver smart distance", "199 yds", "D1 benchmark ≈250")
    b.metric("Avg driving distance", "191 yds", "scratch 213")
    c.metric("Fairways hit", "62%", "D1 benchmark ≈60%")
    d.metric("Distance SG", "−1.0", "accuracy −0.1 SG")
    st.plotly_chart(trend("sg_driving", "Driving strokes gained by round"), width="stretch")
    fig = go.Figure(go.Bar(x=["Fairway hit", "Miss left", "Miss right"], y=[62, 19, 19],
                           text=["62% · −0.1 SG", "19% · −0.5 SG", "19% · −0.5 SG"],
                           textposition="outside", marker_color=[GREEN, RED, RED]))
    fig.update_layout(title="Drive outcomes — % of drives and SG cost (6 rounds)",
                      yaxis_title="% of drives", height=340, margin=dict(t=50, b=10))
    st.plotly_chart(fig, width="stretch")
    sg_bars(["Dogleg left (2.8/rd)", "Straight (8.8/rd)", "Dogleg right (2.8/rd)"],
            [0.0, -0.8, -0.3], "Driving SG by hole shape (Arccos aggregate, rounds 1–5)")
    st.write("**What to improve:** distance is the story — accuracy already holds its own with zero "
             "penalty strokes. Add clubhead speed while protecting the 62% fairway rate; the miss "
             "split is even (19% left / 19% right).")

# ---------- 3 Approach ----------
with tabs[2]:
    a, b, c, d = st.columns(4)
    a.metric("Greens in regulation", "69%", "12.5 / round · D1 ≈65%")
    b.metric("Proximity (GIR)", "23 ft", "scratch 26 ft")
    c.metric("Approach SG", "−0.2 / rd", "vs scratch")
    d.metric("SG 50–100 yds", "+0.8", "wedge range is elite")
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

# ---------- Shot plots ----------
with tabs[6]:
    st.subheader("Shot-level miss plots (measured hole-by-hole, rounds 1–5)")
    kind = st.radio("Shot type", ["Tee shot", "Approach"], horizontal=True)
    m = misses[misses.shot_type == kind]
    fig = px.scatter(m, x="shot_distance_yds", y="miss_yds", hover_data=["hole_ref", "par", "club"],
                     title=f"{kind} misses — miss in yards vs distance of shot ({len(m)} misses)",
                     labels={"shot_distance_yds": "Shot distance (yds)",
                             "miss_yds": "Yards from fairway/green edge"})
    fig.update_traces(marker=dict(size=10, color=RED))
    fig.update_layout(height=400, margin=dict(t=50, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Misses only — fairway/green hits are 0 by definition and not plotted. "
               "Tee misses: longer is wilder (r = 0.50). Approach misses: longer approaches miss "
               "by more (r = 0.57). Round-6 (Oct 18) shot-level measurements are pending the next "
               "Arccos pull and are not estimated.")
    st.info("**Map-view shot plots:** the email report's map views use representative dot positions "
            "matched to measured percentages, not GPS traces, so they are not reproduced here as if "
            "they were real locations. To add true map-view plots, the dashboard needs per-shot "
            "coordinates (latitude/longitude or hole-relative x/y) exported from Arccos for each round.")

st.divider()
st.caption("Source: Arccos rounds Aug 16 – Oct 18, 2026, verified against the October 2026 (v14) "
           "five-section report. Small sample — trends sharpen as rounds accumulate. "
           "Nothing here is estimated; where Arccos reports nothing, the metric is omitted.")
