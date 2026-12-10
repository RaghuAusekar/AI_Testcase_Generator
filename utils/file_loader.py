from io import BytesIO
from pypdf import PdfReader
from docx import Document


def extract_text_from_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return ""

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.read()

    if file_name.endswith(".txt") or file_name.endswith(".md"):
        return file_bytes.decode("utf-8", errors="ignore")

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)

    if file_name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)

    return ""


def extract_text_from_pdf(file_bytes):
    text = ""

    try:
        pdf_reader = PdfReader(BytesIO(file_bytes))

        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    except Exception:
        text = ""

    return text


def extract_text_from_docx(file_bytes):
    text = ""

    try:
        document = Document(BytesIO(file_bytes))

        for paragraph in document.paragraphs:
            if paragraph.text:
                text += paragraph.text + "\n"

    except Exception:
        text = ""

    return text