"""Disciplines: where does the focus country win more / less than expected?
Then a drill-down: Discipline -> Nation -> Athletes."""

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import current_data, discipline_table
from src.i18n import country, discipline, fmt_int, fmt_num, fmt_pct, lang, localize, t

df = current_data()
focus = st.session_state.focus

st.title("🏟️ " + t("p_disciplines"))
style.story(t("disc_question").format(f=country(focus)))
if df.empty:
    st.warning(t("empty"))
    st.stop()

# ------------------------------------------------------------ 1. gap vs expected for the focus country
st.subheader("1️⃣ " + t("gap_title").format(f=country(focus)))
dt = localize(discipline_table(df, focus))
if dt.empty:
    st.info(t("focus_absent"))
else:
    min_a = st.slider(t("min_athletes_disc"), 1, 30, 1)
    g = dt[dt["athletes"] >= min_a].sort_values("gap_vs_expected")
    fig = go.Figure(go.Bar(
        y=g["discipline"], x=g["gap_vs_expected"], orientation="h",
        marker_color=[style.POS if v >= 0 else style.NEG for v in g["gap_vs_expected"]],
        customdata=np.stack([g["athletes"], g["medallists"], g["expected"]], axis=-1),
        hovertemplate="<b>%{y}</b><br>" + t("m_athletes") + " %{customdata[0]}<br>"
                      + t("m_medallists") + " %{customdata[1]}<br>" + t("m_expected")
                      + " %{customdata[2]:.1f}<br>" + t("gap") + " %{x:+.1f}<extra></extra>"))
    fig.add_vline(x=0, line_color=style.WORLD)
    fig.update_layout(height=max(380, 22 * len(g) + 80), xaxis_title=t("gap_axis"),
                      title=t("gap_sub"))
    st.plotly_chart(fig, width="stretch")
    pos = g[g["gap_vs_expected"] > 0]
    neg = g[g["gap_vs_expected"] < 0]
    style.story(t("gap_note").format(
        f=country(focus),
        best=", ".join(pos.nlargest(3, "gap_vs_expected")["discipline"]),
        worst=", ".join(neg.nsmallest(3, "gap_vs_expected")["discipline"])))

# ------------------------------------------------------------ 2. treemap (click to zoom)
st.subheader("2️⃣ " + t("treemap_title"))
from src.metrics import add_expected  # noqa: E402

tm = add_expected(df)
tm = tm.groupby(["discipline_fr", "country_fr"], observed=True).agg(
    medallists=("medallist", "sum"), expected=("expected", "sum"), athletes=("name", "size")).reset_index()
tm = tm[tm["medallists"] > 0]
tm["pi"] = tm["medallists"] / tm["expected"]
tm = localize(tm)
tm["root"] = "Paris 2024"
fig = px.treemap(tm, path=["root", "discipline", "country"], values="medallists", color="pi",
                 color_continuous_scale=style.DIVERGING, range_color=[0, 3],
                 color_continuous_midpoint=1,
                 labels={"pi": t("m_performance_index"), "medallists": t("m_medallists")},
                 hover_data={"athletes": True})
fig.update_traces(root_color="#f4f4f4", hovertemplate="<b>%{label}</b><br>"
                  + t("m_medallists") + " %{value}<br>PI %{color:.2f}<extra></extra>")
fig.update_layout(height=560, margin=dict(l=0, r=0, t=30, b=0))
st.plotly_chart(fig, width="stretch")
st.caption(t("treemap_note"))

# ------------------------------------------------------------ 3. drill-down
st.subheader("3️⃣ " + t("drill_title"))
discs = sorted(df["discipline_fr"].unique(), key=discipline)
default = "Athlétisme" if "Athlétisme" in discs else discs[0]
sel = st.selectbox(t("choose_discipline"), discs, index=discs.index(default), format_func=discipline)
dd = df[df["discipline_fr"] == sel]

f_d = dd[dd["country_fr"] == focus]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(t("kpi_athletes"), fmt_int(len(dd)))
c2.metric(t("kpi_nations"), fmt_int(dd["country_fr"].nunique()))
c3.metric(t("kpi_rate"), fmt_pct(dd["medallist"].mean()))
c4.metric(f"{t('kpi_athletes')} {country(focus)}", fmt_int(len(f_d)))
c5.metric(f"{t('kpi_medallists')} {country(focus)}", fmt_int(f_d["medallist"].sum()),
          f"{fmt_num(f_d['medallist'].sum() - f_d['medallist'].size * dd['medallist'].mean(), 1, sign=True)} {t('vs_expected')}"
          if len(f_d) else None)

nat = localize(dd.groupby("country_fr", observed=True).agg(
    athletes=("name", "size"), medallists=("medallist", "sum")).reset_index())
nat = nat[nat["athletes"] > 0].sort_values(["medallists", "athletes"], ascending=False).head(15)
nat = nat.iloc[::-1]
fig = go.Figure()
fig.add_bar(y=nat["country"], x=nat["medallists"], orientation="h", name=t("m_medallists"),
            marker_color=[style.FOCUS if c == focus else style.WORLD for c in nat["country_fr"]])
fig.add_bar(y=nat["country"], x=nat["athletes"] - nat["medallists"], orientation="h",
            name=t("non_medallists"), marker_color="#e3e3e3")
fig.update_layout(barmode="stack", height=460, title=t("drill_chart").format(d=discipline(sel)),
                  legend=dict(orientation="h", y=-0.18, traceorder="normal"), xaxis_title=t("m_athletes"))
st.plotly_chart(fig, width="stretch")

# athletes table
st.markdown("**" + t("athletes_table") + "**")
c1, c2 = st.columns(2)
nations = ["__all__"] + sorted(dd["country_fr"].unique(), key=country)
pick = c1.selectbox(t("nation"), nations, index=nations.index(focus) if focus in nations else 0,
                    format_func=lambda c: t("all_nations") if c == "__all__" else country(c))
only_med = c2.toggle(t("only_medallists"), value=False)
tab = dd if pick == "__all__" else dd[dd["country_fr"] == pick]
if only_med:
    tab = tab[tab["medallist"]]
tab = localize(tab)
tab["gender_l"] = tab["gender"].map({"F": t("women"), "M": t("men")})
cols = ["name", "country", "gender_l", "age", "height_cm", "n_events", "competition_days",
        "gold", "silver", "bronze", "record", "source_url"]
st.dataframe(tab[cols].sort_values(["gold", "silver", "bronze"], ascending=False),
             hide_index=True, width="stretch", height=380,
             column_config={
                 "name": t("athlete"), "country": t("country"), "gender_l": t("gender"),
                 "age": t("age"), "height_cm": t("height"), "n_events": t("n_events"),
                 "competition_days": t("comp_days"), "gold": "🥇", "silver": "🥈",
                 "bronze": "🥉", "record": st.column_config.CheckboxColumn(t("record")),
                 "source_url": st.column_config.LinkColumn(t("ioc_profile"), display_text="olympics.com"),
             })
st.download_button("⬇️ " + t("download_csv"), tab[cols].to_csv(index=False).encode("utf-8"),
                   file_name=f"paris2024_{sel}_athletes_{lang()}.csv", mime="text/csv")
