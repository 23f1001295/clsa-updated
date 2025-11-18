"""
PDF parsing with table extraction using pdfplumber and PyMuPDF
"""
import pdfplumber
import fitz  # PyMuPDF
from typing import List, Dict, Optional
import hashlib
from pathlib import Path


class PDFParser:
    """Parse PDFs and extract text, tables, and metadata"""
    
    def __init__(self):
        pass
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse PDF and return structured data.
        Returns:
        {
            "filename": str,
            "pages": [
                {
                    "page": int,
                    "text": str,
                    "tables": List[Dict],
                    "images": List[str]  # image paths if extracted
                }
            ],
            "metadata": Dict,
            "file_hash": str
        }
        """
        file_path_obj = Path(file_path)
        filename = file_path_obj.name
        
        # Calculate file hash for deduplication
        file_hash = self._calculate_hash(file_path)
        
        pages = []
        
        # Use pdfplumber for text and table extraction
        with pdfplumber.open(file_path) as pdf:
            metadata = pdf.metadata or {}
            
            for page_num, page in enumerate(pdf.pages, start=1):
                # Extract text
                text = page.extract_text() or ""
                
                # Extract tables
                tables = []
                for table in page.extract_tables():
                    if table:
                        # Convert to structured format
                        tables.append({
                            "data": table,
                            "bbox": table.bbox if hasattr(table, 'bbox') else None
                        })
                
                pages.append({
                    "page": page_num,
                    "text": text,
                    "tables": tables,
                    "images": []  # Can be enhanced to extract images
                })
        
        # Use PyMuPDF for additional metadata and image extraction if needed
        doc = fitz.open(file_path)
        for page_num, page in enumerate(doc, start=1):
            if page_num <= len(pages):
                # Add page dimensions
                pages[page_num - 1]["width"] = page.rect.width
                pages[page_num - 1]["height"] = page.rect.height
        
        doc.close()
        
        return {
            "filename": filename,
            "pages": pages,
            "metadata": metadata,
            "file_hash": file_hash,
            "total_pages": len(pages)
        }
    
    def extract_tables_advanced(self, file_path: str, page_num: Optional[int] = None) -> List[Dict]:
        """
        Advanced table extraction using Camelot or tabula-py.
        Falls back to pdfplumber if advanced libraries not available.
        """
        try:
            import camelot
            tables = camelot.read_pdf(file_path, pages=str(page_num) if page_num else "all")
            return [
                {
                    "page": int(table.page),
                    "data": table.df.values.tolist(),
                    "accuracy": table.accuracy
                }
                for table in tables
            ]
        except ImportError:
            # Fallback to pdfplumber
            tables = []
            with pdfplumber.open(file_path) as pdf:
                pages = [page_num] if page_num else range(1, len(pdf.pages) + 1)
                for page_num in pages:
                    page = pdf.pages[page_num - 1]
                    for table in page.extract_tables():
                        if table:
                            tables.append({
                                "page": page_num,
                                "data": table,
                                "accuracy": None
                            })
            return tables
    
    def _calculate_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def extract_text_by_section(self, file_path: str) -> List[Dict]:
        """
        Extract text organized by sections (e.g., for 10-K filings).
        Uses heuristics to identify section headers.
        """
        parsed = self.parse(file_path)
        sections = []
        current_section = None
        current_text = []
        
        for page_data in parsed["pages"]:
            text = page_data["text"]
            lines = text.split('\n')
            
            for line in lines:
                # Heuristic: section headers are often ALL CAPS or Title Case at start of line
                if self._is_section_header(line):
                    if current_section:
                        sections.append({
                            "title": current_section,
                            "text": "\n".join(current_text),
                            "pages": []  # Can track page ranges
                        })
                    current_section = line.strip()
                    current_text = []
                else:
                    current_text.append(line)
        
        # Add final section
        if current_section:
            sections.append({
                "title": current_section,
                "text": "\n".join(current_text),
                "pages": []
            })
        
        return sections
    
    def _is_section_header(self, line: str) -> bool:
        """Heuristic to identify section headers"""
        line = line.strip()
        if not line or len(line) < 3:
            return False
        
        # Common patterns for section headers
        if line.isupper() and len(line) < 100:
            return True
        if line.endswith(':') and len(line) < 80:
            return True
        if any(keyword in line.upper() for keyword in ['ITEM', 'PART', 'SECTION', 'TABLE OF CONTENTS']):
            return True
        
        return False

