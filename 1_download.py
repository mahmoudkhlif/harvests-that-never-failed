"""Download every source and write the tidy files used by 2_analysis.py to source-data/.

Raw files are kept in source-data/raw/ and are only downloaded once.
"""
import re
import shutil
import unicodedata
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAW = Path("source-data/raw")
RAW.mkdir(parents=True, exist_ok=True)
OWID = "https://ourworldindata.org/grapher/{}.csv?v=1&csvType=full&useColumnShortNames=true"
SOURCES = {
    "fao.zip": "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip",
    "usda.zip": "https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip",
    "pr.json": "https://cckpapi.worldbank.org/cckp/v1/cru-x0.5_timeseries_pr_timeseries_annual_1901-2023"
               "_mean_historical_cru_ts4.08_mean/all_countries?_format=json",
    "democracy.csv": OWID.format("liberal-democracy-index"),
    "conflict.csv": OWID.format("deaths-in-armed-conflicts-by-country"),
    "undernourished.csv": OWID.format("number-undernourished"),
}
for name, url in SOURCES.items():
    if not (RAW / name).exists():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as r, open(RAW / name, "wb") as out:
            shutil.copyfileobj(r, out)
for name in ["pr.json", "democracy.csv", "conflict.csv", "undernourished.csv"]:
    shutil.copy(RAW / name, Path("source-data") / name)

# UN crop file: production (5510) and area harvested (5312), countries only
keep = ["Area Code", "Area", "Item Code", "Item", "Element Code", "Year", "Value", "Flag"]
parts = []
with zipfile.ZipFile(RAW / "fao.zip") as z:
    big = next(n for n in z.namelist() if "All_Data" in n)
    with z.open(big) as f:
        for part in pd.read_csv(f, usecols=keep, chunksize=400_000, low_memory=False):
            parts.append(part[part["Element Code"].isin([5510, 5312]) & (part["Area Code"] < 5000)])
fao = pd.concat(parts)[keep]
fao.columns = ["area_code", "area", "item_code", "item", "element", "year", "value", "flag"]
fao.to_csv("source-data/faostat_crops.csv", index=False)

# country names to ISO codes
def key(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub("[^a-z]", "", s)

codes = {}
for name in ["undernourished.csv", "democracy.csv"]:
    d = pd.read_csv(RAW / name).iloc[:, :2].dropna().drop_duplicates()
    codes.update({key(a): b for a, b in d.values if len(b) == 3})
OTHER_NAMES = """China, mainland=CHN;Bolivia (Plurinational State of)=BOL;Brunei Darussalam=BRN;Cabo Verde=CPV
Congo=COG;Czechia=CZE;Democratic People's Republic of Korea=PRK;Democratic Republic of the Congo=COD
Iran (Islamic Republic of)=IRN;Lao People's Democratic Republic=LAO;Micronesia (Federated States of)=FSM
Netherlands (Kingdom of the)=NLD;Republic of Korea=KOR;Republic of Moldova=MDA;Russian Federation=RUS
Syrian Arab Republic=SYR;Timor-Leste=TLS;Türkiye=TUR;United Kingdom of Great Britain and Northern Ireland=GBR
United Republic of Tanzania=TZA;United States of America=USA;Venezuela (Bolivarian Republic of)=VEN;Viet Nam=VNM
China, Taiwan Province of=TWN;China, Hong Kong SAR=HKG;Puerto Rico=PRI;New Caledonia=NCL;Belize=BLZ;Samoa=WSM
Bahamas=BHS;Burma=MMR;Korea, North=PRK;Korea, South=KOR;Congo (Brazzaville)=COG;Congo (Kinshasa)=COD
Macedonia=MKD;Swaziland=SWZ;Gambia, The=GMB;Czech Republic=CZE;Turkey=TUR"""
for pair in OTHER_NAMES.replace("\n", ";").split(";"):
    a, b = pair.split("=")
    codes[key(a)] = b

areas = fao[["area_code", "area"]].drop_duplicates()
areas = areas[areas.area_code != 351]
areas["iso"] = areas.area.map(lambda x: codes.get(key(x)))
areas.dropna().to_csv("source-data/country_codes.csv", index=False)

# USDA wheat and maize production
with zipfile.ZipFile(RAW / "usda.zip") as z, z.open(z.namelist()[0]) as f:
    u = pd.read_csv(f)
u = u[(u.Attribute_Description == "Production") & u.Commodity_Code.isin([410000, 440000])].copy()
u["item_code"] = u.Commodity_Code.map({410000: 15, 440000: 56})
u["iso"] = u.Country_Name.map(lambda x: codes.get(key(x)))
u = u.dropna(subset=["iso"]).rename(columns={"Market_Year": "year", "Value": "production"})
u[["iso", "item_code", "year", "production"]].to_csv("source-data/usda_wheat_maize.csv", index=False)
