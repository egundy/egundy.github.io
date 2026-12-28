---
title: "Four applied problems: prices, admissions, A/B testing, and stroke risk"
excerpt: "One notebook, four common business and health questions: home price regression, admissions classification, a Bayesian A/B test, and stroke prediction with rare cases."
tools: "Python, scikit-learn, statsmodels"
image: bayes-ab.png
order: 7
collection: portfolio
---

This notebook works through four problems from start to finish, with the code, the diagnostics, and a plain explanation of each result.

[Read the full notebook](/files/adv_data.html){: .btn}

## Home prices

A regression on 2,930 home sales in Ames, Iowa explains 79% of the variation in sale prices. Each additional 1,000 square feet is associated with a 44.6% higher price, with the other variables held constant.

## Graduate admissions

A logistic regression predicts admission from test scores, grades, and the prestige of the applicant's college. I recommend a lower cutoff (0.35), so that fewer qualified applicants are missed.

## A/B testing

<figure class="chart">
  <img src="/images/projects/bayes-ab.png" alt="Chart from the notebook showing the Bayesian A/B test: the prior and the updated estimate of the conversion rate.">
  <figcaption>Updating an expected conversion rate with test data.</figcaption>
</figure>

A Bayesian model updates an expected conversion rate of 20% to 28.8% after 45 conversions in 150 visits, and the notebook explains how its interval differs from a standard confidence interval.

## Stroke prediction

Only 4.9% of patients in this dataset had a stroke, so overall accuracy is misleading. I compared three classifiers and recommend the decision tree, which catches 67% of strokes at the cost of more false alarms.

**Tools:** Python (pandas, scikit-learn, statsmodels, SciPy, seaborn)
