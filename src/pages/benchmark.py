"""Countries & benchmark: focus country vs benchmark country vs average nation,
actual vs expected medallists, ranking, world map, full scorecard table."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import country_table, current_data
from src.i18n import country, fmt_int, fmt_num, fmt_pct, lang, localize, t

df = current_data()
focus = st.session_state.focus

st.title("🌍 " + t("p_benchmark"))
style.story(t("bench_question"))
if df.empty:
    st.warning(t("empty"))
    st.stop()

# ------------------------------------------------------------ page controls
all_ct = country_table(df)
options = sorted(all_ct["country_fr"], key=country)
c1, c2 = st.columns([2, 1])
bench_default = st.session_state.bench if st.session_state.bench in options else options[0]
bench = c1.selectbox(t("bench_country"), options, index=options.index(bench_default),
                     format_func=country, help=t("bench_country_help"))
st.session_state.bench = bench
min_ath = c2.slider(t("min_athletes"), 1, 200, 20, help=t("min_athletes_help"))
ct = all_ct[all_ct["athletes"] >= min_ath]

# ------------------------------------------------------------ 1. benchmark table
st.subheader("1️⃣ " + t("bench_table_title").format(f=country(focus), b=country(bench)))

f_row = all_ct[all_ct["country_fr"] == focus]
b_row = all_ct[all_ct["country_fr"] == bench]
if f_row.empty:
    st.info(t("focus_absent"))
else:
    f, b = f_row.iloc[0], b_row.iloc[0]
    avg = ct.mean(numeric_only=True)  # the "average nation" among the filtered ones
    metrics_list = [
        ("athletes", "int"), ("medallists", "int"), ("gold_medallists", "int"),
        ("medallist_rate", "pct"), ("expected", "num1"), ("performance_index", "num2"),
        ("women_share", "pct"), ("median_age", "num1"), ("disciplines", "int"),
    ]

    def fmt(v, kind):
        if pd.isna(v):
            return "–"
        return {"int": fmt_int(round(v)), "pct": fmt_pct(v), "num1": fmt_num(v, 1),
                "num2": fmt_num(v, 2)}[kind]

    rows = []
    for m, kind in metrics_list:
        diff = f[m] - b[m]
        pct = (f[m] / b[m] - 1) if b[m] else np.nan
        diff_txt = (fmt_num(diff * 100, 1, sign=True) + " pts") if kind == "pct" else fmt_num(diff, 2 if kind == "num2" else 0 if kind == "int" else 1, sign=True)
        rows.append({
            t("indicator"): t("m_" + m),
            country(focus): fmt(f[m], kind),
            country(bench): fmt(b[m], kind),
            t("difference"): diff_txt,
            t("pct_change"): "–" if pd.isna(pct) else fmt_num(pct * 100, 0, sign=True) + " %",
            t("avg_nation").format(n=min_ath): fmt(avg[m], kind),
        })
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption(t("bench_table_note"))

# ------------------------------------------------------------ 2. actual vs expected
st.subheader("2️⃣ " + t("scatter_title"))
d = localize(ct)
d["group"] = np.select([d["country_fr"] == focus, d["country_fr"] == bench],
                       [country(focus), country(bench)], t("other_nations"))
log_axes = st.toggle(t("log_scale"), value=False)
if log_axes:
    d = d[(d["medallists"] > 0) & (d["expected"] > 0)]
fig = px.scatter(
    d, x="expected", y="medallists", size="athletes", color="group",
    color_discrete_map={country(focus): style.FOCUS, country(bench): style.BENCH,
                        t("other_nations"): style.OTHER},
    hover_name="country", log_x=log_axes, log_y=log_axes, size_max=40,
    hover_data={"group": False, "athletes": True, "expected": ":.1f",
                "performance_index": ":.2f", "medallists": True},
    labels={"expected": t("m_expected"), "medallists": t("m_medallists"),
            "athletes": t("m_athletes"), "performance_index": t("m_performance_index"),
            "group": ""},
    category_orders={"group": [country(focus), country(bench), t("other_nations")]},
)
mx = max(d["expected"].max(), d["medallists"].max()) * 1.05 if len(d) else 1
lo = 0.3 if log_axes else 0
fig.add_scatter(x=[max(lo, 0.3) if log_axes else 0, mx], y=[max(lo, 0.3) if log_axes else 0, mx],
                mode="lines", line=dict(color=style.WORLD, dash="dash", width=1.5),
                name=t("as_expected_line"), hoverinfo="skip")
# label the 6 biggest over-performers + focus + bench (not every point)
lab = d.nlargest(6, "gap_vs_expected")
lab = pd.concat([lab, d[d["country_fr"].isin([focus, bench])]]).drop_duplicates("country_fr")
for _, r in lab.iterrows():
    fig.add_annotation(x=np.log10(r.expected) if log_axes else r.expected,
                       y=np.log10(r.medallists) if log_axes else r.medallists,
                       text=r.country, showarrow=False, yshift=14, font=dict(size=11, color="#333"))
fig.update_traces(marker=dict(line=dict(color="white", width=1)), selector=dict(mode="markers"))
fig.update_layout(height=560, legend=dict(orientation="h", y=1.08, title=None))
st.plotly_chart(fig, width="stretch")
style.story(t("scatter_note"))

# ------------------------------------------------------------ 3. ranking
st.subheader("3️⃣ " + t("ranking_title"))
c1, c2 = st.columns([1, 3])
top_n = c1.slider(t("top_n"), 5, 25, 10)
side = c1.radio(t("show"), ["top", "bottom"], format_func=t, horizontal=False)
rk = localize(ct.dropna(subset=["performance_index"]))
rk = rk.nlargest(top_n, "performance_index") if side == "top" else rk.nsmallest(top_n, "performance_index")
rk = rk.sort_values("performance_index")
# focus = blue, benchmark = orange, everyone else grey (the dashed line at 1 shows above/below)
colors = [style.FOCUS if c == focus else style.BENCH if c == bench else style.OTHER
          for c in rk["country_fr"]]
fig = go.Figure(go.Bar(
    y=rk["country"], x=rk["performance_index"], orientation="h", marker_color=colors,
    customdata=np.stack([rk["medallists"], rk["expected"], rk["athletes"]], axis=-1),
    text=[fmt_num(v, 2) for v in rk["performance_index"]], textposition="outside",
    hovertemplate="<b>%{y}</b><br>PI %{x:.2f}<br>" + t("m_medallists") + " %{customdata[0]}<br>"
                  + t("m_expected") + " %{customdata[1]:.1f}<br>" + t("m_athletes")
                  + " %{customdata[2]}<extra></extra>"))
fig.add_vline(x=1, line_dash="dash", line_color=style.WORLD,
              annotation_text=t("as_expected_line"), annotation_position="top")
fig.update_layout(height=max(320, 28 * len(rk) + 80), xaxis_title=t("m_performance_index"),
                  title=t("ranking_sub").format(n=min_ath))
c2.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------ 4. world map
st.subheader("4️⃣ " + t("map_title"))
metric = st.selectbox(t("map_metric"), ["medallists", "medallist_rate", "performance_index",
                                        "athletes", "women_share"],
                      format_func=lambda m: t("m_" + m))
m = localize(ct.dropna(subset=["iso3"]))
if metric == "performance_index":
    fig = px.choropleth(m, locations="iso3", color=metric, hover_name="country",
                        color_continuous_scale=style.DIVERGING, range_color=[0, 2],
                        color_continuous_midpoint=1, labels={metric: t("m_" + metric)})
else:
    fig = px.choropleth(m, locations="iso3", color=metric, hover_name="country",
                        color_continuous_scale=style.SEQUENTIAL, labels={metric: t("m_" + metric)})
fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                showcountries=True, countrycolor="#ffffff", landcolor="#eeeeee")
fig.update_layout(height=480, margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(fig, width="stretch")
st.caption(t("map_note").format(n=min_ath))

# ------------------------------------------------------------ 5. scorecard table + export
st.subheader("5️⃣ " + t("scorecard_title"))
show = localize(ct)[["country", "athletes", "medallists", "gold_medallists", "medallist_rate",
                     "expected", "performance_index", "women_share", "median_age",
                     "disciplines", "rank_medallists"]]
search = st.text_input(t("search_country"), "")
if search:
    show = show[show["country"].str.contains(search, case=False, na=False)]
st.dataframe(
    show, hide_index=True, width="stretch", height=420,
    column_config={
        "country": t("country"),
        "athletes": st.column_config.NumberColumn(t("m_athletes")),
        "medallists": st.column_config.NumberColumn(t("m_medallists")),
        "gold_medallists": st.column_config.NumberColumn(t("m_gold_medallists")),
        "medallist_rate": st.column_config.ProgressColumn(t("m_medallist_rate"), format="percent",
                                                          min_value=0, max_value=1),
        "expected": st.column_config.NumberColumn(t("m_expected"), format="%.1f"),
        "performance_index": st.column_config.NumberColumn(t("m_performance_index"), format="%.2f"),
        "women_share": st.column_config.ProgressColumn(t("m_women_share"), format="percent",
                                                       min_value=0, max_value=1),
        "median_age": st.column_config.NumberColumn(t("m_median_age"), format="%.1f"),
        "disciplines": st.column_config.NumberColumn(t("m_disciplines")),
        "rank_medallists": st.column_config.NumberColumn(t("rank")),
    })
st.download_button("⬇️ " + t("download_csv"), show.to_csv(index=False).encode("utf-8"),
                   file_name=f"paris2024_country_scorecard_{lang()}.csv", mime="text/csv")
