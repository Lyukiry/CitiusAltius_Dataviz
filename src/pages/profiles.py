"""Athlete profiles: age, gender and height of medallists vs other athletes.
Useful for talent identification: at what age do athletes win in each discipline?"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import style
from src.data import country_table, current_data
from src.i18n import country, discipline, fmt_int, fmt_pct, localize, t

df = current_data()
focus = st.session_state.focus

st.title("🧍 " + t("p_profiles"))
style.story(t("prof_question"))
if df.empty:
    st.warning(t("empty"))
    st.stop()

# ------------------------------------------------------------ 1. age: medallists vs others
st.subheader("1️⃣ " + t("age_title"))
a = (df.groupby(["discipline_fr", "medallist"], observed=True)["age"].median()
     .unstack().reindex(columns=[False, True]))
a.columns = ["others", "medallists"]
a = a.dropna().reset_index()
a = localize(a).sort_values("medallists")
fig = go.Figure()
for _, r in a.iterrows():
    fig.add_shape(type="line", x0=r.others, x1=r.medallists, y0=r.discipline, y1=r.discipline,
                  line=dict(color="#cfcfcf", width=2))
fig.add_scatter(x=a["others"], y=a["discipline"], mode="markers", name=t("non_medallists"),
                marker=dict(color="#9c9c9c", size=9, line=dict(color="white", width=1)),
                hovertemplate="%{y}: %{x} " + t("years") + "<extra>" + t("non_medallists") + "</extra>")
fig.add_scatter(x=a["medallists"], y=a["discipline"], mode="markers", name=t("m_medallists"),
                marker=dict(color=style.GOLD, size=10, line=dict(color="white", width=1)),
                hovertemplate="%{y}: %{x} " + t("years") + "<extra>" + t("m_medallists") + "</extra>")
fig.update_layout(height=max(420, 20 * len(a) + 100), xaxis_title=t("median_age_axis"),
                  legend=dict(orientation="h", y=-0.06, x=0), title=t("age_sub"))
st.plotly_chart(fig, width="stretch")
style.story(t("age_note"))

# ------------------------------------------------------------ 2. age distribution for chosen disciplines
st.subheader("2️⃣ " + t("age_dist_title"))
discs = sorted(df["discipline_fr"].unique(), key=discipline)
default = [d for d in ["Natation", "Gymnastique artistique", "Sports équestres", "Skateboard"] if d in discs] or discs[:3]
pick = st.multiselect(t("compare_disciplines"), discs, default=default, format_func=discipline,
                      max_selections=6)
if pick:
    sub = localize(df[df["discipline_fr"].isin(pick)])
    sub["status"] = sub["medallist"].map({True: t("m_medallists"), False: t("non_medallists")})
    fig = px.box(sub, x="discipline", y="age", color="status", points=False,
                 color_discrete_map={t("m_medallists"): style.GOLD, t("non_medallists"): "#9c9c9c"},
                 labels={"discipline": "", "age": t("age"), "status": ""})
    fig.update_layout(height=440, legend=dict(orientation="h", y=1.08))
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------ 3. gender balance
st.subheader("3️⃣ " + t("gender_title"))
ct = country_table(df, min_athletes=5)
c1, c2 = st.columns([3, 2])
with c1:
    fig = px.histogram(ct, x="women_share", nbins=20, color_discrete_sequence=[style.OTHER],
                       labels={"women_share": t("m_women_share")})
    f = ct[ct["country_fr"] == focus]
    if not f.empty:
        fig.add_vline(x=f["women_share"].iloc[0], line_color=style.FOCUS, line_width=3,
                      annotation_text=country(focus), annotation_font_color=style.FOCUS)
    fig.add_vline(x=0.5, line_dash="dash", line_color=style.WORLD, annotation_text=t("parity"),
                  annotation_position="bottom right")
    fig.update_layout(height=380, xaxis_tickformat=".0%", yaxis_title=t("nb_nations"),
                      title=t("gender_sub"), bargap=0.05)
    st.plotly_chart(fig, width="stretch")
with c2:
    w_all = (df["gender"] == "F").mean()
    w_med = (df.loc[df["medallist"], "gender"] == "F").mean() if df["medallist"].any() else 0
    fd = df[df["country_fr"] == focus]
    st.metric(t("kpi_women") + " – " + t("all_nations"), fmt_pct(w_all))
    st.metric(t("women_among_medallists") + " – " + t("all_nations"), fmt_pct(w_med))
    if len(fd):
        st.metric(t("women_among_medallists") + " – " + country(focus),
                  fmt_pct((fd.loc[fd["medallist"], "gender"] == "F").mean()) if fd["medallist"].any() else "–")
    if len(fd) and fd["medallist"].any():
        w_team = (fd["gender"] == "F").mean()
        w_fmed = (fd.loc[fd["medallist"], "gender"] == "F").mean()
        style.story(t("gender_gap_note").format(f=country(focus), team=fmt_pct(w_team, 0),
                                                med=fmt_pct(w_fmed, 0)), kind="warn" if w_fmed < w_team - 0.05 else "story")
    zero = ct[ct["women_share"] == 0]
    if len(zero):
        st.caption(t("no_women_list").format(n=len(zero), l=", ".join(localize(zero)["country"])))

# ------------------------------------------------------------ 4. height (only where available)
st.subheader("4️⃣ " + t("height_title"))
h = df[df["height_available"] & df["height_cm"].notna()]
style.story(t("height_warning").format(n=h["discipline_fr"].nunique(),
                                       p=fmt_pct(df["height_cm"].notna().mean())), kind="warn")
if len(h):
    h = localize(h)
    h["status"] = h["medallist"].map({True: t("m_medallists"), False: t("non_medallists")})
    order = h.groupby("discipline")["height_cm"].median().sort_values().index.tolist()
    fig = px.box(h, x="height_cm", y="discipline", color="status", points=False,
                 category_orders={"discipline": order},
                 color_discrete_map={t("m_medallists"): style.GOLD, t("non_medallists"): "#9c9c9c"},
                 labels={"height_cm": t("height"), "discipline": "", "status": ""})
    fig.update_layout(height=560, legend=dict(orientation="h", y=1.05))
    st.plotly_chart(fig, width="stretch")
    st.caption(t("height_note").format(n=fmt_int(len(h))))
