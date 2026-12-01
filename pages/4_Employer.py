"""Axis 4 - Employer & work setting"""
import streamlit as st

import analysis
import ui
from data import EXPERIENCE

st.set_page_config(page_title="Employer & work setting", page_icon="🏢", layout="wide")
ui.sidebar()
min_n = st.session_state["min_n"]
st.title("Axis 4 · Employer & work setting")
st.write("Do company size, industry, remote work or freelancing change pay?")

df, who = ui.population()

with st.sidebar:
    st.header("Axis filters")
    exp = st.multiselect("Experience", EXPERIENCE, placeholder="All")
    family = st.multiselect("Role family", sorted(df["role_family"].dropna().unique()), placeholder="All")
if exp:
    df, who = df[df["experience"].isin(exp)], who + f" · {', '.join(exp)}"
if family:
    df, who = df[df["role_family"].isin(family)], who + f" · {', '.join(family)}"

DIMENSIONS = {
    "Company size": ("org_size", ["Just me - I am a freelancer, sole proprietor, etc.", "Less than 20 employees",
                                  "20 to 99 employees", "100 to 499 employees", "500 to 999 employees",
                                  "1,000 to 4,999 employees", "5,000 to 9,999 employees", "10,000 or more employees"]),
    "Work setting": ("work_setting", ["Remote", "Your choice (very flexible, you can come in when you want or just as needed)",
                                      "Hybrid (some in-person, leans heavy to flexibility)",
                                      "Hybrid (some remote, leans heavy to in-person)", "In-person"]),
    "Employment status": ("employment", None),
    "Industry (2026 only)": ("industry", None),
}
choice = st.radio("Compare by", list(DIMENSIONS), horizontal=True)
col, order = DIMENSIONS[choice]

st.subheader(f"Median salary by {choice.lower()}")
t = analysis.medians(df, [col, "year"], min_n, order=order)
if order is None:
    t = t.sort_values("median", ascending=False)
ui.show(ui.bars(t, col), df.dropna(subset=[col]), who, t)

st.subheader("Gap with the overall median (2026)")
d = df[df["year"] == 2026]
g = analysis.medians(d, col, min_n)
g["gap"] = analysis.gap(g["median"], d["salary"].median())
ui.show(ui.gaps(g.sort_values("gap"), col, title="Group median vs. median of everyone"), d, who, g)
