---
title: "Did Black enrollment fall after the affirmative action ruling?"
excerpt: "After the 2023 Supreme Court ruling, the Black share of first-year students at 28 selective private universities fell by an estimated 1.7 percentage points, about one-fifth."
tools: "R, Python, difference-in-differences"
image: enrollment-trends.png
order: 1
collection: portfolio
---

**An estimated drop of 1.7 percentage points, or about 21%, in the first admissions cycle after the ruling.**

In June 2023, the Supreme Court ended race-conscious college admissions. I estimated what happened to the Black share of first-time, full-time students at 28 highly selective private universities the following year.

<figure class="chart">
  <img src="/images/projects/enrollment-trends.png" alt="Line chart. The Black share of first-year students at 28 selective private universities is near 8 percent from 2021 to 2023, then falls to about 6 percent in 2024. At nine comparison public universities it stays between about 3 and 4 percent.">
  <figcaption>Black share of first-year students at the 28 private universities and at nine selective public universities in states that had already banned affirmative action.</figcaption>
</figure>

## Approach

The ruling applied to every college at once, so I needed a comparison group for which it changed nothing. Public universities in states that had already banned race-conscious admissions serve that role.

* **Data:** Seven years of federal enrollment and admissions records (IPEDS, fall 2018 to fall 2024), built into one school-by-year panel in Python.
* **Main estimate:** Synthetic difference-in-differences, which weights 44 comparison schools so that their earlier trend matches the private universities. The estimate is -1.7 percentage points (standard error 0.5).
* **Cross-check:** A standard difference-in-differences model on 2021 to 2023 gives -1.8 points.

## Are the results certain?

<figure class="chart">
  <img src="/images/projects/enrollment-event-study.png" alt="Event study chart with 95 percent confidence intervals. Estimates for 2021 and 2022 are close to zero. The 2024 estimate is about minus 1.75 percentage points, and its interval excludes zero. Estimates for 2018 to 2020 are below zero.">
  <figcaption>Gap between the two groups in each year, relative to 2023, with 95% confidence intervals.</figcaption>
</figure>

* The result holds when any single university is left out, with estimates from -1.6 to -1.9 points.
* The gap between the groups also shifted once, in 2021. This is why I lead with the synthetic estimate, which handles that shift better than the standard model by weighting each year by importance.
* More students stopped reporting their race in 2024. If every one of those additional students were Black, the estimated drop would disappear. About 71% of them would need to be Black to erase it.
* There is only one year of data after the ruling, and the 2024 figures are provisional.

**Tools:** R (fixest), Python (pandas), IPEDS
