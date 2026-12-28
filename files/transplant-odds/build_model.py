"""Fit the model behind the "Are you a transplant?" tool.

A multinomial logistic regression of where New York City adults (25 or older) were born:
New York State, another US state, or outside the 50 states and DC. Uses the 2022, 2023, and
2024 American Community Survey records in data/ipums/cities.parquet (IPUMS USA), with
person weights. People living in dorms and other group quarters are left out, because they
have no answer for owning or renting.

Race and ethnicity and household income are optional in the tool, so four versions are fitted:
with both, with either one, and with neither. The page runs the saved coefficients in the browser.

A second model covers transplants only, and estimates which state they were born in. Home state
cannot go in the first model, because it is the answer: anyone born in Ohio is a transplant.

The survey does not ask where a person's parents were born, so parents are not in the model.

Usage: python build_model.py <project folder> <output folder>
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

YEARS = [2022, 2023, 2024]
KNOTS = [35, 45, 55, 70]
RACES = ["white", "black", "hispanic", "asian", "other"]
SCHOOL = ["hs", "somecollege", "ba", "grad"]
BOROUGHS = {5: "bronx", 47: "brooklyn", 61: "manhattan", 81: "queens", 85: "statenisland"}
AGE_BANDS = [25, 35, 45, 55, 65, 75]
INCOMES = ["under50", "50to100", "100to150", "150to250", "over250"]    # thousands of 2024 dollars
INCOME_CUTS = [50_000, 100_000, 150_000, 250_000]
TO_2024_DOLLARS = {2022: 1.0719, 2023: 1.0295, 2024: 1.0}              # Consumer Price Index, yearly average
MIN_STATE_RECORDS = 100    # fewer sampled transplants than this: no estimate for a home state
FOLDS = 5


def load(path):
    cols = ["YEAR", "SERIAL", "CITY", "COUNTYFIP", "OWNERSHP", "HHINCOME", "SEX", "AGE", "BPL", "RACE", "HISPAN", "EDUC", "PERWT"]
    d = pd.read_parquet(path, columns=cols)
    d = d[(d.CITY == "New York") & d.YEAR.isin(YEARS) & (d.AGE >= 25) & d.OWNERSHP.isin([1, 2])].copy()
    d["born"] = np.select([d.BPL == 36, d.BPL.between(1, 56)], [0, 1], 2)
    d["race"] = np.select([d.HISPAN.between(1, 4), d.RACE == 1, d.RACE == 2, d.RACE.between(4, 6)],
                          ["hispanic", "white", "black", "asian"], "other")
    d["school"] = np.select([d.EDUC <= 6, d.EDUC < 10, d.EDUC == 10], SCHOOL[:3], "grad")
    d["borough"] = d.COUNTYFIP.map(BOROUGHS)
    d["home"] = np.where(d.OWNERSHP == 1, "own", "rent")
    dollars = d.HHINCOME.astype(float) * d.YEAR.map(TO_2024_DOLLARS).astype(float)
    d["income"] = np.array(INCOMES)[np.searchsorted(INCOME_CUTS, dollars, side="right")]
    d["sex"] = np.where(d.SEX == 2, "woman", "man")
    d["household"] = d.YEAR.astype(str) + "-" + d.SERIAL.astype(str)
    return d


def features(d, with_race, with_income):
    """Columns named "a" or "a:b". The page rebuilds "a:b" by multiplying a and b."""
    age = d.AGE.astype(float).clip(25, 85)
    f = {"age": (age - 50) / 10}
    for k in KNOTS:
        f[f"age{k}"] = (age - k).clip(lower=0) / 10
    blocks = {"age": list(f)}
    groups = {"school": SCHOOL[1:], "borough": list(BOROUGHS.values())[1:], "home": ["own"], "sex": ["woman"]}
    pairs = [("age", "school"), ("school", "borough"), ("home", "borough"), ("age", "sex")]
    if with_race:
        groups["race"] = RACES[1:]
        pairs += [("race", "school"), ("age", "race"), ("borough", "race")]
    if with_income:
        groups["income"] = INCOMES[1:]
        pairs += [("income", "home"), ("income", "school"), ("income", "borough")]
    if with_race and with_income:
        pairs += [("income", "race")]
    for col, levels in groups.items():
        blocks[col] = levels
        for level in levels:
            f[level] = (d[col] == level).astype(float)
    for a, b in pairs:
        for x in blocks[a]:
            for y in blocks[b]:
                f[f"{x}:{y}"] = f[x] * f[y]
    return pd.DataFrame(f)


def fit(X, y, weight, C=10):
    return LogisticRegression(C=C, max_iter=2000, tol=1e-3).fit(X, y, sample_weight=weight / weight.mean())


def held_out(X, y, weight, household, C=10):
    """Predictions for each person from a model that never saw their household."""
    p = np.zeros((len(y), y.nunique()))
    for train, test in GroupKFold(FOLDS).split(X, y, household):
        p[test] = fit(X.iloc[train], y.iloc[train], weight.iloc[train], C).predict_proba(X.iloc[test])
    return p


def evaluate(X, d):
    p = held_out(X, d.born, d.PERWT, d.household)
    w, y = d.PERWT, (d.born == 1)
    tenth = pd.qcut(p[:, 1], 10, labels=False, duplicates="drop")
    gap = max(abs(np.average(p[tenth == k, 1], weights=w[tenth == k]) - np.average(y[tenth == k], weights=w[tenth == k]))
              for k in np.unique(tenth))
    base = np.array([w[d.born == k].sum() for k in range(3)]) / w.sum()
    return {"log_loss": round(log_loss(d.born, p, sample_weight=w), 3),
            "log_loss_no_model": round(float(-(base * np.log(base)).sum()), 3),
            "auc_other_state": round(roc_auc_score(y, p[:, 1], sample_weight=w), 3),
            "largest_calibration_gap": round(float(gap), 3)}


def odds_model(job):
    """Fit and test one version of the first model."""
    d, name, with_race, with_income = job
    X = features(d, with_race, with_income)
    m = fit(X, d.born, d.PERWT)
    coef = m.coef_ - m.coef_[0]                  # log odds against being born in New York State
    const = m.intercept_ - m.intercept_[0]
    saved = {"intercept": const[1:].round(4).tolist(),
             "coef": {c: coef[1:, i].round(4).tolist() for i, c in enumerate(X.columns)}}
    return name, saved, evaluate(X, d)


def home_features(d):
    """Main effects only, because most states have a few hundred people."""
    X = features(d, True, True)
    return X[[c for c in X.columns if ":" not in c]]


def home_state_model(d):
    """Among transplants, the chance of each birth state. States with few records are grouped."""
    t = d[d.born == 1]
    counts = t.BPL.value_counts()
    state = t.BPL.where(t.BPL.map(counts) >= MIN_STATE_RECORDS, 0).astype(int)
    X = home_features(t)
    m = fit(X, state, t.PERWT, C=0.02)
    p = held_out(X, state, t.PERWT, t.household, C=0.02)
    share = t.PERWT.groupby(state).sum() / t.PERWT.sum()
    test = {"log_loss": round(log_loss(state, p, sample_weight=t.PERWT), 4),
            "log_loss_no_model": round(float(-(share * np.log(share)).sum()), 4)}
    saved = {"states": [f"{s:02d}" for s in m.classes_], "average": share.round(5).tolist(),
             "intercept": m.intercept_.round(4).tolist(),
             "coef": {c: m.coef_[:, i].round(4).tolist() for i, c in enumerate(X.columns)},
             "people": int(round(t.PERWT.sum() / len(YEARS), -3)),
             # Used to average over an answer that a visitor leaves out.
             "mix": {k: (t.PERWT.groupby(t[k]).sum() / t.PERWT.sum()).round(4).to_dict() for k in ["race", "income", "sex"]}}
    return saved, test


def sample_sizes(d):
    """People sharing each set of answers, as one flat list, so the page can say when that is few."""
    levels = [AGE_BANDS, RACES, SCHOOL, list(BOROUGHS.values()), ["rent", "own"], INCOMES, ["man", "woman"]]
    cols = [pd.cut(d.AGE, AGE_BANDS + [200], right=False, labels=AGE_BANDS).astype(int),
            d.race, d.school, d.borough, d.home, d.income, d.sex]
    index = np.zeros(len(d), dtype=int)
    for col, level in zip(cols, levels):
        index = index * len(level) + col.map({v: i for i, v in enumerate(level)}).to_numpy()
    return {"levels": levels, "counts": np.bincount(index, minlength=int(np.prod([len(v) for v in levels]))).tolist()}


if __name__ == "__main__":
    project, out = Path(sys.argv[1]), Path(sys.argv[2])
    d = load(project / "data/ipums/cities.parquet")
    average = [round(float(d.PERWT[d.born == k].sum() / d.PERWT.sum()), 4) for k in range(3)]
    result = {"knots": KNOTS, "average": average, "n": len(d), "models": {}, "sampled": sample_sizes(d)}
    versions = [("race+income", True, True), ("race", True, False), ("income", False, True), ("none", False, False)]
    with ProcessPoolExecutor(4) as pool:
        for name, saved, test in pool.map(odds_model, [(d, *v) for v in versions]):
            result["models"][name] = saved
            print(name, len(saved["coef"]), "terms", test, flush=True)
    result["home"], test = home_state_model(d)
    print("home state", len(result["home"]["states"]), "groups", test)
    (out / "model.json").write_text(json.dumps(result, separators=(",", ":")))
    print("people", len(d), "born in NY, other state, elsewhere:", average)
