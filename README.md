# Developer pay in France — Stack Overflow Survey 2026

Streamlit app on the **Stack Overflow Developer Survey 2026** (compared with 2025).
Theme: **salaries** · Sponsor: **Apec**.

**Message:** French respondents earn a median of **€55k a year in 2026**, the same as in 2025,
and about **24% less** than respondents in the other European countries. Inside France, pay grows
mostly with **experience and responsibility**.

> Respondents are volunteers who answered an online survey: the figures describe them, not all developers.

## Run the app

```bash
pip install -r requirements.txt
streamlit run Home.py
```

The first run downloads the two surveys (~260 MB) into `data/` (not committed) and takes about a minute.

## Pages

| Page | Question | Owner |
|---|---|---|
| Home | Main dashboard: the message for Apec | everyone |
| 1 · Experience | How does pay grow over a career? | member 1 |
| 2 · Roles | Which jobs and levels of responsibility pay most? | member 2 |
| 3 · France vs. Europe | Same profile, different country | member 3 |
| 4 · Employer | Company size, industry, remote work, freelance | member 4 |
| 5 · Skills & AI | Languages, degrees, AI tools | member 5 |

Under every chart: who the respondents are, which year, and how many.

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — files, data flow, cache, session state
- [HARMONISATION.md](HARMONISATION.md) — how 2025 answers are matched to 2026
- [notebooks/exploration.ipynb](notebooks/exploration.ipynb) — our exploration of the data

## Data

[StackExchange/Survey archive](https://github.com/StackExchange/Survey/tree/main/packages/archive) —
2026 `survey_results_public.csv`, 2025 `results.csv`. Official results: [survey.stackoverflow.co/2026](https://survey.stackoverflow.co/2026).
