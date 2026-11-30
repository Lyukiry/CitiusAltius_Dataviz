"""Executive overview: hook, context, headline KPIs and the focus country card."""

import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import country_table, current_data
from src.i18n import country, fmt_int, fmt_num, fmt_pct, localize, t

df = current_data()
focus = st.session_state.focus

st.title("🏅 " + t("app_title"))
style.story(t("hook"))

with st.expander("👤 " + t("audience_title"), expanded=False):
    st.markdown(t("audience_text"))

if df.empty:
    st.warning(t("empty"))
    st.stop()

from src.metrics import headline_kpis  # noqa: E402

k = headline_kpis(df)
ct = country_table(df)

# ------------------------------------------------------------ world KPIs
st.subheader("📊 " + t("exec_world"))
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(t("kpi_athletes"), fmt_int(k["athletes"]),
          help=t("kpi_athletes_help"))
c2.metric(t("kpi_nations"), fmt_int(k["nations"]),
          f"{fmt_int(k['nations_with_medal'])} {t('with_medallist')}", delta_color="off", delta_arrow="off")
c3.metric(t("kpi_medallists"), fmt_int(k["medallists"]),
          f"{fmt_pct(k['medallist_rate'])} {t('of_athletes')}", delta_color="off", delta_arrow="off",
          help=t("kpi_medallists_help"))
c4.metric(t("kpi_top10"), fmt_pct(k["top10_share"]), help=t("kpi_top10_help"))
c5.metric(t("kpi_women"), fmt_pct(k["women_share"]), help=t("kpi_women_help"))

# ------------------------------------------------------------ focus country KPIs
row = ct[ct["country_fr"] == focus]
st.subheader(f"🎯 {t('exec_focus')} : {country(focus)}")
if row.empty:
    st.info(t("focus_absent"))
else:
    r = row.iloc[0]
    world_rate = k["medallist_rate"]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric(t("kpi_athletes"), fmt_int(r.athletes),
              f"{fmt_pct(r.athletes / k['athletes'])} {t('of_total')}", delta_color="off", delta_arrow="off")
    c2.metric(t("kpi_medallists"), fmt_int(r.medallists),
              f"{t('rank')} {r.rank_medallists} / {k['nations']}", delta_color="off", delta_arrow="off")
    c3.metric(t("kpi_rate"), fmt_pct(r.medallist_rate),
              f"{fmt_num((r.medallist_rate - world_rate) * 100, 1, sign=True)} pts {t('vs_world')}",
              help=t("kpi_rate_help"))
    c4.metric(t("kpi_pi"), fmt_num(r.performance_index, 2),
              f"{fmt_num((r.performance_index - 1) * 100, 0, sign=True)} % {t('vs_expected')}",
              help=t("kpi_pi_help"))
    c5.metric(t("kpi_gold"), fmt_int(r.gold_medallists),
              f"{fmt_pct(r.gold_medallists / r.medallists if r.medallists else 0)} {t('of_its_medallists')}",
              delta_color="off", delta_arrow="off")

st.divider()

# ------------------------------------------------------------ charts
left, right = st.columns([3, 2])

with left:
    top = localize(ct.head(15)).iloc[::-1]
    # medallists split by their best medal
    best = (df[df["medallist"]].groupby(["country_fr", "best_medal"], observed=True).size()
            .unstack(fill_value=0)
            .reindex(index=top["country_fr"], columns=["gold", "silver", "bronze"], fill_value=0))
    fig = go.Figure()
    labels = [("★ " if c == focus else "") + n for c, n in zip(top["country_fr"], top["country"])]
    for medal in ["gold", "silver", "bronze"]:
        fig.add_bar(y=labels, x=best[medal].values, orientation="h", name=t(medal),
                    marker=dict(color=style.MEDAL_COLORS[medal], line=dict(color="white", width=1)),
                    hovertemplate="%{y}<br>" + t(medal) + " : %{x}<extra></extra>")
    fig.update_layout(barmode="stack", title=t("chart_top15"), height=520,
                      legend=dict(orientation="h", y=-0.16, traceorder="normal"), xaxis_title=t("medallists_axis"))
    st.plotly_chart(fig, width="stretch")
    st.caption(t("chart_top15_note"))

with right:
    # How concentrated are medals? cumulative share by nation rank
    cum = ct.sort_values("medallists", ascending=False).reset_index(drop=True)
    cum["rank"] = cum.index + 1
    cum["cum_share"] = cum["medallists"].cumsum() / cum["medallists"].sum()
    cum = cum[cum["medallists"] > 0]
    fig2 = go.Figure()
    fig2.add_scatter(x=cum["rank"], y=cum["cum_share"], mode="lines",
                     line=dict(color=style.WORLD, width=2), name="",
                     customdata=localize(cum)["country"],
                     hovertemplate=t("rank") + " %{x} (%{customdata})<br>%{y:.0%}<extra></extra>")
    if len(cum) >= 10:
        y10 = cum.loc[cum["rank"] == 10, "cum_share"].iloc[0]
        fig2.add_scatter(x=[10], y=[y10], mode="markers+text", marker=dict(size=10, color=style.FOCUS),
                         text=[f"Top 10 = {fmt_pct(y10, 0)}"], textposition="middle right",
                         showlegend=False, hoverinfo="skip")
    fig2.update_layout(title=t("chart_concentration"), height=520, showlegend=False,
                       xaxis_title=t("nations_ranked"), yaxis_title=t("cum_share"),
                       yaxis_tickformat=".0%", yaxis_range=[0, 1.02])
    st.plotly_chart(fig2, width="stretch")
    st.caption(t("chart_concentration_note").format(n=fmt_int(k["nations_with_medal"]),
                                                    tot=fmt_int(k["nations"])))

style.story(t("overview_takeaway"))
