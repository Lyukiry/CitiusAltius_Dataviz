"""Venues & calendar: where and when the athletes competed.
Context page for the organisation side (useful for a future host or for
planning the team's logistics)."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import current_data
from src.i18n import country, fmt_int, fmt_pct, lang, t
from src.metrics import daily_presence, venue_table

df = current_data()
focus = st.session_state.focus

st.title("🗺️ " + t("p_venues"))
style.story(t("venues_question"))
if df.empty:
    st.warning(t("empty"))
    st.stop()

# ------------------------------------------------------------ 1. map
st.subheader("1️⃣ " + t("map_venues_title"))
c1, c2 = st.columns([1, 1])
zone = c1.radio(t("zone"), ["idf", "metro", "all"], format_func=lambda z: t("zone_" + z), horizontal=True)
who = c2.radio(t("map_who"), ["all", "focus"], horizontal=True,
               format_func=lambda w: t("all_nations") if w == "all" else country(focus))
base = df if who == "all" else df[df["country_fr"] == focus]
v = venue_table(base)
if zone == "idf":
    v = v[v["lat"].between(48.1, 49.3) & v["lon"].between(1.4, 3.6)]
elif zone == "metro":
    v = v[v["lat"].between(41, 52) & v["lon"].between(-5.5, 10)]
if v.empty:
    st.info(t("empty"))
else:
    v["disc_label"] = v["disciplines"] if lang() == "fr" else v["disciplines_en"]
    fig = px.scatter_map(
        v, lat="lat", lon="lon", size="athletes", color="medallists",
        color_continuous_scale=style.SEQUENTIAL[1:], size_max=38, hover_name="venue",
        hover_data={"lat": False, "lon": False, "athletes": True, "medallists": True,
                    "nations": True, "disc_label": True},
        labels={"athletes": t("m_athletes"), "medallists": t("m_medallists"),
                "nations": t("kpi_nations"), "disc_label": t("disciplines")},
        map_style="carto-positron", zoom=9 if zone == "idf" else 4.6 if zone == "metro" else 1.5,
    )
    fig.update_layout(height=560, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, width="stretch")
    n_multi = base["venue"].isna().sum()
    st.caption(t("map_venues_note").format(n=fmt_int(n_multi)))

    top = v.head(5)
    style.story(t("venues_takeaway").format(
        v1=top.iloc[0]["venue"], n1=fmt_int(top.iloc[0]["athletes"]),
        share=fmt_pct(top["athletes"].sum() / v["athletes"].sum(), 0)))

# ------------------------------------------------------------ 2. calendar
st.subheader("2️⃣ " + t("calendar_title"))
split = st.toggle(t("split_gender"), value=False)
cal = daily_presence(df)
cal_f = daily_presence(df[df["country_fr"] == focus])
fig = go.Figure()
if split:
    fig.add_scatter(x=cal["day"], y=cal["women"], name=t("women"), mode="lines+markers",
                    line=dict(color=style.WOMEN, width=2), marker=dict(size=6))
    fig.add_scatter(x=cal["day"], y=cal["men"], name=t("men"), mode="lines+markers",
                    line=dict(color=style.MEN, width=2), marker=dict(size=6))
else:
    fig.add_scatter(x=cal["day"], y=cal["athletes"], name=t("all_nations"), mode="lines+markers",
                    line=dict(color=style.WORLD, width=2), marker=dict(size=6), fill="tozeroy",
                    fillcolor="rgba(102,102,102,0.08)")
fig.add_vline(x="2024-07-26", line_dash="dot", line_color=style.BENCH)
fig.add_annotation(x="2024-07-26", y=1.02, yref="paper", text=t("opening"), showarrow=False,
                   font=dict(color=style.BENCH, size=11))
fig.update_layout(height=400, yaxis_title=t("athletes_in_window"), xaxis_title="",
                  legend=dict(orientation="h", y=1.1), hovermode="x unified",
                  xaxis_tickformat="%d/%m")
st.plotly_chart(fig, width="stretch")

# small multiple for the focus country (own scale: never two y-axes on one chart)
fig = go.Figure(go.Bar(x=cal_f["day"], y=cal_f["athletes"], marker_color=style.FOCUS,
                       hovertemplate="%{x|%d/%m}: %{y}<extra></extra>"))
fig.update_layout(height=260, title=t("calendar_focus").format(f=country(focus)),
                  yaxis_title=t("m_athletes"), xaxis_tickformat="%d/%m")
st.plotly_chart(fig, width="stretch")
st.caption(t("calendar_note"))
