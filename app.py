"""
Paris 2024 – Olympic performance dashboard
Entry point of the Streamlit app:  streamlit run app.py

app.py does 3 things:
 1. page config + language setting (FR / EN)
 2. the sidebar filters, shared by every page
 3. the navigation between pages (st.navigation)
"""

import streamlit as st

st.set_page_config(page_title="Paris 2024 · Olympic performance", page_icon="🏅",
                   layout="wide")

from src import style  # noqa: E402  (sets the plotly theme)
from src.data import load_data  # noqa: E402
from src.i18n import t, country, discipline  # noqa: E402

st.markdown(style.CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------- defaults
DEFAULTS = {"lang": "fr", "focus": "France", "bench": "États-Unis d'Amérique",
            "genders": ["F", "M"], "disciplines": [], "age_range": (11, 69),
            "competed_only": True}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)


def synced(widget, label, options, state_key, **kw):
    """Streamlit keeps the old labels of a selected value when format_func changes
    (e.g. after switching language). Fix: one widget key per language, kept in
    sync with the 'real' value stored in st.session_state[state_key]."""
    wkey = f"{state_key}__{st.session_state.lang}"
    st.session_state[wkey] = st.session_state[state_key]

    def copy_back():
        st.session_state[state_key] = st.session_state[wkey]

    return widget(label, options, key=wkey, on_change=copy_back, **kw)


def reset_filters():
    for k in ["genders", "disciplines", "age_range", "competed_only"]:
        st.session_state[k] = DEFAULTS[k]


df = load_data()

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    # Settings first, so the language can be changed from any page
    with st.expander("⚙️ " + t("settings"), expanded=False):
        st.radio(t("language"), ["fr", "en"], key="lang", horizontal=True,
                 format_func=lambda x: {"fr": "🇫🇷 Français", "en": "🇬🇧 English"}[x])

    st.header("🔎 " + t("filters"))

    countries = sorted(df["country_fr"].unique(), key=country)
    synced(st.selectbox, t("focus_country"), countries, "focus", format_func=country,
           help=t("focus_help"))
    synced(st.multiselect, t("gender"), ["F", "M"], "genders",
           format_func=lambda g: t("women") if g == "F" else t("men"))
    disciplines = sorted(df["discipline_fr"].unique(), key=discipline)
    synced(st.multiselect, t("disciplines"), disciplines, "disciplines",
           format_func=discipline, placeholder=t("all_disciplines"))
    st.slider(t("age"), 11, 69, key="age_range")
    st.toggle(t("competed_only"), key="competed_only", help=t("competed_help"))
    st.button("↺ " + t("reset"), on_click=reset_filters, width="stretch")

    if not st.session_state.genders:
        st.warning(t("no_gender"))

    st.caption(t("source_caption"))

# ---------------------------------------------------------------- pages
pages = [
    st.Page("src/pages/overview.py", title=t("p_overview"), icon="🏠", default=True),
    st.Page("src/pages/benchmark.py", title=t("p_benchmark"), icon="🌍"),
    st.Page("src/pages/disciplines.py", title=t("p_disciplines"), icon="🏟️"),
    st.Page("src/pages/profiles.py", title=t("p_profiles"), icon="🧍"),
    st.Page("src/pages/venues.py", title=t("p_venues"), icon="🗺️"),
    st.Page("src/pages/quality.py", title=t("p_quality"), icon="🧹"),
    st.Page("src/pages/decision.py", title=t("p_decision"), icon="🎯"),

]
st.navigation(pages).run()
