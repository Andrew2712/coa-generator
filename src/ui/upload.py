import streamlit as st


def upload_workbook():
    return st.file_uploader("Upload an Excel workbook", type=["xlsx"], max_upload_size=25)
