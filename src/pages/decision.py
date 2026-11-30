"""Decision Support / Recommendations.
Evidence is computed on ALL athletes who competed (sidebar filters ignored),
so the recommendations do not change when someone plays with the filters."""

import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import country_table, discipline_table, full_competed
from src.i18n import country, fmt_int, fmt_num, fmt_pct, localize, t
from src.metrics import headline_kpis

FR = "France"
RIVALS = ["États-Unis d'Amérique", "Grande-Bretagne", "Pays-Bas", "République populaire de Chine"]
TEAM_SPORTS = ["Basketball", "Football", "Handball", "Rugby à sept", "Volleyball",
               "Water-polo", "Hockey", "Basketball 3x3"]

st.title("🎯 " + t("p_decision"))
st.caption(t("decision_scope"))

df = full_competed()
k = headline_kpis(df)
ct = country_table(df)
fr = ct[ct["country_fr"] == FR].iloc[0]
dt = localize(discipline_table(df, FR))

# numbers used in the text (computed, not typed by hand)
team = dt[dt["discipline_fr"].isin(TEAM_SPORTS)]
team_top5 = team.nlargest(5, "medallists")
team_share = team_top5["medallists"].sum() / fr.medallists
ath = dt[dt["discipline_fr"] == "Athlétisme"].iloc[0]
hw = dt[dt["discipline_fr"].isin(["Hockey", "Water-polo"])]
small = dt[~dt["discipline_fr"].isin(TEAM_SPORTS) & (dt["athletes"] <= 25) & (dt["performance_index"] >= 2) & (dt["medallists"] >= 2)]
rivals = ct[ct["country_fr"].isin(RIVALS)].sort_values("performance_index", ascending=False)
fr_all = df[df["country_fr"] == FR]
w_team = (fr_all["gender"] == "F").mean()
w_med = (fr_all.loc[fr_all["medallist"], "gender"] == "F").mean()
riv_w = [(df[(df["country_fr"] == c) & df["medallist"]]["gender"] == "F").mean() for c in RIVALS]

# ------------------------------------------------------------ insights
st.header("💡 " + t("three_insights"))

st.markdown("#### 1. " + t("ins1_title"))
st.markdown(t("ins1_text").format(n=k["nations_with_medal"], tot=k["nations"],
                                  top10=fmt_pct(k["top10_share"], 0)))

st.markdown("#### 2. " + t("ins2_title"))
st.markdown(t("ins2_text").format(
    med=fmt_int(fr.medallists), rank=fr.rank_medallists, ath=fmt_int(fr.athletes),
    pi=fmt_num(fr.performance_index, 2), over=fmt_pct(fr.performance_index - 1, 0),
    rivals=", ".join(f"{country(r.country_fr)} {fmt_num(r.performance_index, 2)}" for r in rivals.itertuples())))
# evidence chart
ev = localize(ct[ct["country_fr"].isin(RIVALS + [FR])]).sort_values("performance_index")
fig = go.Figure(go.Bar(y=ev["country"], x=ev["performance_index"], orientation="h",
                       marker_color=[style.FOCUS if c == FR else style.OTHER for c in ev["country_fr"]],
                       text=[fmt_num(v, 2) for v in ev["performance_index"]], textposition="outside"))
fig.add_vline(x=1, line_dash="dash", line_color=style.WORLD, annotation_text=t("as_expected_line"))
fig.update_layout(height=260, xaxis_title=t("m_performance_index"), margin=dict(t=30))
st.plotly_chart(fig, width="stretch")

st.markdown("#### 3. " + t("ins3_title"))
st.markdown(t("ins3_text").format(
    share=fmt_pct(team_share, 0), list=", ".join(team_top5["discipline"]),
    a_n=fmt_int(ath.athletes), a_m=fmt_int(ath.medallists), a_e=fmt_num(ath.expected, 1),
    hw_n=fmt_int(hw["athletes"].sum()), hw_m=fmt_int(hw["medallists"].sum()),
    hw_e=fmt_num(hw["expected"].sum(), 1), w_team=fmt_pct(w_team, 0), w_med=fmt_pct(w_med, 0),
    w_riv=f"{fmt_pct(min(riv_w), 0)}–{fmt_pct(max(riv_w), 0)}"))

ev2 = dt.set_index("discipline_fr").loc[
    list(team_top5["discipline_fr"]) + ["Athlétisme", "Hockey", "Water-polo"]].reset_index()
fig = go.Figure()
fig.add_bar(y=ev2["discipline"], x=ev2["expected"], name=t("m_expected"), orientation="h",
            marker_color="#d9d9d9")
fig.add_bar(y=ev2["discipline"], x=ev2["medallists"], name=t("m_medallists"), orientation="h",
            marker_color=style.FOCUS)
fig.update_layout(barmode="group", height=380, yaxis_autorange="reversed",
                  legend=dict(orientation="h", y=-0.12, traceorder="reversed"), title=t("ins3_chart"))
st.plotly_chart(fig, width="stretch")

st.divider()

# ------------------------------------------------------------ recommendations
st.header("✅ " + t("two_recos"))
st.markdown("#### R1. " + t("reco1_title"))
st.markdown(t("reco1_text").format(a_n=fmt_int(ath.athletes), a_m=fmt_int(ath.medallists),
                                   a_e=fmt_num(ath.expected, 1),
                                   share=fmt_pct(ath.athletes / fr.athletes, 0)))
st.markdown("#### R2. " + t("reco2_title"))
st.markdown(t("reco2_text").format(
    hw_n=fmt_int(hw["athletes"].sum()), hw_e=fmt_num(hw["expected"].sum(), 1),
    small=", ".join(f"{r.discipline} ({fmt_int(r.medallists)}/{fmt_int(r.athletes)})"
                    for r in small.sort_values("performance_index", ascending=False).itertuples())))

# what-if (clearly a simulation)
with st.expander("🧪 " + t("whatif_title"), expanded=True):
    style.story(t("whatif_warning"), kind="warn")
    under = dt[dt["gap_vs_expected"] < 0].sort_values("gap_vs_expected")
    pick = st.multiselect(t("whatif_pick"), under["discipline_fr"].tolist(),
                          default=[d for d in ["Athlétisme", "Hockey", "Water-polo"] if d in under["discipline_fr"].values],
                          format_func=lambda d: under.set_index("discipline_fr").loc[d, "discipline"])
    level = st.slider(t("whatif_level"), 0, 150, 100, step=10, format="%d%%")
    gain = sum(max(0.0, r.expected * level / 100 - r.medallists)
               for r in under[under["discipline_fr"].isin(pick)].itertuples())
    new_med = fr.medallists + gain
    c1, c2, c3 = st.columns(3)
    c1.metric(t("kpi_medallists") + " (" + t("observed") + ")", fmt_int(fr.medallists))
    c2.metric(t("kpi_medallists") + " (" + t("simulated") + ")", fmt_num(new_med, 0),
              f"+{fmt_num(gain, 1)}")
    c3.metric(t("kpi_pi") + " (" + t("simulated") + ")", fmt_num(new_med / fr.expected, 2),
              f"{fmt_num(new_med / fr.expected - fr.performance_index, 2, sign=True)}")

st.divider()

# ------------------------------------------------------------ limitation
st.header("⚠️ " + t("one_limitation"))
style.story(t("limitation_text").format(total=fmt_int(df["medals"].sum())), kind="warn")
