"""RELIC-IDS web app entry point.  Run: streamlit run app.py"""
import os

import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="RELIC-IDS · Hybrid Intrusion Detection", page_icon=os.path.join(HERE, "assets", "icon.svg"),
                   layout="wide")
st.logo(os.path.join(HERE, "assets", "logo.svg"), icon_image=os.path.join(HERE, "assets", "icon.svg"), size="large")

pages = {
    "": [st.Page("pages/overview.py", title="Overview", icon=":material/space_dashboard:", default=True)],
    "Detection": [
        st.Page("pages/detect.py", title="Detect", icon=":material/radar:"),
        st.Page("pages/investigate.py", title="Investigate alerts", icon=":material/manage_search:"),
    ],
    "Research": [
        st.Page("pages/attack_lab.py", title="Attack lab", icon=":material/science:"),
        st.Page("pages/research.py", title="Research results", icon=":material/insights:"),
    ],
}
st.navigation(pages).run()

with st.sidebar:
    st.markdown(
        '<div style="margin-top:18px;padding-top:14px;border-top:1px solid #1e2938;font:400 .72rem \'IBM Plex Mono\',monospace;'
        'color:#7d8ba0;line-height:1.7">RELIC-IDS v2.0<br>Developed by Jayveer Vasava<br>&amp; Jimil Jingar<br>'
        '<a href="https://github.com/jayveervasava/relic-ids" style="color:#2ee6b6;text-decoration:none">Source code on GitHub</a></div>',
        unsafe_allow_html=True)
