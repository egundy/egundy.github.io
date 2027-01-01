---
layout: single
title: "Resume"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

[Download as PDF](/files/evan_gunderson_resume.pdf){: .btn}

## Education

* **M.S. in Quantitative Methods in the Social Sciences**, CUNY Graduate Center. GPA 4.0. Expected January 2027.
* **B.A. in Sociology and Political Science**, University of Minnesota Duluth. GPA 3.81. May 2024.

## Skills

* **Tools:** Python (pandas, scikit-learn, statsmodels, NLTK, Selenium), R (tidyverse, ggplot2, fixest), Excel, SPSS, QGIS
* **Methods:** Regression, difference-in-differences, random forests, clustering, cross-validation, survey weighting, missing-data imputation, topic modeling, web scraping, data visualization

## Research experience

**Research Collaborator**, University of Minnesota Duluth, August 2022 to May 2024

* Modeled belief in the American Dream with logistic regression on nationally representative survey data, and co-authored the resulting article in *The Sociological Quarterly*.
* Secured access to a private higher education dataset, merged it with federal data in Python, and analyzed 20 years of change in diversity language. Co-authored the article in *Sociological Forum*.
* Built a Python scraper that collected more than 2,000 news articles, then used topic modeling and sentiment analysis to track shifts in how outlets framed diversity.

## Talks and presentations

{% for talk in site.talks reversed %}* [{{ talk.title }}]({{ talk.url }}). {{ talk.type }}, {{ talk.venue }}, {{ talk.location }}, {{ talk.date | date: "%B %Y" }}.
{% endfor %}
## Leadership and additional experience

* **Teaching Assistant**, Introduction to Sociology, University of Minnesota Duluth, fall 2022 and fall 2023
* **Treasurer**, Criminology and Sociology Club, University of Minnesota Duluth, August 2022 to May 2024
* **Volunteer Restorative Justice Circle Member**, Men as Peacemakers, June to August 2023
* Invited peer reviewer, *Sociological Forum*
* Robert Franz Sociology Scholarship, and Dean's List

See also my [projects](/portfolio/) and [publications](/publications/), and a [map of my talks](/talks/).
