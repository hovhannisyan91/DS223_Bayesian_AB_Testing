"""Streamlit entry point with explicit navigation across three product pages."""

import streamlit as st

st.set_page_config(
    page_title="Bayesian Carousel Bandits",
    page_icon="🎠",
    layout="wide",
)

navigation = st.navigation(
    [
        st.Page("pages/Create_Carousels.py", title="Create Carousels", default=True),
        st.Page("pages/Interaction.py", title="Interaction"),
        st.Page("pages/Analytics.py", title="Analytics",),
    ]
)

navigation.run()
