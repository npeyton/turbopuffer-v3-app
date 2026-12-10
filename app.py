from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="turbopuffer v3 latency", layout="wide")

DATA = Path(__file__).parent / "v3-nightly-latency-ms.csv"

# Colors
TP_ORANGE = "#fdba74"  # turbopuffer.com button orange (--tp-orange)
TP_ORANGE_TEXT = "#431407"  # text/border on their orange buttons
TP_NAVY = "#0f172a"  # turbopuffer.com dark blue (header, hero, main text)
TP_GREY = "#64748b"  # turbopuffer.com/v3 grey (intro text, chart axes)
GRID = "rgba(100,116,139,0.15)"  # TP_GREY, faint, for chart gridlines
# Line colors from turbopuffer's striped banner art (on the TP_NAVY background).
TP_LINE_BLUE = "#2a78d6"
TP_LINE_GREEN = "#1baf7a"
TP_LINE_ORANGE = "#eb6834"
TP_LINES = [TP_LINE_BLUE, TP_LINE_GREEN, TP_LINE_ORANGE]
# turbopuffer.com's dotted shadow tile (their /dotted.svg), inlined and URL-encoded for CSS.
DOTTED_SVG = (
    "%3Csvg xmlns='http://www.w3.org/2000/svg' width='7' height='13' viewBox='0 0 7 13'%3E"
    "%3Cpath fill='%230f172a' d='M5.59 12.23V10.71h.94v1.52zM1.86 12.23V10.71h.93v1.52zM3.73 10.1V8.57h.93v1.53zM0 10.1V8.57h.93v1.53zM5.59 7.95V6.42h.94v1.53zM1.86 7.95V6.42h.93v1.53zM3.73 5.81V4.28h.93v1.53zM0 5.81V4.28h.93v1.53zM5.59 3.67V2.14h.94v1.53zM1.86 3.67V2.14h.93v1.53zM3.73 1.53V0h.93v1.53zM0 1.53V0h.93v1.53z'/%3E"
    "%3C/svg%3E"
)
PANELS = ["Full-text search", "Order by", "Aggregation", "Vector search"]
GAIN_PANELS = ["Full-text search", "Order by", "Aggregation"]  # the "big gains" group


st.html(f"""<style>
h1, h2, h3, h4, [data-testid="stMetricValue"] {{ color: {TP_NAVY} !important; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *,
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {{ color: {TP_GREY} !important; }}
/* Smaller headings, a few steps below Streamlit's defaults, so the page feels less crowded. */
h1 {{ font-size: 1.9rem !important; }}   /* page title, was 2.75rem */
h3 {{ font-size: 1.2rem !important; }}   /* subheading + section headings, was 1.75rem */
h4 {{ font-size: 1.05rem !important; }}  /* headline sentence, was 1.5rem */
[data-testid="stMetricValue"] {{ font-size: 1.5rem !important; }}  /* tile numbers, was 2.25rem */

/* turbopuffer.com "card" box (as on their cost calculator): square 2px dark-blue border, a dotted
   shadow offset 8px down-right, and an optional title sitting in the top border.
   Applies to any st.container whose key starts with "tpbox_". */
[class*="st-key-tpbox_"], .tp-card {{
    border: 2px solid {TP_NAVY} !important; border-radius: 0 !important;
    position: relative; z-index: 0;  /* own layer, so the shadow isn't hidden behind the page */
    overflow: visible !important; padding: 1.25rem 1.5rem !important; margin-bottom: 20px;
}}
/* Dotted shadow, offset 8px down-right... */
[class*="st-key-tpbox_"]::before, .tp-card::before {{
    content: ""; position: absolute; top: 6px; left: 6px; right: -12px; bottom: -12px; z-index: -1;
    background-image: url("data:image/svg+xml,{DOTTED_SVG}");
}}
/* ...covered by a white fill inside the border, so dots only show along the offset edge. */
[class*="st-key-tpbox_"]::after, .tp-card::after {{
    content: ""; position: absolute; inset: 0; z-index: -1; background: #fff;
}}
.tp-box-title {{
    display: inline-block; background: #fff; padding: 0 8px; margin: 0 0 0 -8px;
    position: relative; top: calc(-1.25rem - 0.7em);  /* lift into the top border */
    font-weight: 600; font-size: 1rem; color: {TP_NAVY}; line-height: 1.4; white-space: nowrap;
}}
/* Tables like turbopuffer.com's limits table: bold header over a dark rule, roomy rows in
   alternating light greys, no vertical lines. */
.tp-card.tp-table-card {{ padding: 0 !important; }}
.tp-card.tp-table-card::after {{ background: #f9fafc; }}
.tp-table-scroll {{ overflow: auto; }}
.tp-table {{ width: 100%; border-collapse: collapse; font-size: 0.875rem; color: {TP_NAVY}; }}
.tp-table th {{
    text-align: left; font-weight: 700; padding: 0.9rem 1.5rem; background: #f9fafc;
    border-bottom: 2px solid {TP_NAVY}; position: sticky; top: 0; white-space: nowrap;
}}
.tp-table td {{ padding: 0.9rem 1.5rem; border: none; white-space: nowrap; }}  /* wide tables scroll sideways */
.tp-table tbody tr:nth-child(odd) td {{ background: #f9fafc; }}
.tp-table tbody tr:nth-child(even) td {{ background: #f1f5f9; }}
/* hot / cold tags, colors from turbopuffer.com/v3 (Tailwind orange-100/800, blue-100/800) */
.tp-tag {{ display: inline-block; font-size: 0.68rem; line-height: 1; padding: 2px 4px;
          border-radius: 3px; margin-left: 0.35rem; vertical-align: 1px; }}
.tp-hot  {{ background: #ffedd5; color: #9a3412; }}
.tp-cold {{ background: #dbeafe; color: #1e40af; }}
.tp-table .num {{ text-align: right; font-variant-numeric: tabular-nums; }}

/* Small stat card (latency improvement for the picked query type). */
.tp-card.tp-stat {{ padding: 0.6rem 0.9rem !important; margin: 0 10px 10px 0; }}
.tp-stat-label {{ font-size: 0.75rem; color: {TP_GREY}; }}
.tp-stat-value {{ font-size: 1.5rem; font-weight: 700; color: #15803d; line-height: 1.3; }}
.tp-stat-detail {{ font-size: 0.75rem; color: {TP_GREY}; }}

/* The title's own slot takes no room, so the box content starts right below the border. */
[class*="st-key-tpbox_"] > [data-testid="stElementContainer"]:has(.tp-box-title) {{
    height: 0; margin-bottom: -1rem; overflow: visible;
}}
</style>""")

