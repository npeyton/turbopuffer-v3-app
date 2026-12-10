"""turbopuffer v3: nightly query latency, Sept–Nov 2026.

Run with:  streamlit run app.py
Needs v3-nightly-latency-ms.csv in the same folder.
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="turbopuffer v3 latency", layout="wide")

DATA = Path(__file__).parent / "v3-nightly-latency-ms.csv"

# Fixed-order categorical palette (validated default). Each panel reuses slots 1..n.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
PANELS = ["Full-text search", "Order by", "Vector search", "Aggregation"]


@st.cache_data
def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["date"])
    df["test"] = df["benchmark"].str.replace(r" \((hot|cold)\)$", "", regex=True)
    return df


df = load()

st.title("turbopuffer v3: nightly p90 query latency")
st.caption(
    f"{df.date.min():%b %d} – {df.date.max():%b %d, %Y} · v3 p90 latency in milliseconds, "
    "log scale · solid = hot cache, dashed = cold cache · lower is faster"
)

fig = make_subplots(
    rows=2, cols=2, subplot_titles=PANELS, shared_xaxes=True,
    vertical_spacing=0.12, horizontal_spacing=0.06,
)

for i, panel in enumerate(PANELS):
    row, col = i // 2 + 1, i % 2 + 1
    sub = df[df.category == panel]
    for j, (name, s) in enumerate(sub.groupby("benchmark", sort=True)):
        cache = s.cache.iloc[0]
        fig.add_trace(
            go.Scatter(
                x=s.date, y=s.v3_p90_ms, name=name, mode="lines",
                line=dict(color=PALETTE[j % len(PALETTE)], width=2,
                          dash="solid" if cache == "hot" else "dash"),
                legendgroup=panel, legendgrouptitle_text=panel if j == 0 else None,
                hovertemplate="%{y:,.1f} ms<extra>" + name + "</extra>",
            ),
            row=row, col=col,
        )

fig.update_yaxes(type="log", title_text="ms", gridcolor="rgba(128,128,128,0.15)",
                 tickformat=",", dtick="D2")
fig.update_xaxes(gridcolor="rgba(128,128,128,0.15)", showline=False)
fig.update_layout(
    height=720, hovermode="x unified", margin=dict(t=40, l=10, r=10, b=10),
    legend=dict(groupclick="toggleitem", font=dict(size=12)),
)
st.plotly_chart(fig, width="stretch")

# Start vs end summary
first = df.sort_values("date").groupby("benchmark").first()
last = df.sort_values("date").groupby("benchmark").last()
summary = pd.DataFrame({
    "First run": first.date.dt.strftime("%b %d"),
    "Start (ms)": first.v3_p90_ms,
    "Worst night (ms)": df.groupby("benchmark").v3_p90_ms.max(),
    "Latest (ms)": last.v3_p90_ms,
})
summary["Change"] = (summary["Latest (ms)"] / summary["Start (ms)"] - 1).map("{:+.0%}".format)
st.subheader("Start vs. latest")
st.dataframe(summary.sort_values("Start (ms)", ascending=False), width="stretch")

with st.expander("Raw nightly data"):
    st.dataframe(df.drop(columns="test"), width="stretch", hide_index=True)
