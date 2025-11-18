class PDFAdapter:
    def __init__(self):
        pass

    def extract(self, file_path):
        # Use pdfplumber / PyMuPDF / Camelot, etc.
        # Returns extracted text, tables, with page indices/metadata
        return {
            "pages": [
                {"page": 1, "text": "Sample page 1...", "tables": []},
                {"page": 2, "text": "Sample page 2...", "tables": []},
            ],
            "filename": file_path
        }