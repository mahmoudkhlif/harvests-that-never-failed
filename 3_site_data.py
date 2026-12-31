"""Write data.js, the small data file behind the interactive page."""
import runpy

import numpy as np
import pandas as pd

A = runpy.run_path("2_analysis.py")
big, two, now, known = A["big"], A["two"].copy(), A["now"].set_index("iso"), A["known"]
years = range(1961, 2025, 3)

# one line per country: reported share every third year (0 to 9, x for no data),
# then collapses per 1,000 reported years, reported years, the same for filled-in years,
# share not official in 2020-24 (per 1,000), undernourished people (hundred thousands)
share = (1 - big.groupby(["iso", "year"]).not_official.mean()).unstack()
two["fall"] = (two.change < np.log(.8)).astype(float)
falls = two.groupby(["iso", "guess"]).fall.agg(["mean", "size"]).unstack()
lines = []
for iso in share.index:
    s = "".join("x" if np.isnan(v) else str(min(9, int(v * 9.999))) for v in share.loc[iso, years])
    row = [iso, s]
    for g in (0, 1):
        n = falls["size"].get(g, {}).get(iso, np.nan)
        row += ["-", "0"] if np.isnan(n) else [str(round(falls["mean"][g][iso] * 1000)), str(int(n))]
    people = now.people.get(iso, np.nan)
    row += [str(round(now.silence.get(iso, 0) * 1000)), "-" if np.isnan(people) else str(round(people / 1e5))]
    lines.append(" ".join(row))

# eight pairs for the game, drawn at random: the same crop, once reported and once filled in
z = big[big.year.between(1995, 2019) & (big["median"] >= 10000)]
s = z.groupby("series").agg(n=("value", "size"), low=("value", "min"), guess=("guess", "mean"),
                            other=("not_official", "mean"), crop=("item_code", "first"),
                            name=("item", "first"), area=("area", "first")).reset_index()
s = s[(s.n == 25) & (s.low > 0)]
filled, reported = s[s.guess == 1], s[s.other == 0]
rng = np.random.default_rng(2026)
crops = [c for c in filled.crop.unique() if (reported.crop == c).any()]
quiz = []
for c in rng.choice(crops, 8, replace=False):
    for pool, tag in ((filled, "G"), (reported, "R")):
        pool = pool[pool.crop == c]
        t = pool.iloc[rng.integers(len(pool))]
        v = z[z.series == t["series"]].sort_values("year").value
        quiz.append("|".join([tag, t["name"], t["area"], " ".join(str(round(x)) for x in v / v.mean() * 100)]))

with open("data.js", "w", encoding="utf-8") as out:
    out.write("const COUNTRIES = `" + "\n".join(lines) + "`;\nconst QUIZ = `" + "\n".join(quiz) + "`;\n")
