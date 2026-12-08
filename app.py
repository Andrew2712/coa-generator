import hashlib
import streamlit as st

from src.config import MAX_UPLOAD_BYTES, TEMPLATE_PATH
from src.exceptions import CoAError
from src.services.certificate_generator import generate_all
from src.services.extraction_service import extract_workbook
from src.services.validation_service import validate_batches
from src.ui.download import show_bulk_download, show_downloads
from src.ui.preview import review_batches
from src.ui.theme import apply_theme
from src.ui.upload import upload_workbook

st.set_page_config(page_title="Certificate of Analysis Generator", page_icon="📄", layout="wide")
apply_theme()
with st.container(border=True):
    st.markdown(
        """
        <div class="coa-hero">
          <div class="coa-brand-mark">COA</div>
          <div>
            <div class="coa-eyebrow">QUALITY DOCUMENT AUTOMATION</div>
            <h1 class="coa-title">Certificate of Analysis Generator</h1>
            <p class="coa-subtitle">Turn Excel batch results into clear, reviewable certificates using your approved Word template.</p>
          </div>
          <div class="coa-hero-tag">EXCEL&nbsp; → &nbsp;WORD</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="coa-section-title"><span class="coa-upload-icon">▦</span>Upload source workbook</div>', unsafe_allow_html=True)
    st.markdown('<p class="coa-section-help">Choose an .xlsx file. The app will identify batches, extract their results, and prepare them for review.</p>', unsafe_allow_html=True)
    uploaded = upload_workbook()
    st.caption("Shared product details apply to every detected batch. A quantity in a batch header, such as 123456 (24MT), is used for that batch; a shared total is never divided automatically.")
    if uploaded is not None:
        source_digest = hashlib.sha256(uploaded.getvalue()).hexdigest()
        if st.session_state.get("coa_source_digest") != source_digest:
            st.session_state.pop("coa_results", None)
            st.session_state["coa_source_digest"] = source_digest
        if uploaded.size > MAX_UPLOAD_BYTES:
            st.error("The workbook exceeds the 25 MB upload limit.")
        elif not TEMPLATE_PATH.exists():
            st.error(f"The certificate template is missing: {TEMPLATE_PATH}")
        else:
            try:
                batches = extract_workbook(uploaded.getvalue())
                st.markdown(
                    f'<div class="coa-status"><span class="coa-status-dot"></span><div><div class="coa-status-title">Workbook validated</div><div class="coa-status-detail">Found {len(batches)} batch{"es" if len(batches) != 1 else ""} ready for review.</div></div></div>',
                    unsafe_allow_html=True,
                )
                generate_action, download_action = st.columns(2)
                generate_clicked = generate_action.button(
                    "Generate certificates", type="primary", use_container_width=True
                )
                # Draw downloads above review after generation uses the current edits.
                downloads_section = st.container()
                reviewed = review_batches(batches)
                if generate_clicked:
                    validate_batches(reviewed)
                    results = generate_all(reviewed, TEMPLATE_PATH)
                    st.session_state["coa_results"] = results
                if st.session_state.get("coa_results"):
                    with download_action:
                        show_bulk_download(st.session_state["coa_results"])
                    with downloads_section:
                        show_downloads(st.session_state["coa_results"])
            except CoAError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Unexpected processing error: {exc}")
                st.exception(exc)
