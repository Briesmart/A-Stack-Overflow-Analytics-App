"""Statistics shown in the app. Pure pandas, no Streamlit.
We always use medians: salaries are skewed and the sample is made of volunteers."""
import pandas as pd

from data import EUROPE


def medians(df, by, min_n=20, order=None):
    """Median, quartiles and number of respondents per group. Small groups are removed."""
    by = [by] if isinstance(by, str) else by
    t = (df.dropna(subset=by).groupby(by)["salary"]
         .agg(n="size", median="median", q1=lambda s: s.quantile(.25), q3=lambda s: s.quantile(.75))
         .reset_index())
    t = t[t["n"] >= min_n]
    if order:
        t = t.set_index(by[0]).loc[[o for o in order if o in set(t[by[0]])]].reset_index()
    return t


def gap(group, reference):
    return (group / reference - 1) * 100


# ---- main dashboard
def headline(df):
    fr = df[df["country"] == "France"]
    peers = df[df["country"].isin(EUROPE) & (df["country"] != "France") & (df["year"] == 2026)]
    fr26, fr25 = fr[fr["year"] == 2026]["salary"], fr[fr["year"] == 2025]["salary"]
    return {
        "median": fr26.median(), "n": len(fr26), "q1": fr26.quantile(.25), "q3": fr26.quantile(.75),
        "median_2025": fr25.median(), "n_2025": len(fr25),
        "change": gap(fr26.median(), fr25.median()),
        "peers": peers["salary"].median(), "n_peers": len(peers),
        "gap_peers": gap(fr26.median(), peers["salary"].median()),
    }


LEVERS = [
    ("Senior IC vs. IC", "ic_pm_detail", "Individual contributor in a senior or staff-level role", "Individual contributor"),
    ("Manager vs. IC", "ic_pm", "People manager", "Individual contributor"),
    ("16-20 yrs vs. 3-5 yrs experience", "experience", "16-20 yrs", "3-5 yrs"),
    ("Remote vs. in-person", "work_setting", "Remote", "In-person"),
    ("Freelance vs. employed", "employment", "Independent contractor, freelancer, or self-employed", "Employed"),
    ("Uses AI vs. no AI", "ai", "Uses AI", "No AI"),
    ("10,000+ employees vs. < 20", "org_size", "10,000 or more employees", "Less than 20 employees"),
]


def levers(df, min_n=20):
    """Gap between the median of a group and its reference group (one year, one country)."""
    rows = []
    for label, col, group, ref in LEVERS:
        g, r = df[df[col] == group]["salary"], df[df[col] == ref]["salary"]
        if len(g) >= min_n and len(r) >= min_n:
            rows.append({"lever": label, "gap": gap(g.median(), r.median()), "n": len(g), "n_reference": len(r)})
    return pd.DataFrame(rows).sort_values("gap")


# ---- axis 3: countries
def country_gap(df, year=2026, min_n=20):
    t = medians(df[df["year"] == year], "country", min_n)
    france = t.loc[t["country"] == "France", "median"]
    if france.empty:
        return t.iloc[0:0]
    t["gap"] = gap(t["median"], france.iloc[0])
    return t[t["country"] != "France"].sort_values("gap")


def change(table, key):
    """Median 2026 vs. 2025 for each group of a medians(df, [key, 'year']) table."""
    wide = table.pivot(index=key, columns="year", values="median").dropna()
    if wide.empty or 2025 not in wide or 2026 not in wide:
        return pd.DataFrame(columns=[key, "change"])
    return wide.assign(change=gap(wide[2026], wide[2025])).reset_index().sort_values("change")


# ---- axis 5: languages
def languages(df, min_n=20, top=15):
    """Median pay of the users of each language compared with everyone who answered."""
    d = df.dropna(subset=["languages"])
    long = d.assign(language=d["languages"].str.split(";")).explode("language")
    t = medians(long, "language", min_n).sort_values("n", ascending=False).head(top)
    t["gap"] = gap(t["median"], d["salary"].median())
    return t.sort_values("gap")
