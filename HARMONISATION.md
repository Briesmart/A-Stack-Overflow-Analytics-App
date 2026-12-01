# Harmonisation 2025 ↔ 2026

Both years go through `data.load_year()`, which gives them the same columns and the same answers.
Anything we could not match is shown for 2026 only.

## Columns

| Common name | 2026 | 2025 | Rule |
|---|---|---|---|
| country, employment, age, org_size | same name | same name | same answers |
| education | `Education` | `EdLevel` | same answers (curly apostrophes `’` replaced by `'`) |
| work_exp | `WorkExp` | `WorkExp` | same question, in bands: 0-2, 3-5, 6-10, 11-15, 16-20, 21-30, 31+ years |
| work_setting | `WorkSetting` | `RemoteWork` | same 5 answers, column renamed |
| role | `Role` | `DevType` | 3 answers renamed (below) |
| ic_pm | `ICorPM` | `ICorPM` | 4 answers in 2026, 2 in 2025 (below) |
| salary | `ConvertedCompYearly` | `ConvertedCompYearly` | converted to EUR (below) |
| ai | `AISelect` | `AISelect` | different questions (below) |
| languages | `LanguagesHaveWorkedWith` | `LanguageHaveWorkedWith` | same labels; 7 languages new in 2026 |
| industry | `Industry` | — | lists too different: **2026 only** |

## Roles

Renamed in 2026: *Other (please specify):* → *Other*; *UX, Research Ops or UI design professional* →
*UX, research, or UI design professional*; *Founder, technology or otherwise* → *Founder or entrepreneur*.

Roles are grouped in 5 families (Software developer, Architecture & infra, Data & AI, Management,
Other roles) because France has few respondents per role. Some 2026-only roles (*Software engineer*,
*Site reliability engineer*, *Platform engineer*) fall in these families.

## Individual contributor / manager

| 2026 | Common |
|---|---|
| Individual contributor | Individual contributor |
| Individual contributor in a senior or staff-level role | Individual contributor |
| People manager | People manager |
| Both people manager and individual contributor | People manager |

2025 only had *Individual contributor* and *People manager*. The 4 detailed answers are shown for 2026 only.

## Salary

Both years ask for the total annual compensation before tax. Stack Overflow converts it to USD with
one rate per year. We recover this rate from the answers given in euros
(1.137 USD/EUR in 2026, 1.160 in 2025) and convert back to EUR. No inflation or cost-of-living adjustment.

Salary population: employed or freelance, salary between €5k and €1M, then without the lowest and
highest 1% of each country and year.

## AI

- 2025: *"Do you currently use AI tools in your development process?"* → *Yes, daily / weekly / monthly*, *No…*
- 2026: *"Do you currently use AI tools or AI agents in your role at work?"* → list of tools, or *I don't use AI tools*

Common answer: **Uses AI** (any *Yes* in 2025, at least one tool in 2026) or **No AI**. The two questions
are close but not identical, so the comparison is indicative.
