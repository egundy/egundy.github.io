---
layout: single
title: "Sitemap"
permalink: /sitemap/
author_profile: true
---

* [Home](/)
* [Projects](/portfolio/)
{% assign projects = site.portfolio | sort: "order" %}{% for p in projects %}  * [{{ p.title }}]({{ p.url }})
{% endfor %}* [Publications](/publications/)
{% for p in site.publications %}  * [{{ p.title }}]({{ p.url }})
{% endfor %}* [Talks](/talks/)
{% for p in site.talks %}  * [{{ p.title }}]({{ p.url }})
{% endfor %}* [Resume](/cv/)
