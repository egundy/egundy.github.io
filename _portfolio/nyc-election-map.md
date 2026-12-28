---
title: "Mapping New York City's vote from 2024 to 2025"
excerpt: "An interactive map of 4,264 election districts that puts the 2024 presidential vote and the 2025 mayoral vote on the same boundaries."
tools: "R, Python, spatial analysis, Leaflet"
image: nyc-election-map.png
order: 3
collection: portfolio
---

**56 of the city's 4,264 election districts were carried by Donald Trump in 2024 and by Zohran Mamdani in 2025.**

New York City redraws its election districts between elections, so results from two years cannot be compared directly. This project moves the 2024 presidential vote onto the 2025 boundaries, so that each district can be compared with itself.

<figure class="chart">
  <iframe src="/files/nyc-election-map/" title="Interactive map of New York City election districts" loading="lazy"></iframe>
  <figcaption>Choose a view above the map, and point to or tap a district for its votes. <a href="/files/nyc-election-map/">Open the map on its own page</a>.</figcaption>
</figure>

## Approach

1. **Collect.** I scraped district-level results from the NYC Board of Elections website with Python, using the Internet Archive for results that were no longer posted.
2. **Reallocate.** I overlaid the 4,345 districts from 2024 on the 4,264 districts from 2025 and divided each old district's votes among the new ones.
3. **Check.** The reallocated totals keep 99.5% of the original 2024 votes for the two major candidates.
4. **Map.** Parks and districts with very few votes are shown separately, so that they do not read as wins.

## What to keep in mind

* The 2024 numbers for each district are estimates, because the votes were moved between boundaries.
* The 2025 numbers are the unofficial count from election night.
* A district that changed hands does not show that individual voters switched. Turnout also differed between the two elections.

**Tools:** R (sf, leaflet), Python (BeautifulSoup, pandas)
