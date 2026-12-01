"""Axis 1 - Experience & career"""
import plotly.express as px
import streamlit as st

import analysis
import ui
from data import EXPERIENCE

st.set_page_config(page_title="Experience & career", page_icon="📈", layout="wide")
ui.sidebar()
min_n = st.session_state["min_n"]
st.title("Axis 1 · Experience & career")
st.write("How does pay grow over a career, and has the curve moved since 2025?")

df, who = ui.population()

with st.sidebar:
    st.header("Axis filters")
    families = st.multiselect("Role family", sorted(df["role_family"].dropna().unique()), placeholder="All")
    level = st.multiselect("Responsibility", ["Individual contributor", "People manager"], placeholder="All")
if families:
    df, who = df[df["role_family"].isin(families)], who + f" · {', '.join(families)}"
if level:
    df, who = df[df["ic_pm"].isin(level)], who + f" · {', '.join(level)}"

axis = st.radio("Career measured by", ["Experience", "Age"], horizontal=True)
if axis == "Experience":
    col, order = "experience", EXPERIENCE
else:
    col, order = "age", sorted(df["age"].dropna().unique())
    order = [a for a in order if a != "Prefer not to say"]

st.subheader("Median salary along the career")
t = analysis.medians(df, [col, "year"], min_n, order=order)
ui.show(ui.line(t, col, axis), df.dropna(subset=[col]), who, t)

st.subheader("Spread of salaries at each step")
d = df.dropna(subset=[col])
d = d[d[col].isin(t[col])]
fig = px.box(d, x=col, y="salary", color=d["year"].astype(str), points=False,
                category_orders={col: [o for o in order if o in set(d[col])], "color": ["2026", "2025"]},
                color_discrete_map={str(k): v for k, v in ui.COLORS.items()}, height=420)
fig.update_yaxes(title="Salary (EUR)", tickprefix="€", tickformat="~s")
fig.update_xaxes(title=None)
ui.show(fig, d, who)
