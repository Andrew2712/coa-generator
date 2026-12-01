import hashlib
import streamlit as st

from src.config import MAX_UPLOAD_BYTES, TEMPLATE_PATH
from src.exceptions import CoAError
from src.services.certificate_generator import generate_all
from src.services.extraction_service import extract_workbook
from src.ui.download import show_downloads
from src.ui.preview import review_batches
from src.ui.upload import upload_workbook

st.set_page_config(page_title="Certificate of Analysis Generator", page_icon="📄", layout="wide")
st.title("Certificate of Analysis Generator")
st.write("Upload an Excel workbook to extract batches, review the values, and generate certificates from the supplied Word template.")
uploaded = upload_workbook()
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
            st.success(f"Found {len(batches)} validated batch{'es' if len(batches) != 1 else ''}.")
            reviewed = review_batches(batches)
            if st.button("Generate certificates", type="primary"):
                results = generate_all(reviewed, TEMPLATE_PATH)
                st.session_state["coa_results"] = results
            if st.session_state.get("coa_results"):
                show_downloads(st.session_state["coa_results"])
        except CoAError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Unexpected processing error: {exc}")
            st.exception(exc)
