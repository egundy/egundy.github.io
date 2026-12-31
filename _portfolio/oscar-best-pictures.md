---
title: "What kinds of films win Best Picture?"
excerpt: "Clustering all 98 Best Picture winners by era, runtime, and cast size separates them into classics, modern films, and epics."
tools: "Python, scikit-learn, SPARQL, JavaScript"
image: oscar-clusters.png
order: 8
collection: portfolio
---

**Best Picture winners fall into three groups: classics, modern films, and large-scale epics from every era.**

I tried two clustering methods on a small dataset that most people already know: the 98 films that have won the Academy Award for Best Picture.

## Approach

* **Data:** Queried from Wikidata with SPARQL. I removed duplicate rows and corrected two runtimes that were stored in seconds instead of minutes.
* **Numeric features:** K-means on award year, release year, runtime, cast size, and number of countries, after standardizing each one.
* **Genres:** K-modes on 34 genre tags, a version of clustering made for categories.

<figure class="chart">
  <img src="/images/projects/oscar-clusters.png" alt="Scatter plot of 98 Best Picture winners by award year and runtime, in three clusters. Classics are mostly before 1980, modern films are from 1980 on, and epics such as Gone with the Wind, Lawrence of Arabia, Titanic, and Oppenheimer appear in every era with longer runtimes.">
  <figcaption>The three k-means clusters. The model used five features, and two are shown here.</figcaption>
</figure>

## Try it yourself

<figure class="chart chart--films">
  <iframe src="/files/oscar-clusters/" title="Interactive clustering of Best Picture winners" loading="lazy"></iframe>
  <figcaption>Choose what the films are grouped by, and how many groups to make. The groups are worked out again each time. It opens with the settings I used. <a href="/files/oscar-clusters/">Open it on its own page</a>.</figcaption>
</figure>

## What I found

* The 16 epics average 196 minutes and 54 listed cast members. The other two groups average under 130 minutes and about 20 cast members.
* Classics and modern films have nearly the same runtime. What separates them is their era.
* By genre, about half of the winners (52 of 98) fall into a general drama group. Smaller groups cover biography, romance, crime, and comedy drama.

## Limits

I chose three clusters because they were easier to interpret. A standard fit score slightly favored four, but the fourth held a single film. Cast size also reflects how thoroughly Wikidata editors listed each cast.

**Tools:** Python (scikit-learn, kmodes, pandas), SPARQL, Wikidata
