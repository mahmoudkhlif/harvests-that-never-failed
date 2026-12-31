"""Compare reported and filled-in harvests. Reads source-data/, writes the result files."""
import json
import numpy as np
import pandas as pd

SRC, OUT = "source-data/", ""
CEREALS = [15, 27, 44, 56, 75, 79, 83, 92, 94, 97, 103, 108]
results = []


def save(name, estimate, se=np.nan, n=np.nan, countries=np.nan):
    results.append((name, estimate, se, n, countries))


def fit(d, y, xs, fe):
    """Least squares with fixed effects, standard errors clustered by country."""
    d = d.dropna(subset=[y] + xs)
    m = d[[y] + xs].astype(float)
    for _ in range(25):
        for f in fe:
            m = m - m.groupby(d[f]).transform("mean")
    X, Y = m[xs].values, m[y].values
    inv = np.linalg.inv(X.T @ X)
    b = inv @ X.T @ Y
    s = pd.DataFrame(X * (Y - X @ b)[:, None]).groupby(d.iso.values).sum().values
    G = len(s)
    se = np.sqrt(np.diag(inv @ (s.T @ s) @ inv) * G / (G - 1))
    return b, se, len(d), G


def run(name, d, y, xs, fe):
    b, se, n, G = fit(d, y, xs, fe)
    for x, bi, si in zip(xs, b, se):
        save(f"{name} | {x}", bi, si, n, G)


# ---- harvests -------------------------------------------------------------
iso = pd.read_csv(SRC + "country_codes.csv").set_index("area_code").iso
f = pd.read_csv(SRC + "faostat_crops.csv", low_memory=False)
f = f[f.area_code != 351]                       # China total double counts its parts
f = f[f.item_code < 1700]                       # codes from 1700 are totals, not crops
crops = f[f.element == 5312].item_code.unique()  # items with a harvested area
f = f[(f.element == 5510) & f.item_code.isin(crops) & (f.year <= 2024)]
f["iso"] = f.area_code.map(iso)
f = f.sort_values(["area_code", "item_code", "year"])
f["series"] = f.area_code.astype(str) + "_" + f.item_code.astype(str)
g = f.groupby("series")
f["prev_flag"], prev = g.flag.shift(), g.value.shift()
ok = (g.year.diff() == 1) & (f.value > 0) & (prev > 0)
f["change"] = np.where(ok, np.log(f.value.where(f.value > 0) / prev.where(prev > 0)), np.nan)
f["median"] = g.value.transform("median")
f["guess"] = f.flag.isin(["E", "I"]).astype(float)
f["not_official"] = f.flag.isin(["E", "I", "X"]).astype(float)
known = f[f.flag.isin(["A", "E", "I", "X"])]
save("records", len(known)); save("share official", (known.flag == "A").mean())
for k in "EIX":
    save(f"share {k}", (known.flag == k).mean())
known.groupby(["year", "flag"]).size().unstack(fill_value=0).to_csv(OUT + "flags_by_year.csv")

big = known[known["median"] >= 1000]             # crops of at least 1,000 tonnes
w = big[(big.flag == big.prev_flag) & big.change.notna()].copy()
w["fall"] = (w.change < np.log(.8)).astype(float)
w["jump"] = (w.change > np.log(1.25)).astype(float)
w["capped"] = w.change.clip(-1, 1)
w.groupby("flag").agg(years=("fall", "size"), fall=("fall", "mean"), jump=("jump", "mean"),
                      same=("change", lambda x: (x.abs() < 1e-9).mean())).round(4).to_csv(OUT + "falls_by_source.csv")

