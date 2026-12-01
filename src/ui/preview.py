import pandas as pd
import streamlit as st


def review_batches(batches):
    reviewed = []
    st.subheader("Review extracted certificates")
    st.caption("Edit product, subtitle, batch details, container numbers, or measurements before generating. Source specifications and property names remain tied to their Excel rows.")
    for i, batch in enumerate(batches):
        with st.expander(f"Batch {batch.batch_number}", expanded=len(batches) == 1):
            c1, c2 = st.columns(2)
            batch.product.name = c1.text_input("Product heading", batch.product.name, key=f"product-{i}")
            batch.product.subtitle = c2.text_input("Product subtitle", batch.product.subtitle, key=f"subtitle-{i}")
            batch.batch_number = st.text_input("Batch number", batch.batch_number, key=f"batch-{i}")
            batch.quantity_kg = c1.number_input("Quantity (kg)", min_value=0.0, value=float(batch.quantity_kg), key=f"qty-{i}")
            batch.container_numbers = [v.strip() for v in c2.text_input("Container No.", ", ".join(batch.container_numbers), key=f"container-{i}").split(",") if v.strip()]
            d1, d2 = st.columns(2)
            batch.production_date = d1.date_input("Production date", batch.production_date, key=f"production-{i}")
            batch.expiry_date = d2.date_input("Expiry date", batch.expiry_date, key=f"expiry-{i}")
            frame = pd.DataFrame([{
                "Property": item.display_property_name,
                "UOM": item.uom,
                "Specification": item.normalized_specification,
                "Measurement": item.measurement,
            } for item in batch.analysis_items])
            edited = st.data_editor(frame, hide_index=True, use_container_width=True, disabled=["Property", "UOM", "Specification"], key=f"measurements-{i}")
            for item, value in zip(batch.analysis_items, edited["Measurement"].tolist()):
                item.measurement = str(value)
            reviewed.append(batch)
    return reviewed
