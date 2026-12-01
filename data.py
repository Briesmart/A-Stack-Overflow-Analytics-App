"""Load the 2026 and 2025 surveys, harmonise them and build the salary population.
No Streamlit here. The harmonisation rules are explained in HARMONISATION.md."""
import urllib.request
from pathlib import Path

import pandas as pd

RAW = Path(__file__).parent / "data" / "raw"
BASE = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"
URLS = {
    2026: f"{BASE}/2026/survey_results_public.csv",
    2025: f"{BASE}/2025/results.csv",
}

# raw column name in each year -> common name
COLUMNS = {
    2026: {"Country": "country", "Employment": "employment", "Age": "age", "Education": "education",
           "WorkExp": "work_exp", "Role": "role", "ICorPM": "ic_pm", "WorkSetting": "work_setting",
           "OrgSize": "org_size", "Industry": "industry", "Currency": "currency", "Compensation": "comp_local",
           "ConvertedCompYearly": "comp_usd", "AISelect": "ai", "LanguagesHaveWorkedWith": "languages"},
    2025: {"Country": "country", "Employment": "employment", "Age": "age", "EdLevel": "education",
           "WorkExp": "work_exp", "DevType": "role", "ICorPM": "ic_pm", "RemoteWork": "work_setting",
           "OrgSize": "org_size", "Industry": "industry", "Currency": "currency", "CompTotal": "comp_local",
           "ConvertedCompYearly": "comp_usd", "AISelect": "ai", "LanguageHaveWorkedWith": "languages"},
}

ROLE_RENAMED_2025 = {
    "Other (please specify):": "Other",
    "UX, Research Ops or UI design professional": "UX, research, or UI design professional",
    "Founder, technology or otherwise": "Founder or entrepreneur",
}
ROLE_FAMILIES = {
    "Software developer": ["Developer, full-stack", "Developer, back-end", "Developer, front-end",
                           "Developer, desktop or enterprise applications", "Developer, mobile",
                           "Developer, embedded applications or devices", "Developer, game or graphics",
                           "Developer, QA or test", "Software engineer"],
    "Architecture & infra": ["Architect, software or solutions", "DevOps engineer or professional",
                             "Cloud infrastructure engineer", "Site reliability engineer", "Platform engineer",
                             "System administrator", "Database administrator or engineer",
                             "Cybersecurity or InfoSec professional"],
    "Data & AI": ["AI/ML engineer", "Developer, AI apps or physical AI", "Data engineer", "Data scientist",
                  "Data or business analyst", "Applied scientist"],
    "Management": ["Engineering manager", "Senior executive (C-suite, VP, etc.)", "Founder or entrepreneur",
                   "Project manager", "Product manager"],
}
ROLE_TO_FAMILY = {role: fam for fam, roles in ROLE_FAMILIES.items() for role in roles}

# 2026 has 4 answers, 2025 only 2: "Both" counts as manager
IC_PM_2026 = {
    "Individual contributor": "Individual contributor",
    "Individual contributor in a senior or staff-level role": "Individual contributor",
    "People manager": "People manager",
    "Both people manager and individual contributor": "People manager",
}

EXPERIENCE = ["0-2 yrs", "3-5 yrs", "6-10 yrs", "11-15 yrs", "16-20 yrs", "21-30 yrs", "31+ yrs"]
WORKING = ["Employed", "Independent contractor, freelancer, or self-employed"]

EUROPE = ["France", "Germany", "United Kingdom", "Netherlands", "Spain",
          "Italy", "Belgium", "Switzerland", "Poland", "Portugal", "Sweden", "Austria", "Ireland"]


def download(year):
    path = RAW / f"results_{year}.csv"
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URLS[year], path)
    return path


def load_year(year):
    df = pd.read_csv(download(year), usecols=list(COLUMNS[year]), low_memory=False)
    df = df.rename(columns=COLUMNS[year])
    text = df.select_dtypes("object").columns
    df[text] = df[text].apply(lambda s: s.str.replace("’", "'").str.strip())
    df["year"] = year

    # Stack Overflow converts every answer to USD with one rate per year:
    # we recover it from the euro answers and convert back to EUR.
    eur = df["currency"].str.startswith("EUR", na=False) & (df["comp_local"] > 0)
    rate = (df.loc[eur, "comp_usd"] / df.loc[eur, "comp_local"]).median()
    df["salary"] = df["comp_usd"] / rate

    if year == 2025:
        df["role"] = df["role"].replace(ROLE_RENAMED_2025)
        df["industry"] = None  # industry lists differ too much between years: 2026 only
        df["ai"] = df["ai"].map(lambda a: a if pd.isna(a) else ("Uses AI" if a.startswith("Yes") else "No AI"))
    else:
        df["ic_pm_detail"] = df["ic_pm"]
        df["ic_pm"] = df["ic_pm"].map(IC_PM_2026)
        df["ai"] = df["ai"].map(lambda a: a if pd.isna(a) else ("No AI" if a == "I don't use AI tools" else "Uses AI"))

    df["role_family"] = df["role"].map(ROLE_TO_FAMILY).fillna("Other roles")
    df.loc[df["role"].isna() | df["role"].isin(["Student", "Retired"]), "role_family"] = None
    df["experience"] = pd.cut(df["work_exp"], [0, 2, 5, 10, 15, 20, 30, 100], labels=EXPERIENCE,
                              include_lowest=True).astype(str).replace("nan", None)
    df["country"] = df["country"].replace({"United Kingdom of Great Britain and Northern Ireland": "United Kingdom"})
    return df.drop(columns=["currency", "comp_local", "comp_usd"])


def salary_population(df):
    """Employed or freelance, with a salary, between €5k and €1M, without the 1% extremes of each country/year."""
    df = df[df["employment"].isin(WORKING) & df["salary"].between(5_000, 1_000_000)]
    group = df.groupby(["year", "country"])["salary"]
    keep = df["salary"].between(group.transform("quantile", 0.01), group.transform("quantile", 0.99))
    return df[keep]


def load():
    survey = pd.concat([load_year(2026), load_year(2025)], ignore_index=True)
    return salary_population(survey)
