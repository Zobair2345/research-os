
from pathlib import Path
import streamlit.components.v1 as components

FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"

_pdf_selector = components.declare_component(
    "researchos_pdf_selector",
    path=str(FRONTEND_DIR)
)


def pdf_selector(pdf_bytes, key="research_pdf"):
    if not pdf_bytes:
        return None

    return _pdf_selector(
        pdf_data=list(pdf_bytes),
        key=key,
        default=None
    )
