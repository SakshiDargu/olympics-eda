# Olympics Data Analysis (1896–2016)

Exploratory data analysis (EDA) on **120 years of Olympic history** to study:

- Medal counts by country
- Gender participation over decades
- Which sports dominate which countries
- Most decorated athletes

## Dataset

Source: Kaggle — *120 years of Olympic history: athletes and results*

## Project Structure

olympics-eda/
├─ data/
│ ├─ raw/ # downloaded CSVs (gitignored)
│ └─ processed/ # cleaned datasets
├─ notebooks/
├─ reports/
│ └─ figures/
├─ src/
├─ README.md
├─ requirements.txt
├─ .gitignore
└─ LICENSE


## Quickstart

### 1) Setup environment
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
