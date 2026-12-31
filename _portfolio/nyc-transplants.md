---
title: "Is New York full of transplants?"
excerpt: "In 1970, 16% of New York City adults were born in another state. In 2024, it was 15%. What changed is who they are."
tools: "Python, Leaflet, logistic regression, census microdata"
image: transplants-cities.png
order: 2
collection: portfolio
---

**About one in seven New York City adults was born in another state, slightly fewer than in 1970.**

New Yorkers like to complain that the city is filling up with people from somewhere else in the country, referred to as "transplants." The stereotypical image of a transplant is that of the white college graduate. To see if these observations line up with the data, I used census records on about 4.9 million people to check whether this phenomenon is new, how New York compares with Los Angeles, Chicago, Boston, and Philadelphia, and where the transplants are coming from.

<figure class="chart chart--tall">
  <iframe src="/files/nyc-transplants-map/" title="Interactive maps of where transplants were born and which New York City neighborhoods they live in" loading="lazy"></iframe>
  <figcaption>Dots travel from the state where people were born to the city where they live now. Wider lines and more dots mean more people. Press Play to go from 1970 to 2024, or switch "Lines show" to recent moves into New York. "Neighborhoods" goes from 1990 to 2024. <a href="/files/nyc-transplants-map/">Open the map on its own page</a>.</figcaption>
</figure>

<figure class="chart">
  <img src="/images/projects/transplants-cities.png" alt="Line chart of the share of adults born in another state, 1970 to 2024. New York goes from 16 percent to 18 percent in 1980, 12 percent in 2005, and 15 percent in 2024. Los Angeles falls from 63 percent to 15 percent. In 2024, Chicago is at 19 percent, Philadelphia 23 percent, and Boston 25 percent.">
  <figcaption>Adults 25 and older born in another state, adjusted for age. Cities are defined by county. Boston has no data for 1980 or 1990.</figcaption>
</figure>

## What I found

* **The share of New Yorkers who are transplants is not new, but there is a recent rise.** It fell to 12.4% in 2005 and was back to 14.9% by 2024. Much of the rise since 2000 comes from people born in nearby states.
* **New York has fewer transplants than the other four cities.** It had the lowest share in every year I looked at, though it was about even with Boston in 1970 and Los Angeles in 2024.
* **The demographic characteristics of transplants have changed.** In 1970, 48% of the city's transplants were Black, and more than half were born in the South. By 2024, 61% were white and 16% were Black. The most common birth state went from South Carolina to New Jersey, and the number born in California grew from about 8,000 to about 95,000.
* **The stereotypical transplant is recent.** White college graduates were 13% of transplants in 1970 and 53% in 2024.
* **California has caught up with New Jersey.** From 2021 to 2024, about 13,000 adults a year moved to the city from each. In 1980, New Jersey sent about 23,000 over five years, and California sent about 14,000.
* **Transplants tend to cluster.** People born in other states make up 41% of adults in Greenwich Village, SoHo, and the Financial District, while only 3% in Elmhurst and Corona. The clusters have moved, too. In 1990, Harlem had the highest share, at 47%, and by 2022 to 2024 it was 23%. Over the same years, Williamsburg and Greenpoint went from 7% to 33%.
* **The bigger change in the city's makeup is immigration.** The share of adults born outside the United States went from 26% to 46%.

<figure class="chart">
  <img src="/images/projects/transplants-race.png" alt="Line chart of New York City transplants by race. White transplants go from 50 percent in 1970 to 42 percent in 1980 and 61 percent in 2024. Black transplants go from 48 percent in 1970 to 56 percent in 1980 and 16 percent in 2024.">
  <figcaption>Non-Hispanic white and Black adults as a share of the city's transplants.</figcaption>
</figure>

## Are you a transplant?

Pick your answers to see where New Yorkers like you were born.

<figure class="chart chart--odds">
  <iframe src="/files/transplant-odds/" title="Tool that estimates how many New Yorkers with your answers were born in another state" loading="lazy"></iframe>
  <figcaption>Estimates for groups of people, not a guess about you. <a href="/files/transplant-odds/">Open the tool on its own page</a>.</figcaption>
</figure>

The estimates come from a multinomial logistic regression, fitted to census records for about 141,000 adults in New York City from 2022 to 2024. I tested it on households it had not seen. When I sorted people into ten groups by predicted chance, the predicted and actual shares of transplants were within about two percentage points in every group. Small groups can be further off.

Age, education, borough, and race do most of the work. Adding income and gender barely improved the predictions. Home state uses a second model, because anyone born in another state is a transplant by definition. That model covers transplants only, and estimates how common each home state is among people with the same answers.

## Limits

* The census records a person's state of birth, not their city. Someone from Buffalo counts as a New Yorker, and someone from Jersey City counts as a transplant.
* It does not say exactly when people moved. Someone who arrived at age two still counts as a transplant.
* About 6% of the city's adults in 1970 had no state of birth on record, so I left them out. Counting all of them as transplants would put the 1970 share near 21%.
* The state of birth lines are not a record of moves. Someone born in Ohio who came to New York by way of Chicago is on the Ohio line.
* The recent moves come from two different questions. The 1980 to 2000 censuses asked where people lived five years earlier, and the yearly surveys since 2005 ask about one year earlier, so their totals can't be directly compared. I averaged the yearly surveys over four or five years. In 2022, some answers were withheld because of a collection error, so that period is slightly low.
* The survey does not ask where people's parents were born, so the tool can't account for having immigrant parents.
* The survey records only male or female, and leaves a blindspot regarding gender nonconforming people.
* The map leaves a state or neighborhood gray when there are too few people in the data.
* Neighborhoods start in 1990, because earlier records don't include them. They follow the census areas closest to community districts, whose borders shifted a little over time. A few districts are combined, and so are some survey years, such as 2005 and 2010.

**Tools:** Python (pandas, geopandas, statsmodels, scikit-learn), Leaflet, IPUMS USA, American Community Survey ([map data script](/files/nyc-transplants-map/build_data.py), [moves script](/files/nyc-transplants-map/get_moves.py), [model script](/files/transplant-odds/build_model.py))

**Data:** Steven Ruggles et al., IPUMS USA, Minneapolis, MN: IPUMS.
