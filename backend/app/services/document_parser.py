import os
import re
from pathlib import Path
import fitz  # PyMuPDF
import docx
from app.core.exceptions import DocumentParsingException


class DocumentParser:
    """Service for extracting clean text and document metadata from PDF and DOCX files."""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> dict:
        """Extract text from PDF using PyMuPDF (fitz)."""
        try:
            doc = fitz.open(file_path)
            full_text = []
            page_count = len(doc)

            for page_num in range(page_count):
                page = doc.load_page(page_num)
                text = page.get_text("text")
                if text.strip():
                    full_text.append(text.strip())

            doc.close()
            combined_text = "\n\n".join(full_text)
            cleaned_text = DocumentParser._clean_text(combined_text)

            if not cleaned_text.strip():
                raise DocumentParsingException("The PDF file appears to be empty or contains no selectable text.")

            words = cleaned_text.split()
            return {
                "raw_text": cleaned_text,
                "char_count": len(cleaned_text),
                "word_count": len(words),
                "page_count": page_count,
                "file_type": "pdf",
            }
        except DocumentParsingException:
            raise
        except Exception as e:
            raise DocumentParsingException(f"Error parsing PDF file: {str(e)}")

    @staticmethod
    def extract_text_from_docx(file_path: str) -> dict:
        """Extract text from DOCX file using python-docx."""
        try:
            doc = docx.Document(file_path)
            paragraphs = []

            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if text:
                    paragraphs.append(text)

            # Also check tables in docx
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        paragraphs.append(" | ".join(row_text))

            combined_text = "\n".join(paragraphs)
            cleaned_text = DocumentParser._clean_text(combined_text)

            if not cleaned_text.strip():
                raise DocumentParsingException("The DOCX file appears to be empty or contains no text.")

            words = cleaned_text.split()
            return {
                "raw_text": cleaned_text,
                "char_count": len(cleaned_text),
                "word_count": len(words),
                "page_count": 1,  # DOCX doesn't store explicit page count without rendering engine
                "file_type": "docx",
            }
        except DocumentParsingException:
            raise
        except Exception as e:
            raise DocumentParsingException(f"Error parsing DOCX file: {str(e)}")

    @staticmethod
    def parse_document(file_path: str) -> dict:
        """Route parsing to PDF or DOCX parser based on file extension."""
        ext = Path(file_path).suffix.lower()
        if ext == ".pdf":
            return DocumentParser.extract_text_from_pdf(file_path)
        elif ext == ".docx":
            return DocumentParser.extract_text_from_docx(file_path)
        else:
            raise DocumentParsingException(f"Unsupported file format '{ext}' for document parsing.")

    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean and normalize extracted text whitespace."""
        # Replace multiple spaces with a single space
        text = re.sub(r"[ \t]+", " ", text)
        # Normalize excessive newlines (more than 2 to 2)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
