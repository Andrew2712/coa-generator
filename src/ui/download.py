import streamlit as st

from src.services.export_service import zip_certificates


def show_bulk_download(results):
    st.download_button(
        "Download all as ZIP",
        zip_certificates(results),
        file_name="coa_certificates.zip",
        mime="application/zip",
        use_container_width=True,
    )


def show_downloads(results):
    st.subheader("Download certificates")
    for result in results:
        details, docx_action = st.columns([3, 1])
        details.markdown(f'<div class="coa-download-name">📄 {result.filename}</div><div class="coa-download-meta">Batch {result.batch_number} · Word document</div>', unsafe_allow_html=True)
        docx_action.download_button("Download DOCX", result.content,
                                     file_name=result.filename,
                                     mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                     key=f"download-docx-{result.batch_number}", use_container_width=True)
        st.divider()
