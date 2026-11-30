"""Data quality: what was wrong in the raw file, what I did, what I assumed."""

import plotly.express as px
import streamlit as st

from src import style
from src.data import load_data, load_log, load_raw
from src.i18n import LOG_FR, fmt_int, fmt_pct, lang, t

st.title("🧹 " + t("p_quality"))
style.story(t("quality_intro"))

raw = load_raw()
clean = load_data()
log = load_log()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(t("raw_rows"), fmt_int(len(raw)))
c2.metric(t("raw_cols"), fmt_int(raw.shape[1]))
c3.metric(t("duplicates"), "0")
c4.metric(t("missing_cells"), fmt_pct(raw.isna().sum().sum() / raw.size))
c5.metric(t("not_competed"), fmt_int((~clean["competed"]).sum()), help=t("competed_help"))

# ------------------------------------------------------------ missing values
st.subheader("1️⃣ " + t("missing_title"))
miss = (raw.isna().mean().sort_values(ascending=True)).reset_index()
miss.columns = ["column", "share"]
miss = miss[miss["share"] > 0]
fig = px.bar(miss, x="share", y="column", orientation="h", text_auto=".0%",
             color_discrete_sequence=[style.BENCH], labels={"share": t("missing_share"), "column": ""})
fig.update_layout(height=280, xaxis_tickformat=".0%", xaxis_range=[0, 1])
st.plotly_chart(fig, width="stretch")
style.story(t("missing_note"), kind="warn")

# height coverage per discipline (shows the "all or nothing" pattern)
with st.expander(t("height_cover_title")):
    cov = (clean.groupby("discipline_en" if lang() == "en" else "discipline_fr", observed=True)["height_cm"]
           .apply(lambda s: s.notna().mean()).sort_values().reset_index())
    cov.columns = ["discipline", "coverage"]
    fig = px.bar(cov, x="coverage", y="discipline", orientation="h",
                 color_discrete_sequence=[style.FOCUS], labels={"coverage": t("coverage"), "discipline": ""})
    fig.update_layout(height=900, xaxis_tickformat=".0%")
    st.plotly_chart(fig, width="stretch")

# ------------------------------------------------------------ cleaning log
st.subheader("2️⃣ " + t("log_title"))
show = log.copy()
if lang() == "fr":
    show["decision"] = [LOG_FR.get(s, (s, d))[1] for s, d in zip(show["step"], show["decision"])]
    show["step"] = [LOG_FR.get(s, (s, d))[0] for s, d in zip(show["step"], show["decision"])]
show.insert(0, "#", range(1, len(show) + 1))
show = show.rename(columns={"step": t("step"), "rows_affected": t("rows_affected"),
                            "decision": t("decision")}).set_index("#")
st.table(show)  # st.table wraps long text, easier to read than st.dataframe here

# ------------------------------------------------------------ definitions
st.subheader("3️⃣ " + t("defs_title"))
st.markdown(t("defs_text"))

# ------------------------------------------------------------ downloads
st.subheader("4️⃣ " + t("downloads"))
c1, c2 = st.columns(2)
c1.download_button("⬇️ " + t("dl_clean"), clean.to_csv(index=False).encode("utf-8"),
                   "athletes_clean.csv", "text/csv", width="stretch")
c2.download_button("⬇️ " + t("dl_log"), log.to_csv(index=False).encode("utf-8"),
                   "cleaning_log.csv", "text/csv", width="stretch")
with st.expander(t("raw_preview")):
    st.dataframe(raw.head(50), width="stretch")
