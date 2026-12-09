
import streamlit as st
from data_loader import load_data

st.set_page_config(
    page_title="COD Reconciliation",
    layout="wide"
)

st.title("Rider COD Cash Reconciliation")

expected, collections = load_data()

st.subheader("Expected COD Data")
st.dataframe(expected)

st.subheader("Actual Collection Data")
st.dataframe(collections)
