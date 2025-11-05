import streamlit as st
import pytesseract
import zipfile
import tempfile
import os
from PIL import Image
from pdf2image import convert_from_path

# -------------------- Streamlit Setup --------------------
st.set_page_config(page_title="Perfect OCR App", layout="wide")
st.title("📘 Perfect OCR App (Stable Version)")
st.caption("Handles ZIP, PDF, and Images up to ~200 MB")

# -------------------- OCR Core Function --------------------
def extract_text_from_image(img, lang="eng"):
    """Perform OCR on a PIL image."""
    try:
        return pytesseract.image_to_string(img, lang=lang)
    except Exception as e:
        return f"[OCR Error: {e}]"

def extract_text_from_pdf(pdf_path, lang="eng"):
    """Convert PDF to images and OCR each page."""
    try:
        pages = convert_from_path(pdf_path)
        text_output = []
        for i, page in enumerate(pages):
            st.write(f"OCR on Page {i+1}/{len(pages)}...")
            text_output.append(extract_text_from_image(page, lang))
        return "\n\n".join(text_output)
    except Exception as e:
        return f"[PDF OCR Error: {e}]"

def extract_text_from_zip(zip_path, lang="eng"):
    """Extract images from ZIP and perform OCR."""
    text_output = []
    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                zip_ref.extractall(tmpdir)
        except Exception as e:
            return f"[ZIP Extract Error: {e}]"

        files = sorted(
            [os.path.join(tmpdir, f) for f in os.listdir(tmpdir)
             if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        )

        if not files:
            return "[No valid image files found in ZIP.]"

        progress = st.progress(0)
        for i, img_path in enumerate(files):
            try:
                text = extract_text_from_image(Image.open(img_path), lang)
                text_output.append(f"\n--- {os.path.basename(img_path)} ---\n{text}")
            except Exception as e:
                text_output.append(f"[Error on {img_path}: {e}]")
            progress.progress((i + 1) / len(files))
        progress.empty()
    return "\n\n".join(text_output)

# -------------------- Streamlit UI --------------------
uploaded = st.file_uploader(
    "📂 Upload Image / PDF / ZIP (up to 200 MB)",
    type=["jpg", "jpeg", "png", "pdf", "zip"]
)

ocr_lang = st.selectbox("Select OCR Language", ["eng", "hin", "ben"], index=0)

if uploaded:
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded.read())
        tmp.flush()
        file_path = tmp.name

    st.info("Processing file... please wait ⏳")

    if uploaded.name.lower().endswith(".zip"):
        ocr_result = extract_text_from_zip(file_path, ocr_lang)
    elif uploaded.name.lower().endswith(".pdf"):
        ocr_result = extract_text_from_pdf(file_path, ocr_lang)
    elif uploaded.name.lower().endswith((".jpg", ".jpeg", ".png")):
        ocr_result = extract_text_from_image(Image.open(file_path), ocr_lang)
    else:
        st.error("Unsupported file type!")
        st.stop()

    # -------------------- Results --------------------
    st.success("✅ OCR Completed Successfully!")
    st.subheader("🧾 Extracted Text")
    st.text_area("OCR Output", ocr_result[:5000], height=300)
    st.download_button("💾 Download OCR Result", ocr_result, file_name="ocr_output.txt")

st.markdown("---")
st.caption("Developed by Sayantan Roy — Minimal, Stable OCR Streamlit App (v1.0)")