# making a turbo-puff style table, box, and styles so that everything can be on brand. 
def cell_html(v):
    """Escape a cell; turn a trailing "(hot)"/"(cold)" into a tag like turbopuffer.com/v3's table."""
    text = str(v)
    for state in ("hot", "cold"):
        if text.endswith(f" ({state})"):
            return f'{escape(text[: -len(state) - 3])} <span class="tp-tag tp-{state}">{state}</span>'
    return escape(text)


def tp_table(frame, num_cols=(), cell_style=None, max_height=None):
    """Render a DataFrame as a turbopuffer-style table in a dotted-shadow card.

    num_cols are right-aligned. cell_style(col, value) may return extra CSS for a cell.
    max_height (px) makes long tables scroll, with the header kept in view.
    """
    head = "".join(f'<th class="{"num" if c in num_cols else ""}">{escape(str(c))}</th>' for c in frame.columns)
    body = []
    for _, row in frame.iterrows():
        cells = []
        for c, v in row.items():
            css = (cell_style(c, v) if cell_style else "") or ""
            cls = "num" if c in num_cols else ""
            cells.append(f'<td class="{cls}" style="{css}">{cell_html(v)}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    scroll = f' style="max-height:{max_height}px"' if max_height else ""
    st.html(f'<div class="tp-card tp-table-card"><div class="tp-table-scroll"{scroll}>'
            f'<table class="tp-table"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div></div>')


def box_title(text):
    """Title in the top border of a tpbox_ container, like turbopuffer.com's 'Cost calculator'."""
    st.html(f'<div class="tp-box-title">{text}</div>')


def style_axes(fig):
    """Grey axis labels and faint grey gridlines, matching turbopuffer.com/v3's charts."""
    fig.update_xaxes(gridcolor=GRID, tickfont_color=TP_GREY, title_font_color=TP_GREY)
    fig.update_yaxes(gridcolor=GRID, tickfont_color=TP_GREY, title_font_color=TP_GREY)
    # Dates without the year on each tick; the year sits once, centered under the axis.
    years = sorted(df.date.dt.year.unique())
    # "%e" pads single-digit days with a space ("Sep  6"), which shows in the monospace font,
    # so alias those labels to a single space ("Sep 6").
    days = pd.date_range(df.date.min(), df.date.max())
    single_space = {f"{d:%b} {d.day:>2}": f"{d:%b} {d.day}" for d in days if d.day < 10}
    fig.update_xaxes(tickformat="%b %e", labelalias=single_space,
                     title_text=" – ".join(map(str, years)), title_standoff=6)


# ---------- 1. Load the data ----------
@st.cache_data
def load() -> pd.DataFrame:
    return pd.read_csv(DATA, parse_dates=["date"]).sort_values("date")


# dataframes, one raw, one with a per test grouping, one per category. 
df = load()

# One row per test: first night, latest night, worst night, and v2's time.
per_test = df.groupby("benchmark").agg(
    category=("category", "first"),
    first_date=("date", "first"),
    start_ms=("v3_p90_ms", "first"),
    latest_ms=("v3_p90_ms", "last"),
    worst_ms=("v3_p90_ms", "max"),
    v2_ms=("v2_p90_ms", "first"),
)
# Category totals: add up each test's time in that category.
per_cat = per_test.groupby("category")[["start_ms", "latest_ms", "v2_ms"]].sum()


def pct(new, old):
    return new / old - 1


# ---------- 2. Headline ----------
total_start, total_latest = per_test.start_ms.sum(), per_test.latest_ms.sum()
gain_start = per_cat.loc[GAIN_PANELS, "start_ms"].sum()
gain_latest = per_cat.loc[GAIN_PANELS, "latest_ms"].sum()
vec = per_cat.loc["Vector search"]

# ---------- Top bar, like turbopuffer.com's navy nav (logo from static/, served by Streamlit) ----------
# Pufferfish: 11-frame sprite sheet made from the pixel-art GIF (transparent background).
# It puffs once on page load, then again only when you hover over it.
PUFF_MS = [500, 300, 200, 200, 200, 100, 500, 400, 200, 200, 200]  # per-frame times from the GIF
_t = [sum(PUFF_MS[:i]) / sum(PUFF_MS) * 100 for i in range(len(PUFF_MS))]
PUFF_KEYFRAMES = " ".join(
    f"{t:.3f}% {{ background-position-x: {i * 100 / (len(PUFF_MS) - 1):.3f}%; }}" for i, t in enumerate(_t)
) + " 100% { background-position-x: 0%; }"
st.html(f"""<style>
.tp-topbar {{
    position: fixed; top: 0; left: 0; right: 0; height: 56px; z-index: 999991;
    background: {TP_NAVY}; display: flex; align-items: center; gap: 1.1rem; padding: 0 1.25rem;
}}
.tp-topbar .tp-burger {{ display: flex; flex-direction: column; gap: 4px; }}
.tp-topbar .tp-burger span {{ display: block; width: 18px; height: 2px; background: #fff; }}
.tp-topbar a {{ display: flex; align-items: center; gap: 0.5rem; color: #fff !important;
               text-decoration: none !important; font-size: 16px; font-weight: 500; }}
.tp-topbar a img {{ width: 26px; height: 24px; }}
/* Pufferfish, top-right, hung from the bar's top edge: the resting fish sits in the bar, and when
   fully puffed it spills below the bar onto the page. Only the resting fish's spot reacts to hover;
   the rest lets clicks through (e.g. to Streamlit's Deploy and menu buttons). */
.tp-topbar .tp-puffer {{
    position: absolute; top: -5px; right: 1.25rem; width: 116.5px; height: 96px; pointer-events: none;
    background: url(app/static/puffer_sprite.png) 0 0 / 1100% 100% no-repeat; image-rendering: pixelated;
}}
.tp-topbar .tp-puffer.play {{ animation: tp-puff {sum(PUFF_MS)}ms step-end 1; }}
@keyframes tp-puff {{ {PUFF_KEYFRAMES} }}
.tp-topbar .tp-puffer-hit {{ position: absolute; left: 40px; top: 36px; width: 38px; height: 24px; pointer-events: auto; }}
/* Streamlit's own toolbar (Deploy, menu) moves below the bar; content starts lower. */
[data-testid="stHeader"] {{ top: 56px; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 6.5rem; }}
</style>
<div class="tp-topbar">
  <div class="tp-burger" aria-hidden="true"><span></span><span></span><span></span></div>
  <a href="https://turbopuffer.com" target="_blank" rel="noopener">
    <img src="app/static/logo_header_darkbg.svg" alt="">turbopuffer</a>
  <div class="tp-puffer"><div class="tp-puffer-hit"></div></div>
</div>
<script>
(() => {{
  const fish = document.querySelector(".tp-puffer");
  if (!fish || fish.dataset.ready) return;
  fish.dataset.ready = "1";
  const play = () => fish.classList.add("play");           // ignored while already puffing
  fish.addEventListener("animationend", () => fish.classList.remove("play"));
  fish.querySelector(".tp-puffer-hit").addEventListener("mouseenter", play);
  play();                                                   // once on page load
}})();
</script>""", unsafe_allow_javascript=True)

st.title("turbopuffer v3: Faster in Every Way")

# Intro as plain lede text (no box): a step below the title, above the call-to-action.
st.html(
    f'<p style="font-size:1.1rem; line-height:1.6; color:{TP_NAVY}; margin:0 0 1rem; max-width:48rem">'
    "We redesigned the v3 tpuf engine to make search faster in every way: "
    "for text, vector, regex, aggregation, and filtered searches.</p>"
)

# Orange call-to-action, styled like turbopuffer.com's buttons.
st.html(f"""<style>
.st-key-contact_cta a {{
    background: {TP_ORANGE} !important; color: {TP_ORANGE_TEXT} !important;
    border: 1px solid {TP_ORANGE_TEXT} !important; border-radius: 0 !important;
}}
.st-key-contact_cta a:hover {{ background: #fb923c !important; }}
.st-key-contact_cta a * {{ color: inherit !important; }}
.st-key-contact_cta a strong {{ font-weight: 800 !important; }}
</style>""")
with st.container(key="contact_cta"):
    st.link_button(
        "**turbopuffer v3 is now rolling out to production.** To feel the speed in your namespaces, contact us →",
        "https://turbopuffer.com/contact/support",
    )
st.write("")  # space before the first box

# ---------- 2b. Summary: average query time per night ----------
# Simple mean of v3 p90 across every benchmark that ran that night.
nightly = df.groupby("date").agg(avg_ms=("v3_p90_ms", "mean"), n=("benchmark", "count")).reset_index()

# v2 reference: one flat line at the mean of the 11 v2 measurements (one per test).
v2_avg = per_test.v2_ms.mean()

avg_fig = go.Figure([
    go.Scatter(
        x=[df.date.min(), df.date.max()], y=[v2_avg, v2_avg], mode="lines", name="Benchmark (v2)",
        line=dict(color=TP_NAVY, width=2, dash="dot"),
        hovertemplate=f"v2: {v2_avg:,.0f} ms avg<br>all {len(per_test)} tests<extra></extra>",
    ),
    go.Scatter(
        x=nightly.date, y=nightly.avg_ms, mode="lines", name="v3",
        line=dict(color=TP_ORANGE, width=3),
        customdata=nightly.n,
        hovertemplate="v3: %{y:,.0f} ms avg<br>across %{customdata} tests<extra></extra>",
    ),
])
agg_start = df.loc[df.category == "Aggregation", "date"].min()
avg_fig.add_vline(x=agg_start, line=dict(color=TP_GREY, width=1, dash="dot"))
avg_fig.add_annotation(
    x=agg_start, y=0, yref="paper", text="Aggregation tests added", showarrow=False,
    xanchor="left", yanchor="bottom", xshift=4, yshift=4, font=dict(size=11, color=TP_GREY),
)
avg_fig.update_yaxes(title_text="avg ms", tickformat=",", rangemode="tozero")
style_axes(avg_fig)
avg_fig.update_layout(
    height=300, margin=dict(t=10, l=10, r=10, b=10), hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)

# Keep this summary chart simple: no zoom/pan (axes fixed), no Plotly toolbar,
# and no Streamlit fullscreen button. Hover readouts and legend clicks still work.
avg_fig.update_xaxes(fixedrange=True)
avg_fig.update_yaxes(fixedrange=True)
st.html("""<style>.st-key-avg_chart [data-testid="stElementToolbar"] { display: none !important; }</style>""")
with st.container(key="tpbox_avg"):  # turbopuffer-style box, title in the border
    box_title("Average query time (ms)")
    with st.container(key="avg_chart"):
        st.plotly_chart(avg_fig, width="stretch", config={"displayModeBar": False})

# ---------- 3. Per query type: average latest v3 p90 vs. average v2 p90 ----------
# Average across the query type's tests; improvement = v2 avg ÷ v3 avg (shown in the chart box).
cat_avg = per_test.groupby("category")[["latest_ms", "v2_ms"]].mean()

# ---------- 4. The chart: one line per test, actual v3 ms (layout like turbopuffer.com/v3) ----------
# Line colors per test, taken from the chart on turbopuffer.com/v3.
BENCH_COLORS = {
    "Count, grouped (hot)": "#56b4e9",
    "Order by attribute, filtered (hot)": "#e87ba4",
    "Count (cold)": "#1c5cab",
    "Full-text search (cold)": "#2a78d6",
    "Vector search (hot)": "#4a3aa7",
    "Count, filtered (cold)": "#d2a35c",
    "Count (hot)": "#8626c0",
    "Count, filtered (hot)": "#9c5b16",
    "Full-text search (hot)": "#eb6834",
    "Vector search (cold)": "#008300",
    "Order by attribute (hot)": "#eda100",
}

# Group buttons, styled like turbopuffer.com's orange buttons
st.html(f"""<style>
.st-key-group_filter button {{
    border: 1px solid {TP_ORANGE_TEXT} !important; color: {TP_ORANGE_TEXT} !important;
    background: #fff !important;
}}
.st-key-group_filter button:hover {{ background: #ffedd5 !important; }}  /* pale orange, from turbopuffer's "hot" tag */
.st-key-group_filter button[data-selected="true"] {{ background: {TP_ORANGE} !important; }}
.st-key-group_filter button * {{ color: inherit !important; }}
</style>""")

# Title, group buttons and chart share one turbopuffer-style box (re-entered below with `with`).
latency_box = st.container(key="tpbox_latency")
with latency_box:
    box_title("v3 Latency by Query Type")
    controls, stat_slot = st.columns([3, 1], vertical_alignment="center")
    controls.caption("p90 latency in ms")

# One group at a time, Full-text search on load. Clicking the active button would clear it,
# so put Full-text back before the buttons draw: the chart never shows all 11 tests at once.
if not st.session_state.get("group_filter"):
    st.session_state["group_filter"] = "Full-text search"
group = controls.pills("Group", PANELS, selection_mode="single", key="group_filter")
groups = [group]

# Small stat card for the picked query type; changes with the group buttons.
c = cat_avg.loc[group]
with stat_slot:
    st.html(
        f'<div class="tp-card tp-stat">'
        f'<div class="tp-stat-label">Latency improvement</div>'
        f'<div class="tp-stat-value">{c.v2_ms / c.latest_ms:.2f}×</div>'
        f'<div class="tp-stat-detail">avg {c.latest_ms:,.0f} ms vs. {c.v2_ms:,.0f} ms v2</div>'
        f'</div>'
    )

# Tests in the picked group, biggest latest win over v2 first.
by_speedup = (per_test.v2_ms / per_test.latest_ms).sort_values(ascending=False)
shown = [name for name in by_speedup.index if per_test.loc[name, "category"] in groups]

fig = go.Figure()
for name in shown:
    s = df[df.benchmark == name]
    fig.add_trace(go.Scatter(
        x=s.date, y=s.v3_p90_ms, mode="lines", name=name,
        line=dict(color=BENCH_COLORS.get(name, TP_GREY), width=2),
        customdata=s[["v2_p90_ms"]],
        hovertemplate="%{x|%b %-d, %Y}<br>v3 %{y:,.1f} ms" f"<extra>{name}</extra>",
    ))

fig.update_yaxes(type="log", tickformat=",", dtick="D2", title_text="ms (log scale)")
# Start at the first night any shown test has a reading (e.g. Oct 09 for Aggregation).
first_reading = df.loc[df.benchmark.isin(shown), "date"].min()
fig.update_xaxes(showline=False, range=[first_reading, df.date.max()])
style_axes(fig)
fig.update_layout(
    height=520, hovermode="closest", margin=dict(t=10, l=10, r=10, b=10),
    showlegend=True,  # simple stacked legend under the chart: one test name per line
    legend=dict(orientation="v", yanchor="top", y=-0.14, xanchor="left", x=0, font=dict(size=12)),
)
with latency_box:
    if group == "Vector search":
        # From the footnote in turbopuffer.com/v3's "Benchmark methodology" section.
        st.info(
            "Cold query latency is inherently noisy, and turbopuffer doesn't expect v3 to "
            "significantly reduce latency for cold vector queries.",
            icon="💡",
        )
    st.plotly_chart(fig, width="stretch")

# Fixed summary table (like turbopuffer.com/v3): latest night vs. v2, filtered by cache.
# Hot / Cold switch, styled like the group buttons: just hot, just cold, or both (both on load).
st.html(f"""<style>
.st-key-cache_filter button {{
    border: 1px solid {TP_ORANGE_TEXT} !important; color: {TP_ORANGE_TEXT} !important;
    background: #fff !important;
}}
.st-key-cache_filter button:hover {{ background: #ffedd5 !important; }}
.st-key-cache_filter button[data-selected="true"] {{ background: {TP_ORANGE} !important; }}
.st-key-cache_filter button * {{ color: inherit !important; }}
</style>""")
if not st.session_state.get("cache_filter"):  # unticking both goes back to both
    st.session_state["cache_filter"] = ["Hot", "Cold"]
caches = st.segmented_control("Cache state", ["Hot", "Cold"], selection_mode="multi", key="cache_filter")

cache_of = df.groupby("benchmark").cache.first()
rows = [name for name in by_speedup.index if cache_of[name].title() in caches]
summary = pd.DataFrame({
    "Query": rows,
    "v2 p90 (ms)": [f"{v:,.1f}" for v in per_test.loc[rows, "v2_ms"]],
    "v3 p90 (ms)": [f"{v:,.1f}" for v in per_test.loc[rows, "latest_ms"]],
    "Speedup": [f"{v:.2f}×" for v in by_speedup.loc[rows]],
})
tp_table(
    summary, num_cols={"v2 p90 (ms)", "v3 p90 (ms)", "Speedup"},
    # green when v3 beats v2 (speedup above 1×), as on turbopuffer.com/v3
    cell_style=lambda c, v: (f"color: {'#15803d' if float(v[:-1]) > 1 else TP_GREY}" if c == "Speedup" else ""),
)

table = pd.DataFrame({
    "Benchmark": per_test.index,
    "Category": per_test.category,
    "First night": per_test.first_date.dt.strftime("%b %d"),
    "Start (ms)": per_test.start_ms.map("{:,.1f}".format),
    "Worst night (ms)": per_test.worst_ms.map("{:,.1f}".format),
    "Latest (ms)": per_test.latest_ms.map("{:,.1f}".format),
    "Change vs. first night": pct(per_test.latest_ms, per_test.start_ms).map("{:+.0%}".format),
    "v2 (ms)": per_test.v2_ms.map("{:,.1f}".format),
    "Latest vs. v2": pct(per_test.latest_ms, per_test.v2_ms).map("{:+.0%}".format),
})

with st.expander("Benchmark methodology"):
    # Text from turbopuffer.com/v3's "Benchmark methodology" section, kept in methodology.md.
    st.markdown((Path(__file__).parent / "methodology.md").read_text(encoding="utf-8"))

# Dev log entries (date, title) from turbopuffer.com/v3, newest first. Titles only, no body text.
DEV_LOG = [
    ("2026-11-16", "turbopuffer v3 is rolling out to production"),
    ("2026-11-02", "Full-text search faster across the board"),
    ("2026-11-01", "Vectorized aggregation cuts grouped count latency by 65%"),
    ("2026-10-26", "The first search engine with fully vectorized query execution"),
    ("2026-10-09", "Grouped count aggregation 15x faster on v3"),
    ("2026-09-30", "RIP, vector database"),
    ("2026-09-23", "Compressed column encodings"),
    ("2026-09-19", "Batched scoring drops FTS latency by 80%"),
    ("2026-09-19", "Dynamic filtering cuts order by latency by 95%"),
    ("2026-09-16", "v3 filtering is now faster than v2"),
    ("2026-09-10", "More batched reads for order by"),
    ("2026-09-08", "Batched reads speed up FTS by 9x"),
]

with st.expander("Dev log"):
    st.html(
        "".join(
            f'<div style="margin-bottom:0.9rem">'
            f'<div style="font-size:0.8rem;color:{TP_GREY}">{d}</div>'
            f'<div style="font-weight:600;color:{TP_NAVY}">{escape(t)}</div></div>'
            for d, t in DEV_LOG
        )
    )

with st.expander("Every benchmark: first night vs. latest"):
    order = per_test.sort_values(["category", "start_ms"], ascending=[True, False]).index
    tp_table(table.loc[order], num_cols={"Start (ms)", "Worst night (ms)", "Latest (ms)",
                                         "Change vs. first night", "v2 (ms)", "Latest vs. v2"})

with st.expander("Raw nightly data"):
    raw = df.assign(date=df.date.dt.strftime("%Y-%m-%d"))
    tp_table(raw, num_cols={"v3_p90_ms", "v2_p90_ms", "v3_vs_v2_ratio", "speedup"}, max_height=480)