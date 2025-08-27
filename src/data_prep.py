# src/data_prep.py
import os
import sys
import pandas as pd

RAW_DIR = "data/raw"
PROC_DIR = "data/processed"
os.makedirs(PROC_DIR, exist_ok=True)

athletes_fp = os.path.join(RAW_DIR, "athlete_events.csv")
noc_fp = os.path.join(RAW_DIR, "noc_regions.csv")

def fail(msg):
    print("ERROR:", msg)
    sys.exit(1)

# --- Check inputs ---
if not os.path.exists(athletes_fp):
    fail(f"Missing {athletes_fp} — download from Kaggle and put it there.")
if not os.path.exists(noc_fp):
    fail(f"Missing {noc_fp} — download from Kaggle and put it there.")

# --- Load ---
print("Loading CSVs...")
ath = pd.read_csv(athletes_fp)
noc = pd.read_csv(noc_fp)

# --- Keep relevant columns + safe copy ---
cols = ["ID","Name","Sex","Age","Height","Weight","Team","NOC","Games","Year","Season","City","Sport","Event","Medal"]
ath = ath.loc[:, [c for c in cols if c in ath.columns]].copy()

# --- Basic cleaning & types ---
# Drop rows with missing Year or ID (these are required)
ath = ath.dropna(subset=["Year", "ID"])
# Ensure integer types where possible
ath["Year"] = ath["Year"].astype(int)
ath["ID"] = ath["ID"].astype(int)

# Standardize Sex values
if "Sex" in ath.columns:
    ath["Sex"] = ath["Sex"].astype(str).str.upper().str.strip()
else:
    ath["Sex"] = pd.NA

# Normalize Medal column: keep Gold/Silver/Bronze or NaN
if "Medal" in ath.columns:
    ath["Medal"] = ath["Medal"].where(ath["Medal"].notna(), None)

# Merge NOC -> region (if noc file has region column)
noc = noc.rename(columns={c: c.strip() for c in noc.columns})
# common noc file has 'NOC' and 'region' columns; normalize to 'Region'
if "region" in noc.columns:
    noc = noc.rename(columns={"region": "Region"})
if "Region" not in noc.columns and "region" in noc.columns:
    noc = noc.rename(columns={"region": "Region"})

# Merge; if Region missing for an NOC, fall back to Team column later
ath = ath.merge(noc[["NOC","Region"]].drop_duplicates(), on="NOC", how="left")

# If Region is missing, try to use Team as fallback (Team often contains readable name)
ath["Region"] = ath["Region"].fillna(ath["Team"])

# Add decade column
ath["Decade"] = (ath["Year"] // 10) * 10

# Medal flag
ath["WonMedal"] = ath["Medal"].notna()

# Optionally keep only Summer (uncomment if you want only Summer)
# ath = ath[ath["Season"] == "Summer"]

# --- 1) Medal counts by country (NOC) ---
medals_by_country = (
    ath[ath["WonMedal"]]
    .groupby(["NOC","Region"], dropna=False)["Medal"]
    .count()
    .reset_index(name="TotalMedals")
    .sort_values("TotalMedals", ascending=False)
)
medals_by_country.to_csv(os.path.join(PROC_DIR, "medals_by_country.csv"), index=False)

# --- 2) Gender participation over decades (unique athletes) ---
gender_by_decade = (
    ath.dropna(subset=["ID", "Sex"])
    .groupby(["Decade","Sex"])["ID"]
    .nunique()
    .reset_index(name="UniqueAthletes")
    .sort_values(["Decade","Sex"])
)
gender_by_decade.to_csv(os.path.join(PROC_DIR, "gender_by_decade.csv"), index=False)

# --- 3) Sports dominance by country (medals per sport × NOC) ---
sport_noc_medals = (
    ath[ath["WonMedal"]]
    .groupby(["Sport","NOC","Region"])["Medal"]
    .count()
    .reset_index(name="TotalMedals")
)
sport_noc_medals.to_csv(os.path.join(PROC_DIR, "sport_noc_medals.csv"), index=False)

top_per_sport = (
    sport_noc_medals.sort_values(["Sport","TotalMedals"], ascending=[True, False])
    .groupby("Sport")
    .head(1)
    .reset_index(drop=True)
    .rename(columns={"NOC":"TopNOC","Region":"TopRegion","TotalMedals":"TopMedals"})
)
top_per_sport.to_csv(os.path.join(PROC_DIR, "sports_dominance.csv"), index=False)

# --- 4) Most decorated athletes ---
top_athletes = (
    ath[ath["WonMedal"]]
    .groupby(["Name","NOC","Region"])["Medal"]
    .count()
    .reset_index(name="TotalMedals")
    .sort_values("TotalMedals", ascending=False)
)
top_athletes.to_csv(os.path.join(PROC_DIR, "top_athletes.csv"), index=False)

# --- Extra: row counts summary ---
print("Wrote processed files to:", PROC_DIR)
print("Counts:")
print(" - medals_by_country:", len(medals_by_country))
print(" - gender_by_decade:", len(gender_by_decade))
print(" - sport_noc_medals:", len(sport_noc_medals))
print(" - sports_dominance:", len(top_per_sport))
print(" - top_athletes:", len(top_athletes))
