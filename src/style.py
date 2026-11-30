"""
style.py
--------
One colour system for the whole dashboard, so the same thing always has the
same colour on every page:
- the focus country (France by default) is always BLUE
- the benchmark country is always ORANGE
- every other nation is GREY (context, not the story)
- above / below expectation uses a diverging blue <-> red scale with grey in the middle
- gold / silver / bronze keep their "natural" colours (people expect them)
"""

import plotly.express as px
import plotly.io as pio

FOCUS = "#257de0"
BENCH = "#f47230"
OTHER = "#c4c4c4"
WORLD = "#666666"
GOLD, SILVER, BRONZE = "#d4a017", "#a7a9ac", "#b06d34"
WOMEN, MEN = "#6a4ce2", "#00b894"   # neutral identity colours (no pink/blue cliché)
POS, NEG = "#257de0", "#ec4647"
DIVERGING = ["#ec4647", "#f4a3a3", "#efefef", "#9dc8f7", "#257de0"]
SEQUENTIAL = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
MEDAL_COLORS = {"gold": GOLD, "silver": SILVER, "bronze": BRONZE}

# Plotly default look: white background, light grid, same font everywhere
pio.templates["paris"] = pio.templates["plotly_white"]
pio.templates["paris"].layout.update(
    font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=13, color="#191919"),
    title=dict(font=dict(size=16)),
    margin=dict(l=10, r=10, t=50, b=10),
    hoverlabel=dict(bgcolor="white", font_size=13),
    xaxis=dict(gridcolor="#eeeeee", zerolinecolor="#cccccc"),
    yaxis=dict(gridcolor="#eeeeee", zerolinecolor="#cccccc"),
)
pio.templates.default = "paris"
px.defaults.template = "paris"

CSS = """
<style>
div[data-testid="stMetric"] {
    background: #f7f9fc; border: 1px solid #e3e8ef; border-radius: 10px;
    padding: 12px 14px;
}
div[data-testid="stMetricLabel"] p { font-size: 0.85rem; color: #555; }
.story { background:#f4f8fe; border-left:4px solid #257de0; padding:10px 14px;
         border-radius:6px; margin: 6px 0 14px 0; }
.warn  { background:#fff6ef; border-left:4px solid #f47230; padding:10px 14px;
         border-radius:6px; margin: 6px 0 14px 0; }
.small { color:#666; font-size:0.85rem; }
</style>
"""


def story(text, kind="story"):
    """Coloured box used for the narrative / reading notes under charts."""
    import streamlit as st
    st.markdown(f'<div class="{kind}">{text}</div>', unsafe_allow_html=True)
