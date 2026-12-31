# The harvests that never failed

When a country does not report its harvest, the United Nations fills in a number. This repository compares the filled-in harvests with the reported ones, for 158 crops in 209 countries and territories from 1961 to 2024. The filled-in harvests almost never fail.

**[Open the interactive page](https://mahmoudkhlif.github.io/harvests-that-never-failed/)**

![Two maps of the world's crop figures: every figure, and only those from an official source](map.png)

## Findings

- **35% of the UN's 515,370 crop figures have no official source.** They were estimated, imputed or taken from another agency.
- **Reported harvests collapse in 13.3% of years.** Estimated ones do in 3.5% and imputed ones in 1.7%. A collapse is a fall of 20% or more.
- **Drought disappears.** In a drought year, reported cereal harvests fall by 6.8%. Filled-in ones change by 0.7%, which cannot be told apart from zero.
- **Nobody seems to be hiding it.** Drought does not make governments stop reporting. The filling-in alone removes the disasters.
- **The least known places look the safest.** In the 70 countries where most figures are not official, harvests collapse in 7.6% of years according to the file, against 11.8% elsewhere. In the years they did report, the rates were 12.7% and 13.4%.

![Change in cereal harvests around a drought year, reported against filled in](drought.png)

## Interpreting these numbers

FAO marks the source of every figure and says that it imputes the gaps. The finding concerns what the filled-in values do to anyone who uses the file to measure risk. Totals are barely affected, because 97% of the world's cereal by weight has been officially reported since 2020.

The result holds for falls of 10%, 20%, 30% and 50%, in every decade, for cereals, for crops above 100,000 tonnes, and when each crop is compared only with itself. See [`robustness.csv`](robustness.csv).

Four limits matter:

1. Reported figures can also be wrong. "Reported" means official, and official does not mean correct.
2. If filled-in years were as risky as the reported years of the same crop, about 8,400 collapses are missing (95% interval 7,600 to 9,200). The US figures suggest a somewhat smaller gap.
3. The comparison with US figures covers 213 harvests in 31 countries.
4. National rainfall over a calendar year is a rough measure of drought.

## Theory

I expected to find governments hiding bad harvests, because a file that politely fills every gap removes the penalty for silence. [`THEORY.md`](THEORY.md) sets out that model and a duller rival in which silence is innocent. The rival makes a prediction with no free parameter: the file should keep exactly the reported share of drought's true effect. That share is 0.72 for all crops and 0.87 for cereals. The data give 0.76 and 0.91.

## Methodology

1. **Harvests.** All crop production figures in FAOSTAT with a harvested area. Totals such as "Cereals, primary" are removed, because FAO always marks them as estimates. So is the China total, which double counts its parts.
2. **Source.** FAO's flag: official (A), estimated (E), imputed (I), external (X). "Filled in" means E or I.
3. **Change.** The logarithm of this year's harvest over last year's, for crops with a median of at least 1,000 tonnes, when both years have the same source. In the drought regressions it is capped at −1 and +1.
4. **Same crop, same country.** A regression of collapse on source with a fixed effect for each crop in each country, using crops that have both kinds of year.
5. **Drought.** National yearly rainfall more than one standard deviation below its own 21-year centred average. The regression has fixed effects for each crop in each country and for each year.
6. **Silence.** The share of a country's crops without an official figure, on drought, with country and year fixed effects.
7. **Second source.** USDA wheat and maize, for crops above 20,000 tonnes, matched by country and year.
8. **Standard errors** are clustered by country throughout.

## Files

| Path | Contents |
|---|---|
| `1_download.py` | Downloads the sources and writes tidy files to `source-data/` |
| `2_analysis.py` | Produces every number, in the CSV files below |
| `3_site_data.py` | Produces the data behind the page |
| `results.csv` | All estimates, standard errors and sample sizes |
| `falls_by_source.csv` | Collapses and jumps by source of the figure |
| `robustness.csv` | Other thresholds, decades and groups of crops |
| `flags_by_year.csv` | Number of figures by source and year |
| `countries_2020_2024.csv` | Share not official and undernourished people, by country |
| `index.html`, `page.js`, `map.js`, `data.js` | The interactive page |

To reproduce, run the scripts in order. The first one creates a `source-data/` folder on your computer:

```
pip install -r requirements.txt
python 1_download.py
python 2_analysis.py
python 3_site_data.py
```

## Related work

Hollyer, Rosendorff and Vreeland use gaps in World Bank data to measure how open governments are. Anderson and co-authors ([2024](https://doi.org/10.1038/s41467-024-51555-8)) remove imputed and suspiciously smooth values before forecasting crop failures. Jehn and co-authors ([2026](https://doi.org/10.5194/esd-17-151-2026)) use the same UN file to find each country's largest harvest shock.

## Sources

- FAO, [FAOSTAT Crops and livestock products](https://www.fao.org/faostat/en/#data/QCL), CC BY 4.0
- US Department of Agriculture, [Production, Supply and Distribution](https://apps.fas.usda.gov/psdonline/)
- Climatic Research Unit rainfall, from the [World Bank Climate Change Knowledge Portal](https://climateknowledgeportal.worldbank.org/)
- V-Dem democracy index, UCDP conflict deaths and FAO undernourishment, from [Our World in Data](https://ourworldindata.org/)

Code: MIT licence. Author: Mohamed Mahmoud Khlif.
