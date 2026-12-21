"""Optional Streamlit host. Run with streamlit run streamlit_app.py."""
import streamlit as st
import streamlit.components.v1 as components
from standalone import html
st.set_page_config(page_title='BazaarPK',layout='wide',initial_sidebar_state='collapsed')
components.html(html(),height=980,scrolling=True)