# ---- the same crop in the same country, reported against filled in --------
two = w[w.flag.isin(["A", "E", "I"])]
checks = {f"fall of {t:.0%}": (two.change < np.log(1 - t)).groupby(two.flag).mean() for t in (.1, .2, .3, .5)}
checks |= {f"{d}s": x.groupby("flag").fall.mean() for d, x in two.groupby(two.year // 10 * 10)}
checks["cereals"] = two[two.item_code.isin(CEREALS)].groupby("flag").fall.mean()
checks["crops above 100,000 tonnes"] = two[two["median"] >= 1e5].groupby("flag").fall.mean()
pd.DataFrame(checks).T.round(4).to_csv(OUT + "robustness.csv", index_label="check")
gone = var = 0
for k, name in [("E", "estimated"), ("I", "imputed")]:
    d = two[two.flag.isin(["A", k])]
    d = d[d.groupby("series").flag.transform("nunique") == 2].copy()
    d["x"] = (d.flag == k).astype(float)
    b, se, n, G = fit(d, "fall", ["x"], ["series"])
    save(f"within crop: fall, {name}", b[0], se[0], n, G)
    save(f"within crop: reported base, {name}", d[d.x == 0].fall.mean())
    m = (two.flag == k).sum()
    gone -= b[0] * m; var += (se[0] * m) ** 2
save("collapses missing", gone, np.sqrt(var), two.guess.sum())

# ---- weather --------------------------------------------------------------
def climate(k):
    j = json.load(open(SRC + f"{k}.json"))["data"]
    return pd.DataFrame([(c, int(y[:4]), v) for c, s in j.items() for y, v in s.items()],
                        columns=["iso", "year", k])

rain = climate("pr").replace(-999, np.nan).dropna()
rain = rain[rain.year >= 1950].sort_values(["iso", "year"])
def standardise(x):
    d = x - x.rolling(21, center=True, min_periods=11).mean()
    return d / d.std()
rain["z"] = rain.groupby("iso").pr.transform(standardise)
rain["dry"] = (rain.z < -1).astype(float)
for k in (-2, -1, 1, 2):
    rain[f"dry{k:+d}"] = rain.groupby("iso").dry.shift(k)   # +1: drought was last year
rain = rain.drop(columns="pr")
w = w.merge(rain, on=["iso", "year"]).dropna(subset=["z"])
FE = ["series", "year"]
lags = ["dry-2", "dry-1", "dry", "dry+1", "dry+2"]
for s, d in [("cereals", w[w.item_code.isin(CEREALS)]), ("all crops", w)]:
    a, e = d[d.flag == "A"], d[d.guess == 1]
    for nm, q in [("reported", a), ("guessed", e), ("everything", d)]:
        run(f"drought, {s}, {nm}", q, "capped", ["dry"], FE)
        run(f"drought timing, {s}, {nm}", q, "capped", lags, FE)
    for k, nm in [("E", "estimated"), ("I", "imputed")]:
        run(f"drought, {s}, {nm}", d[d.flag == k], "capped", ["dry"], FE)
    q = pd.concat([a, e]).copy()
    q["dry x guess"] = q.dry * q.guess
    run(f"gap, {s}", q, "capped", ["dry", "guess", "dry x guess"], FE)
    q["own"] = q.series + "_" + q.dry.astype(str)
    run(f"gap, own drought response, {s}", q, "capped", ["guess", "dry x guess"], ["own", "year"])
    q = q[q.year >= 1990]
    run(f"gap, from 1990, {s}", q, "capped", ["dry", "guess", "dry x guess"], FE)

# ---- do governments go quiet after a bad year? ----------------------------
b = big.copy()
b["left"] = b.not_official.where((b.prev_flag == "A") & (b.groupby("series").year.diff() == 1))
cy = b.groupby(["iso", "year"]).agg(silence=("not_official", "mean"), quits=("left", "mean")).reset_index()
r = b[(b.flag == "A") & (b.prev_flag == "A")].groupby(["iso", "year"]).change.median().rename("growth").reset_index()
dem = pd.read_csv(SRC + "democracy.csv").iloc[:, 1:4].set_axis(["iso", "year", "democracy"], axis=1)
war = pd.read_csv(SRC + "conflict.csv").iloc[:, 1:4].set_axis(["iso", "year", "deaths"], axis=1)
cy = cy.merge(rain, how="left").merge(r, how="left").merge(dem.dropna(), how="left").merge(war.dropna(), how="left")
cy["war"] = (cy.deaths.fillna(0) >= 1000).astype(float).where(cy.year >= 1989)
cy["dry+1"] = cy["dry+1"].astype(float)
save("silence, mean", cy.silence.mean())
for y in ["silence", "quits"]:
    run(f"{y}", cy, y, ["dry", "dry+1"], ["iso", "year"])
    run(f"{y}, with politics", cy, y, ["dry", "war", "democracy"], ["iso", "year"])
run("harvest, country median", cy, "growth", ["dry"], ["iso", "year"])

# ---- a second witness: USDA wheat and maize --------------------------------
u = pd.read_csv(SRC + "usda_wheat_maize.csv").sort_values(["iso", "item_code", "year"])
h = u.groupby(["iso", "item_code"])
u["usda"] = np.where((h.year.diff() == 1) & (u.production > 0) & (h.production.shift() > 0),
                     np.log(u.production.where(u.production > 0) / h.production.shift().replace(0, np.nan)), np.nan)
v = known[known["median"] >= 20000]
v = v[(v.flag == v.prev_flag) & v.change.notna()].merge(u[["iso", "item_code", "year", "usda"]].dropna())
for nm, q in [("reported", v[v.flag == "A"]), ("guessed", v[v.guess == 1])]:
    save(f"witness, {nm}: UN collapse rate", (q.change < np.log(.8)).mean(), n=len(q), countries=q.iso.nunique())
    save(f"witness, {nm}: USDA collapse rate", (q.usda < np.log(.8)).mean(), n=len(q))
    save(f"witness, {nm}: correlation", q.change.corr(q.usda), n=len(q))
q = v[v.guess == 1]
rng, ids = np.random.default_rng(1), q.iso.unique()
parts = {i: x for i, x in q.groupby("iso")}
gap = []
for _ in range(2000):
    s = pd.concat([parts[i] for i in rng.choice(ids, len(ids))])
    gap.append((s.usda < np.log(.8)).mean() - (s.change < np.log(.8)).mean())
save("witness, guessed: gap, 5th percentile", np.quantile(gap, .05))
save("witness, guessed: gap, 95th percentile", np.quantile(gap, .95))

# ---- today ----------------------------------------------------------------
now = cy[cy.year.between(2020, 2024)].groupby("iso").silence.mean().rename("silence").reset_index()
un = pd.read_csv(SRC + "undernourished.csv").iloc[:, 1:4].set_axis(["iso", "year", "people"], axis=1).dropna()
un = un[un.iso.str.len() == 3].sort_values("year").groupby("iso").tail(1)
now = now.merge(un[["iso", "people"]], how="left")
now.round(3).to_csv(OUT + "countries_2020_2024.csv", index=False)
save("hungry people, all", now.people.sum())
save("hungry people, most figures not official", now[now.silence > .5].people.sum(), n=(now.silence > .5).sum())

pd.DataFrame(results, columns=["result", "estimate", "std_error", "n", "countries"]).round(4).to_csv(OUT + "results.csv", index=False)
