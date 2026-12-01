import streamlit as st

from src.services.export_service import zip_certificates


def show_downloads(results):
    st.subheader("Download certificates")
    for result in results:
        st.download_button(f"Download {result.filename}", result.content,
                           file_name=result.filename,
                           mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                           key=f"download-{result.batch_number}")
    if len(results) > 1:
        st.download_button("Download all as ZIP", zip_certificates(results),
                           file_name="coa_certificates.zip", mime="application/zip")
