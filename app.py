"""Streamlit UI: upload -> profile -> chat-driven cleaning -> stats/charts -> download.

Run with: streamlit run app.py
"""
from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from core.intent import parse_command
from core.profiling import clean_column, profile_columns, suggest_strategy
from core.stats import describe_dataset, naive_forecast, series_for_plot

st.set_page_config(page_title="Data Cleaning Chat", layout="wide")
st.title("Data Cleaning Chat")
st.caption(
    "Upload a CSV/Excel/JSON file, then type what you want in plain English: "
    "\"fill missing age with median\", \"describe\", \"plot income\", \"forecast sales\"."
)

if "df" not in st.session_state:
    st.session_state.df = None
if "history" not in st.session_state:
    st.session_state.history = []


def load_file(uploaded) -> pd.DataFrame:
    name = uploaded.name.lower()
    data = uploaded.read()
    if name.endswith(".csv"):
        return pd.read_csv(io.BytesIO(data))
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(data))
    if name.endswith(".json"):
        return pd.read_json(io.BytesIO(data))
    raise ValueError("unsupported file type - use CSV, Excel, or JSON")


uploaded = st.file_uploader("Upload dataset", type=["csv", "xlsx", "xls", "json"])
if uploaded is not None and st.session_state.df is None:
    st.session_state.df = load_file(uploaded)

df = st.session_state.df

if df is None:
    st.info("Upload a file to get started.")
    st.stop()

st.subheader("Profile")
profile = profile_columns(df)
st.dataframe(profile, use_container_width=True)

st.subheader("Talk to your data")
command = st.text_input("Command", placeholder="fill missing age with median")
if st.button("Run") and command:
    intent = parse_command(command, list(df.columns))
    st.session_state.history.append((command, intent.as_dict()))

    if intent.action == "impute":
        column = intent.column or (profile.loc[profile.null_count.idxmax(), "column"] if profile.null_count.max() else None)
        strategy = intent.strategy or (suggest_strategy(df, column) if column else None)
        if not column:
            st.warning("Couldn't tell which column - mention its name, e.g. \"fill age with median\".")
        else:
            st.session_state.df = clean_column(df, column, strategy)
            st.success(f"Applied '{strategy}' to column '{column}'.")
            st.rerun()

    elif intent.action == "describe":
        st.dataframe(describe_dataset(df), use_container_width=True)

    elif intent.action == "plot":
        if not intent.column:
            st.warning("Mention a column to plot, e.g. \"plot income\".")
        else:
            st.line_chart(series_for_plot(df, intent.column))

    elif intent.action == "forecast":
        if not intent.column:
            st.warning("Mention a column to forecast, e.g. \"forecast sales\".")
        else:
            st.line_chart(naive_forecast(df, intent.column))

    else:
        st.warning("Didn't understand that. Try: fill/impute, describe, plot, or forecast + a column name.")

if st.session_state.history:
    with st.expander("Command history"):
        for cmd, parsed in st.session_state.history:
            st.write(f"`{cmd}` -> {parsed}")

st.subheader("Download cleaned data")
st.download_button(
    "Download CSV",
    df.to_csv(index=False).encode("utf-8"),
    file_name="cleaned.csv",
    mime="text/csv",
)
