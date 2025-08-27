# src/viz.py
import os
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

PROC_DIR = "data/processed"
FIG_DIR = "reports/figures"
os.makedirs(FIG_DIR, exist_ok=True)

def savefig(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)

# 1) Top-20 countries by total medals
medals_fp = os.path.join(PROC_DIR, "medals_by_country.csv")
if os.path.exists(medals_fp):
    medals = pd.read_csv(medals_fp)
    top20 = medals.head(20)
    fig = plt.figure(figsize=(8,6))
    plt.barh(top20["Region"][::-1], top20["TotalMedals"][::-1])
    plt.title("Top 20 Countries by Total Olympic Medals")
    plt.xlabel("Total Medals"); plt.ylabel("Country/Region")
    out = os.path.join(FIG_DIR, "medals_top20_countries.png")
    savefig(fig, out)
    print("Saved:", out)
else:
    print("Missing:", medals_fp)

# 2) Gender participation over decades
gender_fp = os.path.join(PROC_DIR, "gender_by_decade.csv")
if os.path.exists(gender_fp):
    gender = pd.read_csv(gender_fp)
    pivot = gender.pivot(index="Decade", columns="Sex", values="UniqueAthletes").fillna(0)
    fig = plt.figure(figsize=(8,5))
    for sex in pivot.columns:
        plt.plot(pivot.index, pivot[sex], marker="o", label=sex)
    plt.title("Unique Athlete Participation by Gender Over Decades")
    plt.xlabel("Decade"); plt.ylabel("Unique Athletes")
    plt.legend()
    out = os.path.join(FIG_DIR, "gender_participation_decades.png")
    savefig(fig, out)
    print("Saved:", out)
else:
    print("Missing:", gender_fp)

# 3) Sports dominance heatmap-like chart (top 12 sports × top 12 countries)
sport_fp = os.path.join(PROC_DIR, "sport_noc_medals.csv")
if os.path.exists(sport_fp):
    sport_noc = pd.read_csv(sport_fp)
    top_sports = (sport_noc.groupby("Sport")["TotalMedals"].sum().nlargest(12)).index
    top_regions = (sport_noc.groupby("Region")["TotalMedals"].sum().nlargest(12)).index
    sub = sport_noc[sport_noc["Sport"].isin(top_sports) & sport_noc["Region"].isin(top_regions)]
    matrix = sub.pivot_table(index="Sport", columns="Region", values="TotalMedals", aggfunc="sum", fill_value=0)
    fig = plt.figure(figsize=(10,7))
    plt.imshow(matrix.values, aspect="auto")
    plt.title("Sports × Countries Medal Intensity (Top 12 × Top 12)")
    plt.xlabel("Country/Region"); plt.ylabel("Sport")
    plt.xticks(range(matrix.shape[1]), matrix.columns, rotation=90)
    plt.yticks(range(matrix.shape[0]), matrix.index)
    plt.colorbar(label="Total Medals")
    out = os.path.join(FIG_DIR, "sports_dominance_heatmap.png")
    savefig(fig, out)
    print("Saved:", out)
else:
    print("Missing:", sport_fp)

# 4) Most decorated athletes (top 15)
ath_fp = os.path.join(PROC_DIR, "top_athletes.csv")
if os.path.exists(ath_fp):
    athletes = pd.read_csv(ath_fp).head(15)
    labels = athletes["Name"] + " (" + athletes["NOC"] + ")"
    fig = plt.figure(figsize=(8,6))
    plt.barh(labels[::-1], athletes["TotalMedals"][::-1])
    plt.title("Most Decorated Athletes (Top 15)")
    plt.xlabel("Total Medals"); plt.ylabel("Athlete")
    out = os.path.join(FIG_DIR, "top_athletes_bar.png")
    savefig(fig, out)
    print("Saved:", out)
else:
    print("Missing:", ath_fp)
