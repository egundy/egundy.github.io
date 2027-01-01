---
title: "Can clustering recover how experts rank countries?"
excerpt: "Clustering 137 countries on public data matched an expert classification 34% of the time with trade data alone, and 87% with features chosen from theory."
tools: "Python, scikit-learn, clustering"
image: clustering-ceiling.png
order: 4
collection: portfolio
---

**Choosing features by theory raised agreement with an expert classification from 34% to 87%.**

World systems researchers often sort countries into three tiers of the world economy: core, semi-periphery, and periphery. Those lists usually rely on expert judgment. I tested whether unsupervised machine learning could reach the same tiers from public data, and which kinds of data matter most.

## Approach

* **Data:** Trade, economic, and institutional indicators for 137 countries, mostly from the World Bank.
* **Models:** K-means, Ward's method, and Gaussian mixtures, each run on ten feature sets that stand for different theories.
* **Benchmark:** A published expert classification (Dunaway and Clelland 2017).
* **Ceiling:** I also trained logistic regression and random forest models on the expert labels with repeated cross-validation. This shows the best score each feature set could reach, about 88% to 89%.

<figure class="chart">
  <img src="/images/projects/clustering-ceiling.png" alt="Dot chart comparing clustering accuracy with a supervised ceiling for eleven feature sets. With trade data only, the best clustering reaches 52 percent against a 75 percent ceiling. With position plus institutions, it reaches 87 percent against an 88 percent ceiling. GDP per capita alone reaches 84 percent.">
  <figcaption>For each feature set, the best clustering result (teal) and the most a trained model could reach (red). "D&amp;C" is the expert classification.</figcaption>
</figure>

## See the groups come together

<figure class="chart chart--drift">
  <iframe src="/files/world-systems-drift/" title="Animated world map that pulls each group of countries into one landmass" loading="lazy"></iframe>
  <figcaption>Choose a group, and its countries drift together like continents. Land areas are to scale, but where a country sits inside a landmass doesn't mean anything. Gray countries had no trade data, had fewer than 1 million people, or couldn't be grouped. <a href="/files/world-systems-drift/">Open it on its own page</a>.</figcaption>
</figure>

## What I found

* K-means on trade data alone matched the experts for 34% of countries. It grouped countries by what they export, and not by rank.
* Adding measures of wealth and economic position raised agreement to 77%.
* Adding measures of who sets the rules in global institutions raised it to 87%, close to the ceiling.
* **A simple benchmark does nearly as well.** GDP per capita alone reaches 84%, partly because the experts used income to build their list.

**Tools:** Python (pandas, scikit-learn, geopandas), World Bank API
