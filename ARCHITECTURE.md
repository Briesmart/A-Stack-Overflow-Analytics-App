# Architecture

## Files

| File | Role | Streamlit? |
|---|---|---|
| `data.py` | download the CSVs, harmonise 2025/2026, build the salary population | no |
| `analysis.py` | statistics: medians per group, headline figures, gaps, languages | no |
| `ui.py` | cache, shared filters (sidebar), charts and the population caption | yes |
| `Home.py` | main dashboard (message for Apec) | yes |
| `pages/1_Experience.py` … `pages/5_Skills_and_AI.py` | one page per axis, with its own filters | yes |

The analysis (`data.py`, `analysis.py`) never imports Streamlit: it can be used from the notebook.

## Features

| Feature | Where |
|---|---|
| Download + harmonisation | `data.download()`, `data.load_year()` |
| Salary population | `data.salary_population()` |
| Medians per group | `analysis.medians()` |
| Main dashboard figures | `analysis.headline()`, `analysis.levers()` → `Home.py` |
| Axis 1 · Experience | `analysis.medians()` → `pages/1_Experience.py` |
| Axis 2 · Roles | `analysis.medians()` → `pages/2_Roles.py` |
| Axis 3 · France vs. Europe | `analysis.country_gap()`, `analysis.change()` → `pages/3_France_vs_Europe.py` |
| Axis 4 · Employer | `analysis.medians()`, `analysis.gap()` → `pages/4_Employer.py` |
| Axis 5 · Skills & AI | `analysis.languages()`, `analysis.medians()` → `pages/5_Skills_and_AI.py` |
| Population under each chart | `ui.show()` |
| Shared filters | `ui.sidebar()`, `ui.population()` |

## Data flow

```
GitHub archive (CSV 2026 + 2025)
   │  data.download()            → data/raw/*.csv (first run only)
   ▼
data.load_year(year)             → same columns and answers for both years, salary in EUR
   ▼
data.salary_population()         → employed or freelance, with a salary, outliers removed
   ▼
ui.get_data()  @st.cache_data    → cached once
   ▼
ui.population() + axis filters   → France / European peers / all countries, chosen years
   ▼
analysis.*                       → small tables (median, Q1, Q3, n)
   ▼
ui.bars / ui.line / ui.gaps      → chart
ui.show()                        → chart + "Population: who · year · n" + data table
```

## Cache

`ui.get_data()` uses `@st.cache_data(persist="disk")`: the CSVs are read and harmonised once,
then reused by every page and kept on disk between restarts. Filtering and medians are recomputed
at each interaction (a few thousand rows, instant).

## Session state

| Key | Widget | Content |
|---|---|---|
| `scope` | sidebar *Population* | France, European peers or all countries |
| `compare` | sidebar *Compare with 2025* | add 2025 to the charts |
| `min_n` | sidebar slider | groups with fewer respondents are hidden |

Streamlit forgets widget values when you change page, so `ui.sidebar()` keeps them in these
permanent keys. The axis filters (role family, experience…) are local to each page.
