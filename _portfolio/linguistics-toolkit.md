---
title: "A command-line toolkit for analyzing text"
excerpt: "A menu-driven Python program with eight text tasks, from word frequencies to sentence parsing. It was the final project for my undergraduate course in Python for linguistics."
tools: "Python, spaCy, NLTK, JavaScript"
image: dependency-parse.png
order: 9
collection: portfolio
---

**One Python program that runs eight text-analysis tasks from a simple menu.**

I built this in 2022 as the final project for an undergraduate course in Python for linguistics.

<figure class="chart">
  <iframe src="/files/linguistics-toolkit/" title="Text toolkit with six tasks to try" loading="lazy"></iframe>
  <figcaption>Try six of the tasks here. <a href="/files/linguistics-toolkit/">Open the toolkit on its own page</a>, or <a href="/files/linguistics-toolkit/linguistics_toolkit.py" download>download the Python program</a>.</figcaption>
</figure>

I updated the program in 2026 to run on current versions of its libraries, and made this web version of it. The two tasks that read Wikipedia are only in the Python program.

<figure class="chart">
  <img src="/images/projects/dependency-parse.png" alt="Dependency diagram of the sentence John believes that Mary loves him. Arrows link each verb to its subject and object.">
  <figcaption>The program's diagram of how the words in a sentence depend on one another.</figcaption>
</figure>

## What it does

* **Reads documents:** Extracts text from a PDF, cleans it, and saves a word-frequency list as JSON.
* **Searches a novel:** Uses a text pattern to look for possible similes in *Pride and Prejudice*.
* **Finds names on a web page:** Collects the text of Wikipedia's linguistics article and ranks the people it mentions.
* **Parses sentences:** Diagrams how words relate, and splits a sentence into noun, verb, and prepositional phrases.
* **Handles simple text tasks:** Corrects capitalization and checks for palindromes.

**Tools:** Python (spaCy, NLTK, Beautiful Soup, PyPDF2, pandas)
