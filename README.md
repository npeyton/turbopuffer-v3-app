Turbopuffer v3 production page needed help.  I fixed it. 
Problem:
On my initial arrival to the v3 page, It was unclear as to what was being shown. From the wordy heading, to a confusing graph, I was quite lost.  I could see that these were some metrics about turbopuffer v3 but it was a bit difficult to understand. Only after reaching the third section did I realize that the page is illustrating speedup across query types. A large portion of my confusion was from the time series graph. The combination of a confusing y axis, and overall clutter made it hard to understand. Given my confusion I figured that the page could use a revamp. Here is my solution. 
Solution:
The v3 page aims to accomplish 2 things. The first is that turbopuffer v3 is now rolling out to production and that users can access it by contacting the team.  The second is that tpuff v3 is much faster than v2 across every query type. So I changed the text, visualisations and layout to better accomplish those 2 goals. I felt as though in the original the first point was lost in the lengthy text and the 2nd point illustrated in the graphs was done decently well but had a lot of room for improvement. My solution aims to tell the story of v3 using data more effectively. 
Design choices:
1. Header was too wordy. 
	1. I gave the page a clear concise and catchy title setting the main idea for the viewer, a brief explanation of that title. then immediately a flashy CTA button to present the best chance at getting users or potential users to reach out. 
2. The graph axis was confusing. 
	1. Using a speedup multiple with an inverted Y axis is quite confusing and a clunky way to show that speeds are going down. So to solve that problem I simply reverted to using time in ms on the y axis using a logistic scale. 
3. The graph was too busy. 
	- Part of the reason (id assume) why a speedup multiple was used as the Y axis was to keep everything on the same graph, however that only led to clutter. So I grouped the 11 dimensions into the 4 query types, and included a button, similar to the original, but with dynamic axes, and hard partition by query type so the graph is never cluttered with all 11 lines. 
4. Overall the page Failed to show the underlying narrative - query times are going down dramatically, across all query types. 
	- The above changes helped to clear things up but I felt as though the story was somewhat lost. Accordingly I opted to include a new time series graph that illustrated how the average query time has sped up dramatically over time, and drastically outperforms v2.  It is simple to understand, and provides a powerful visual given the drastic drop from ~1700 to ~200. (note I understand that these query types might not all be used at equal rates and that actual average query time is much different than this. That very well may be true however, this graph could be altered to reflect that using a weighted average or another aggregated metric to avoid relying on the original cluttered graph. The simplicity here is paramount for understanding. )
Methodology:
- Data regression. 
	- First I needed to access the raw data as one of the main points of my confusion was from the y axis on the chart (speedup multiple). I created a new CSV file from the multiples backing out the raw data from the end v3 p90 score to find each date's nightly test score in ms. From here I could visualize speeds going down over time in a more effective way. 
- Streamlit. 
	- I opted to use a streamlit web app for its ability to visualize data well, with interactive graphs in a simple manner. It is also remarkably easy to deploy. 
- Formatting (loading in from website)
	- I included all of the classic tpuff colors, fonts, and formatting options by making my own versions of the tpuff tables, boxes, and shadowing. I also made a puffer GIF that I am pretty stoked on. 
- Assembling Graphs (calculations etc.)
	- I manipulated the data using pandas data frames, and I created the visualizations for the app using the plotly python package. 
- Extras
	- Benchmark methodology
	- Added the data at bottom.
	- Dev log included (omitted the articles for simplicity 
	- Did not include the 
- Published to github and the page is hosted on Streamlit cloud. 
Summary
- For a page aimed at driving traction to the v3 tpuff production and showing the improvements clearly this page fell flat. I made improvements to the visuals and layout as a means of clearly accomplishing the two goals, to show the improvements and drive traffic to the sales team. 
