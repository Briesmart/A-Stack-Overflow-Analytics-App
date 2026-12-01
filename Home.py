"""Main dashboard: the message for Apec.   Run: streamlit run Home.py"""
import streamlit as st

import analysis
import ui
from data import EUROPE, EXPERIENCE

st.set_page_config(page_title="Developer pay in France", page_icon="💶", layout="wide")
ui.sidebar(scope=False)
min_n = st.session_state["min_n"]

df = ui.get_data()
france = df[df["country"] == "France"]
h = analysis.headline(df)

st.title("Developer pay in France: flat at €55k, a quarter below its European neighbours")
st.markdown(
    f"**For Apec.** French respondents earn a median of **{ui.euros(h['median'])} a year in 2026**, "
    f"like in 2025 ({ui.euros(h['median_2025'])}), and **{abs(h['gap_peers']):.0f}% less** than respondents "
    f"in the other European countries ({ui.euros(h['peers'])}). Inside France, what makes pay grow is "
    "**experience and responsibility**, much more than the company."
)
st.caption(ui.NOTE + " Salary = total annual compensation before tax, in EUR.")

c = st.columns(4)
c[0].metric("Median salary, France 2026", ui.euros(h["median"]), help=f"n = {h['n']} respondents")
c[1].metric("Change since 2025", f"{h['change']:+.0f}%" if abs(h["change"]) >= 0.5 else "0%",
            help=f"2025: n = {h['n_2025']} respondents")
c[2].metric("Gap with European peers", f"{h['gap_peers']:+.0f}%", help=f"n = {h['n_peers']:,} respondents in 12 countries")
c[3].metric("Middle 50% of salaries", f"{ui.euros(h['q1'])} – {ui.euros(h['q3'])}")

st.divider()
left, right = st.columns(2, gap="large")

with left:
    st.subheader("France is in the lower half of Europe")
    europe26 = df[df["country"].isin(EUROPE) & (df["year"] == 2026)]
    t = analysis.medians(europe26, "country", min_n).sort_values("median", ascending=False)
    fig = ui.bars(t.assign(year=2026), "country")
    fig.update_traces(marker_color=[ui.COLORS[2026] if c == "France" else ui.GREY for c in t["country"]],
                      showlegend=False)
    ui.show(fig, europe26, f"Respondents living in {len(EUROPE)} European countries, {ui.WHO}", t)

with right:
    st.subheader("Experience is the biggest pay ladder")
    fr = france[france["year"].isin(ui.years())]
    t = analysis.medians(fr, ["experience", "year"], min_n, order=EXPERIENCE)
    ui.show(ui.line(t, "experience", "Years of professional experience"),
            fr.dropna(subset=["experience"]), f"Respondents living in France, {ui.WHO}", t)

st.subheader("What goes with a higher salary in France (2026)")
fr26 = france[france["year"] == 2026]
t = analysis.levers(fr26, min_n)
ui.show(ui.gaps(t, "lever", title="Median of the group vs. median of the reference group"),
        fr26, f"Respondents living in France, {ui.WHO}", t)
st.caption("These are associations, not causes: for example, remote workers are also more experienced.")

st.divider()
st.markdown("""
#### Five axes to go further (left menu)
1. **Experience & career** — how pay grows over a career
2. **Roles & responsibility** — which jobs and levels pay most
3. **France vs. Europe** — same profile, different country
4. **Employer & work setting** — company size, industry, remote, freelance
5. **Skills & AI** — languages, degrees, AI tools
""")
