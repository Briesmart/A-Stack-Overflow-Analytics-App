"""Axis 2 - Roles & responsibility"""
import plotly.express as px
import streamlit as st

import analysis
import ui
from data import EXPERIENCE

st.set_page_config(page_title="Roles & responsibility", page_icon="🧭", layout="wide")
ui.sidebar()
min_n = st.session_state["min_n"]
st.title("Axis 2 · Roles & responsibility")
st.write("Which jobs pay most, and how much is managing people worth?")

df, who = ui.population()

with st.sidebar:
    st.header("Axis filters")
    exp = st.multiselect("Experience", EXPERIENCE, placeholder="All")
if exp:
    df, who = df[df["experience"].isin(exp)], who + f" · {', '.join(exp)}"

detail = st.toggle("Detailed roles (few respondents per role in France)")
col = "role" if detail else "role_family"
st.subheader("Median salary by role")
t = analysis.medians(df, [col, "year"], min_n)
t = t.sort_values(["median"], ascending=False)
ui.show(ui.bars(t, col), df.dropna(subset=[col]), who, t)

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Level of responsibility (2026)")
    d = df[df["year"] == 2026]
    order = ["Individual contributor", "Individual contributor in a senior or staff-level role",
             "Both people manager and individual contributor", "People manager"]
    t = analysis.medians(d, ["ic_pm_detail", "year"], min_n, order=order)
    ui.show(ui.bars(t, "ic_pm_detail"), d.dropna(subset=["ic_pm_detail"]), who, t)
    st.caption("The four answers only exist in 2026 (2025 had two: see HARMONISATION.md).")

with right:
    st.subheader("Role family × experience (2026)")
    t = analysis.medians(d, ["role_family", "experience"], max(5, min_n // 2))
    grid = t.pivot(index="role_family", columns="experience", values="median")
    grid = grid[[e for e in EXPERIENCE if e in grid.columns]]
    fig = px.imshow(grid, text_auto=".3s", color_continuous_scale="Blues", aspect="auto", height=400,
                    labels={"color": "Median €", "x": "", "y": ""})
    ui.show(fig, d.dropna(subset=["role_family", "experience"]), who, t)
    st.caption("Empty cells: not enough respondents.")
