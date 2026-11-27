"""Human-facing dashboard for the OCR document analysis API."""

from __future__ import annotations

import json
import os

import requests
import streamlit as st

API_URL = os.getenv("OCR_API_URL", "http://127.0.0.1:8000/api/v1/analyze")

st.set_page_config(page_title="AI OCR Document Analysis", page_icon="📄", layout="wide")
st.title("📄 AI-Powered OCR Document Analysis")
st.caption("Upload an image for local preprocessing, ResNet classification, Tesseract OCR, and document-aware fields.")


def run_analysis(upload) -> dict:
    """Send a selected document to the locally configured analysis API."""
    files = {"file": (upload.name, upload.getvalue(), upload.type or "application/octet-stream")}
    response = requests.post(API_URL, files=files, timeout=180)
    if not response.ok:
        detail = response.json().get("detail", response.text)
        raise RuntimeError(detail)
    return response.json()


uploaded = st.file_uploader("Document image", type=["png", "jpg", "jpeg"])
if uploaded:
    preview, action = st.columns((2, 1))
    with preview:
        if uploaded.type and uploaded.type.startswith("image/"):
            st.image(uploaded, caption=uploaded.name, use_container_width=True)
    with action:
        if st.button("Analyze document", type="primary", use_container_width=True):
            with st.spinner("Running preprocessing, OCR, and AI analysis…"):
                try:
                    st.session_state["result"] = run_analysis(uploaded)
                    st.session_state.pop("error", None)
                except Exception as exc:
                    st.session_state["error"] = str(exc)

if st.session_state.get("error"):
    st.error(st.session_state["error"])

result = st.session_state.get("result")
if result:
    analysis = result["analysis"]
    st.success(f"Completed in {result['processing_ms']} ms")
    fields, pages, raw = st.tabs(["Extracted fields", "Page text", "JSON export"])
    with fields:
        st.subheader(analysis["document_type"].replace("_", " ").title())
        st.write(analysis["summary"])
        st.caption(f"Classification confidence: {analysis['classification_confidence']:.1%} · OCR confidence: {analysis['ocr_confidence']:.1%}")
        if analysis["needs_review"]:
            st.warning("Needs review: " + (analysis["review_reason"] or "low confidence"))
        st.json(analysis["key_fields"])
        for number, table in enumerate(analysis["tables"], start=1):
            st.subheader(f"Table {number}")
            st.dataframe(table, use_container_width=True)
    with pages:
        for page in result["pages"]:
            with st.expander(f"Page {page['page_number']}", expanded=page["page_number"] == 1):
                st.text(page["text"])
    with raw:
        payload = json.dumps(result, indent=2, ensure_ascii=False)
        st.download_button("Download result JSON", payload, file_name="ocr_analysis.json", mime="application/json")
        st.code(payload, language="json")
