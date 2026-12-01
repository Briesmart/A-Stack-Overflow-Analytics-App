"""Streamlit helpers shared by all pages: cached data, shared filters, charts with their population."""
import plotly.express as px
import streamlit as st

import data

COLORS = {2026: "#2a78d6", 2025: "#eb6834"}
GREY = "#b4b2a9"
NOTE = "Respondents are volunteers who answered an online survey: figures describe them, not all developers."
WHO = "employed or freelance, with an annual salary"


@st.cache_data(persist="disk", show_spinner="Downloading and preparing the surveys (first run only)...")
def get_data():
    return data.load()


def sidebar(scope=True):
    """Shared filters, kept in st.session_state when you change page."""
    defaults = {"scope": "France", "compare": True, "min_n": 20}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)
        st.session_state["_" + key] = st.session_state[key]

    def save(key):
        st.session_state[key] = st.session_state["_" + key]

    with st.sidebar:
        if scope:
            st.radio("Population", ["France", "European peers", "All countries"], key="_scope",
                     on_change=save, args=("scope",))
        st.toggle("Compare with 2025", key="_compare", on_change=save, args=("compare",))
        st.slider("Minimum respondents per group", 5, 100, step=5, key="_min_n", on_change=save, args=("min_n",))
        st.caption(NOTE)


def years():
    return [2026, 2025] if st.session_state["compare"] else [2026]


def population(scope=None):
    """Salary population for the scope chosen in the sidebar, and the sentence describing it."""
    df = get_data()
    scope = scope or st.session_state["scope"]
    if scope == "France":
        df, who = df[df["country"] == "France"], "Respondents living in France"
    elif scope == "European peers":
        df, who = df[df["country"].isin(data.EUROPE)], f"Respondents living in {len(data.EUROPE)} European countries"
    else:
        who = "Respondents from all countries"
    return df[df["year"].isin(years())], f"{who}, {WHO}"


def show(fig, df, who, table=None):
    """Draw a figure with its population underneath: who, which year, how many respondents."""
    if table is not None and table.empty:
        st.info("Not enough respondents for this selection.")
        return
    fig.update_layout(margin=dict(l=0, r=10, t=30, b=0), legend_title=None, hoverlabel_namelength=-1,
                      legend=dict(orientation="h", y=1.08, x=0))
    st.plotly_chart(fig, width="stretch")
    counts = " · ".join(f"{y}: n = {n:,}" for y, n in df.groupby("year").size().sort_index(ascending=False).items())
    st.caption(f"**Population:** {who} · Stack Overflow Developer Survey · {counts}")
    if table is not None:
        with st.expander("See the data"):
            st.dataframe(table.round(0), hide_index=True)


def bars(table, x, horizontal=True, height=None):
    """Median per group (one colour per year), whiskers from the first to the third quartile."""
    t = table.assign(year=table["year"].astype(str), low=table["median"] - table["q1"], high=table["q3"] - table["median"])
    args = dict(color="year", barmode="group", color_discrete_map={str(k): v for k, v in COLORS.items()},
                category_orders={"year": ["2026", "2025"]},
                hover_data={"n": True, "q1": ":,.0f", "q3": ":,.0f", "low": False, "high": False})
    if horizontal:
        fig = px.bar(t, y=x, x="median", orientation="h", error_x="high", error_x_minus="low", **args,
                     height=height or 120 + 45 * t[x].nunique())
        fig.update_yaxes(title=None, autorange="reversed")
        fig.update_xaxes(title="Median salary (EUR)", tickprefix="€", tickformat="~s")
    else:
        fig = px.bar(t, x=x, y="median", error_y="high", error_y_minus="low", **args, height=height or 400)
        fig.update_xaxes(title=None)
        fig.update_yaxes(title="Median salary (EUR)", tickprefix="€", tickformat="~s")
    fig.update_traces(marker_cornerradius=4, error_x_color="#888", error_y_color="#888")
    return fig


def gaps(table, x, value="gap", title="Gap (%)"):
    """Positive gaps in blue, negative in orange."""
    t = table.assign(sign=table[value].ge(0).map({True: "above", False: "below"}))
    fig = px.bar(t, y=x, x=value, color="sign", orientation="h", text=t[value].map(label),
                 color_discrete_map={"above": COLORS[2026], "below": COLORS[2025]},
                 hover_data={"n": True, "sign": False}, height=120 + 35 * len(t))
    fig.update_traces(marker_cornerradius=4, textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False)
    low, high = min(t[value].min(), 0), max(t[value].max(), 0)
    margin = (high - low) * 0.25 + 5  # room for the labels
    fig.update_xaxes(title=title, ticksuffix="%", range=[low - margin * (low < 0), high + margin])
    fig.update_yaxes(title=None)
    return fig


def label(x):
    """'+12%', and '0%' instead of '-0%' for tiny gaps."""
    return "0%" if abs(x) < 0.5 else f"{x:+.0f}%"


def line(table, x, title=""):
    t = table.assign(year=table["year"].astype(str))
    fig = px.line(t, x=x, y="median", color="year", markers=True, hover_data=["n", "q1", "q3"],
                  color_discrete_map={str(k): v for k, v in COLORS.items()}, height=400,
                  category_orders={"year": ["2026", "2025"], x: list(dict.fromkeys(t[x]))})
    fig.update_traces(line_width=3, marker_size=9)
    fig.update_xaxes(title=title)
    fig.update_yaxes(title="Median salary (EUR)", tickprefix="€", tickformat="~s", rangemode="tozero")
    return fig


def euros(x):
    return f"€{x / 1000:.0f}k"
