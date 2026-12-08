import streamlit as st

from src.services.export_service import zip_certificates
from src.services.pdf_service import PdfConversionError, convert_docx_to_pdf


def show_downloads(results):
    st.subheader("Download certificates")
    for result in results:
        details, docx_action, pdf_action = st.columns([2.6, 1, 1])
        details.markdown(f'<div class="coa-download-name">📄 {result.filename}</div><div class="coa-download-meta">Batch {result.batch_number} · Word document</div>', unsafe_allow_html=True)
        docx_action.download_button("Download DOCX", result.content,
                                     file_name=result.filename,
                                     mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                     key=f"download-docx-{result.batch_number}", use_container_width=True)
        try:
            pdf_content = convert_docx_to_pdf(result.content, result.filename)
            pdf_action.download_button("Download PDF", pdf_content,
                                       file_name=f"{result.filename.rsplit('.', 1)[0]}.pdf",
                                       mime="application/pdf",
                                       key=f"download-pdf-{result.batch_number}", use_container_width=True)
        except PdfConversionError as exc:
            pdf_action.button("Download PDF", key=f"pdf-unavailable-{result.batch_number}",
                              use_container_width=True, disabled=True,
                              help=str(exc))
            st.caption(str(exc))
        st.divider()
    if len(results) > 1:
        details, action = st.columns([3, 1])
        details.markdown('<div class="coa-zip-title">⬇ Download complete batch set</div><div class="coa-zip-help">All generated certificates in one ZIP archive.</div>', unsafe_allow_html=True)
        action.download_button("Download all as ZIP", zip_certificates(results),
                               file_name="coa_certificates.zip", mime="application/zip",
                               use_container_width=True)
