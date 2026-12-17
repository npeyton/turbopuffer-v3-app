# Rebuilding the turbopuffer v3 Page

> The turbopuffer v3 production page needed help. I fixed it.
> https://turbopuffer.com/v3 

# My Version Here 
https://npeyton-turbopuffer-v3-app-app-sj3fn3.streamlit.app/

---

## The Problem

When I first arrived on the v3 page, it was unclear what was being shown. Between the **wordy heading** and the **confusing graph**, I was quite lost.

I could tell these were metrics about turbopuffer v3, but they were difficult to understand. Only after reaching the *third* section did I realize the page was illustrating **speedup across query types**.

Much of my confusion came from the time series graph: the combination of a confusing y-axis and overall clutter made it hard to read. Given that, I figured the page could use a revamp.

---

## The Solution

The v3 page aims to accomplish two things:

1. **Announce the rollout.** turbopuffer v3 is rolling out to production, and users can get access by contacting the team.
2. **Show the speedup.** v3 is much faster than v2 across every query type.

In the original, the first point was lost in the lengthy text. The second point, illustrated in the graphs, was done decently but had a lot of room for improvement.

I changed the text, visualizations, and layout to better accomplish both goals. My solution aims to **tell the story of v3 using data more effectively.**

---

## Design Choices

### 1. The header was too wordy

I gave the page a clear, concise, and catchy title that sets the main idea for the viewer, followed by:

- a brief explanation of that title, then
- a prominent **CTA button** right away, to give the best chance of getting users and potential users to reach out.

### 2. The graph axis was confusing

Using a speedup multiple with an **inverted y-axis** is a confusing and clunky way to show that query times are going down.

**Fix:** I switched the y-axis back to **time in ms on a logarithmic scale.**

### 3. The graph was too busy

Part of the reason (I'd assume) a speedup multiple was used was to keep everything on one graph, but that only led to clutter.

**Fix:** I grouped the **11 series into 4 query types** and added a toggle, similar to the original's, but with:

- dynamic axes, and
- a hard split by query type,

so the graph is never cluttered with all 11 lines at once.

### 4. The page failed to show the underlying narrative

> **The story:** query times are dropping dramatically across *all* query types.

The changes above helped clear things up, but the story was still somewhat lost. So I added a **new time series graph** showing how average query time has dropped over time and how drastically it outperforms v2.

It's simple to understand and makes for a powerful visual: average query time falls from **~1,700 ms → ~200 ms**.

> **Note:** These query types may not all be used at equal rates, so the real-world average query time could be quite different. The graph could be adjusted to reflect that with a weighted average or another aggregate metric, while still avoiding the original cluttered graph. Simplicity is paramount for understanding here.

---

## Methodology

| Step | What I did |
|---|---|
| **Data reconstruction** | The speedup-multiple y-axis was a main point of confusion, so I needed the raw data. I built a new CSV by backing out the raw values from the multiples, using the final v3 p90 figure to find each date's nightly test result in ms. That let me show query times falling over time more effectively. |
| **Streamlit** | I chose a Streamlit web app for its simple, interactive data visualization. It's also remarkably easy to deploy. |
| **Formatting** | I matched the website by including all of the classic turbopuffer colors, fonts, and formatting, and by building my own versions of the turbopuffer tables, boxes, and shadows. I also made a puffer GIF that I'm pretty stoked on.|
| **Assembling graphs** | I manipulated the data with **pandas** DataFrames and created the visualizations with **Plotly**. |
| **Deployment** | Published to **GitHub** and hosted on **Streamlit Community Cloud**. |

<img width="120" height="200" alt="9a80d1f2-fcfe-4cb5-844a-6254148d2f5d" src="https://github.com/user-attachments/assets/4ba7f07a-80bf-4896-907f-2d3fd53a7277" />

### Extras

- Benchmark methodology
- The data, added at the bottom
- Dev log (articles omitted for simplicity)

---

## Summary

For a page aimed at driving traction to v3 in production and clearly showing its improvements, **the original page fell flat.**

I improved the visuals and layout to clearly accomplish both goals:

- **Show the improvements** clearly
- **Drive traffic** to the sales team
