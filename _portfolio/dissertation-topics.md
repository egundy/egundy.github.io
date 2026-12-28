---
title: "Do STEM dissertations cover a narrower set of topics?"
excerpt: "Topic models of 15,882 CUNY dissertation and thesis abstracts suggested that STEM was more focused than other fields. Most of that gap disappeared once the samples were the same size."
tools: "Python, natural language processing, topic modeling"
image: dissertation-topics.png
order: 5
collection: portfolio
---

**STEM looked more focused than other fields at first, but most of that gap came from unequal sample sizes.**

The natural sciences are often described as sharing methods, vocabulary, and problems. If that is true, STEM dissertations should cluster around fewer themes than dissertations in the humanities or social sciences. I tested this with the abstracts of CUNY Graduate Center dissertations and theses.

## Approach

* **Data:** 18,819 archive records, reduced to 15,882 usable abstracts after removing duplicates and empty or unclassifiable records. The archive is not public, so I share only summary results.
* **Cleaning:** I stripped leftover LaTeX from the abstracts, then lemmatized the words and removed uninformative ones.
* **Models:** A separate topic model (latent Dirichlet allocation) for each of the three fields, with 25 topics each.
* **Checks:** I refit the models on equal-sized samples, varied the number of topics, and compared the results with two measures that do not use topic models.

<figure class="chart">
  <img src="/images/projects/dissertation-topics.png" alt="Slope chart of the effective number of topics in each field. With all abstracts, Humanities has 21.2, Social Sciences 20.0, and STEM 17.8. With equal-sized samples, Social Sciences has 20.6, Humanities 20.1, and STEM 20.0.">
  <figcaption>A lower number means a field's abstracts concentrate in fewer topics. The STEM gap nearly closes when each field has 4,734 abstracts.</figcaption>
</figure>

## What I found

* With all abstracts, STEM behaved as if it had 17.8 equally common topics, compared with 20.0 for the social sciences and 21.2 for the humanities. With equal-sized samples, all three were between 20.0 and 20.6.
* Individual STEM abstracts were slightly more focused, and the difference was statistically significant (p < 0.001). The effect was negligible in size (Cliff's delta of about 0.08).
* STEM topics were the most distinct from one another. STEM looks more like a set of separate subfields than a single consensus.

## Limits

Each model was run once with light training, so small differences may be noise. Sorting programs into three fields also took judgment, and I used a large language model to help build that list.

**Tools:** Python (gensim, NLTK, pandas, SciPy, Plotly)
