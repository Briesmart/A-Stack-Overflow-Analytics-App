"""Axis 3 - France vs. Europe"""
import streamlit as st

import analysis
import ui
from data import EUROPE, EXPERIENCE

st.set_page_config(page_title="France vs. Europe", page_icon="🇪🇺", layout="wide")
ui.sidebar(scope=False)  # this axis picks its own countries
min_n = st.session_state["min_n"]
st.title("Axis 3 · France vs. Europe")
st.write("For the same profile, how does pay in France compare with its neighbours?")

df, _ = ui.population("All countries")

with st.sidebar:
    st.header("Axis filters")
    family = st.multiselect("Role family", sorted(df["role_family"].dropna().unique()), placeholder="All")
    exp = st.multiselect("Experience", EXPERIENCE, placeholder="All")

options = sorted(df["country"].value_counts().loc[lambda s: s >= 50].index)
countries = st.multiselect("Countries", options, default=[c for c in EUROPE if c in options])
countries = list(dict.fromkeys(["France"] + countries))
df = df[df["country"].isin(countries)]
who = f"Respondents living in {len(countries)} selected countries, {ui.WHO}"
if family:
    df, who = df[df["role_family"].isin(family)], who + f" · {', '.join(family)}"
if exp:
    df, who = df[df["experience"].isin(exp)], who + f" · {', '.join(exp)}"

st.subheader("Median salary by country")
t = analysis.medians(df, ["country", "year"], min_n).sort_values("median", ascending=False)
ui.show(ui.bars(t, "country"), df, who, t)
st.caption("Same EUR conversion for all countries, no cost-of-living adjustment.")

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Gap with France (2026)")
    g = analysis.country_gap(df, 2026, min_n)
    ui.show(ui.gaps(g, "country", title="Country median vs. French median"), df[df["year"] == 2026], who, g)
with right:
    st.subheader("Change since 2025")
    if st.session_state["compare"]:
        ch = analysis.change(t, "country").merge(t[t["year"] == 2026][["country", "n"]])
        ui.show(ui.gaps(ch, "country", "change", "Median 2026 vs. 2025"), df, who, ch)
        st.caption("For non-euro countries, part of the change comes from exchange rates.")
    else:
        st.info("Turn on “Compare with 2025” in the sidebar.")
