"""Axis 5 - Skills, education & AI"""
import streamlit as st

import analysis
import ui
from data import EXPERIENCE

st.set_page_config(page_title="Skills & AI", page_icon="🧠", layout="wide")
ui.sidebar()
min_n = st.session_state["min_n"]
st.title("Axis 5 · Skills, education & AI")
st.write("Do programming languages, degrees or AI tools go with a higher salary?")

df, who = ui.population()

with st.sidebar:
    st.header("Axis filters")
    exp = st.multiselect("Experience", EXPERIENCE, placeholder="All")
    year = st.radio("Year for languages", ui.years(), horizontal=True)
    top = st.slider("Languages shown", 5, 30, 15)
if exp:
    df, who = df[df["experience"].isin(exp)], who + f" · {', '.join(exp)}"

languages, education, ai = st.tabs(["Languages", "Education", "AI tools"])

with languages:
    st.subheader("Salary of each language's users vs. everyone")
    d = df[df["year"] == year].dropna(subset=["languages"])
    t = analysis.languages(d, min_n, top)
    ui.show(ui.gaps(t, "language", title="Median of the language's users vs. median of everyone"), d, who, t)
    st.caption("A respondent who uses several languages counts in each of them.")

with education:
    st.subheader("Median salary by highest degree")
    t = analysis.medians(df, ["education", "year"], min_n).sort_values("median", ascending=False)
    ui.show(ui.bars(t, "education"), df.dropna(subset=["education"]), who, t)

with ai:
    st.subheader("Median salary of AI users vs. non-users")
    t = analysis.medians(df, ["ai", "year"], min_n)
    ui.show(ui.bars(t, "ai"), df.dropna(subset=["ai"]), who, t)
    st.caption("2025 and 2026 ask different AI questions: see HARMONISATION.md. "
               "An association, not a cause: use the experience filter to compare similar profiles.")
