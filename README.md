The turbopuffer v3 production page needed help. I fixed it.

Problem:
When I first arrived on the v3 page, it was unclear what was being shown. Between the wordy heading and the confusing graph, I was quite lost. I could tell these were metrics about turbopuffer v3, but they were difficult to understand. Only after reaching the third section did I realize the page was illustrating speedup across query types. Much of my confusion came from the time series graph: the combination of a confusing y-axis and overall clutter made it hard to read. Given that, I figured the page could use a revamp. Here is my solution.

Solution:
The v3 page aims to accomplish two things. The first is to announce that turbopuffer v3 is rolling out to production and that users can get access by contacting the team. The second is to show that v3 is much faster than v2 across every query type. I changed the text, visualizations, and layout to better accomplish those two goals. In the original, the first point was lost in the lengthy text, and the second point, illustrated in the graphs, was done decently but had a lot of room for improvement. My solution aims to tell the story of v3 using data more effectively.

Design choices:
- The header was too wordy.
	- I gave the page a clear, concise, and catchy title that sets the main idea for the viewer, followed by a brief explanation of that title and then, immediately, a prominent CTA button to give the best chance of getting users and potential users to reach out.
- The graph axis was confusing.
	- Using a speedup multiple with an inverted y-axis is a confusing and clunky way to show that query times are going down. To solve this, I switched the y-axis back to time in ms on a logarithmic scale.
- The graph was too busy.
	- Part of the reason (I'd assume) a speedup multiple was used on the y-axis was to keep everything on one graph, but that only led to clutter. So I grouped the 11 series into the 4 query types and added a toggle, similar to the original's, but with dynamic axes and a hard split by query type, so the graph is never cluttered with all 11 lines at once.
- Overall, the page failed to show the underlying narrative: query times are dropping dramatically across all query types.
	- The changes above helped clear things up, but I felt the story was still somewhat lost. So I added a new time series graph showing how average query time has dropped dramatically over time and drastically outperforms v2. It is simple to understand and makes for a powerful visual, given the drop from ~1,700 ms to ~200 ms. (Note: I understand these query types may not all be used at equal rates, so the real-world average query time could be quite different. The graph could be adjusted to reflect that with a weighted average or another aggregate metric, while still avoiding the original cluttered graph. Simplicity is paramount for understanding here.)

Methodology:
- Data reconstruction
	- First I needed the raw data, since one of my main points of confusion was the y-axis on the chart (speedup multiple). I created a new CSV by backing out the raw values from the speedup multiples, using the final v3 p90 figure to find each date's nightly test result in ms. From there I could visualize query times going down over time in a more effective way.
- Streamlit
	- I chose a Streamlit web app for its ability to visualize data well with interactive graphs in a simple way. It is also remarkably easy to deploy.
- Formatting (matching the website)
	- I included all of the classic turbopuffer colors, fonts, and formatting by building my own versions of the turbopuffer tables, boxes, and shadows. I also made a puffer GIF that I am pretty stoked on.
- Assembling graphs (calculations, etc.)
	- I manipulated the data using pandas DataFrames and created the visualizations with the Plotly Python package.
- Extras
	- Benchmark methodology
	- The data, added at the bottom
	- Dev log (articles omitted for simplicity)
	- Did not include the [FINISH THIS LINE]
- Published to GitHub and hosted on Streamlit Community Cloud.

Summary:
For a page aimed at driving traction to v3 in production and clearly showing its improvements, the original page fell flat. I improved the visuals and layout to clearly accomplish both goals: showing the improvements and driving traffic to the sales team.
