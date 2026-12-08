import pandas as pd
import streamlit as st

from src.exceptions import WorkbookValidationError
from src.utils.date_utils import parse_date

def review_batches(batches):
    reviewed = []
    st.subheader("Review extracted certificates")
    st.caption("Review each batch card. Edit product details, dates, quantity, container numbers, and measurements. Property names and specifications remain linked to their source rows.")
    for i, batch in enumerate(batches):
        with st.expander(f"Batch {batch.batch_number}", expanded=len(batches) == 1):
            c1, c2 = st.columns(2)
            batch.product.name = c1.text_input("Product heading", batch.product.name, key=f"product-{i}")
            batch.product.subtitle = c2.text_input("Product subtitle", batch.product.subtitle, key=f"subtitle-{i}")
            batch.batch_number = st.text_input("Batch number", batch.batch_number, key=f"batch-{i}")
            batch.quantity_kg = c1.number_input("Quantity (kg)", min_value=0.0, value=float(batch.quantity_kg), key=f"qty-{i}")
            batch.container_numbers = [v.strip() for v in c2.text_input("Container No.", ", ".join(batch.container_numbers), key=f"container-{i}").split(",") if v.strip()]
            d1, d2 = st.columns(2)
            production_text = d1.text_input("Production date (DD/MM/YYYY)", batch.production_date.strftime("%d/%m/%Y") if batch.production_date else "", key=f"production-{i}")
            expiry_text = d2.text_input("Expiry date (DD/MM/YYYY)", batch.expiry_date.strftime("%d/%m/%Y") if batch.expiry_date else "", key=f"expiry-{i}")
            batch.production_date = _parse_optional_date(production_text, "Production date", batch.batch_number)
            batch.expiry_date = _parse_optional_date(expiry_text, "Expiry date", batch.batch_number)
            frame = pd.DataFrame([{
                "Property": item.display_property_name,
                "UOM": item.uom,
                "Specification": item.normalized_specification,
                "Measurement": item.measurement,
            } for item in batch.analysis_items])
            edited = st.data_editor(frame, hide_index=True, use_container_width=True, disabled=["Property", "UOM", "Specification"], key=f"measurements-{i}")
            for item, value in zip(batch.analysis_items, edited["Measurement"].tolist()):
                item.measurement = "" if pd.isna(value) else str(value)
            reviewed.append(batch)
    return reviewed


def _parse_optional_date(value, label, batch_number):
    if not value.strip():
        st.warning(f"{label} is missing for batch {batch_number}. Enter it in the review form before generating.")
        st.caption("This date is optional. You can still generate the certificate without it.")
        return None
    try:
        return parse_date(value)
    except WorkbookValidationError as exc:
        st.warning(f"{label} for batch {batch_number}: {exc}")
        return None
