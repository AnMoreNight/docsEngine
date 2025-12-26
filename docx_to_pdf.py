"""
Convert Word (.docx) documents to PDF.
Uses docx2pdf library which works cross-platform.
"""
from typing import Optional
import os
import platform


class DocxToPdfConverter:
    """Converts Word documents to PDF."""
    
    def __init__(self, output_dir: str = "output"):
        """Initialize converter.
        
        Args:
            output_dir: Directory to save converted PDFs
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Check if required dependencies are available."""
        try:
            import docx2pdf
            self.converter_available = True
        except ImportError:
            self.converter_available = False
            raise ImportError(
                "docx2pdf is required for PDF conversion. "
                "Install it with: pip install docx2pdf\n"
                "Note: On Windows, Microsoft Word must be installed. "
                "On Linux/Mac, LibreOffice must be installed."
            )
    
    def convert(self, docx_path: str, pdf_path: Optional[str] = None) -> str:
        """Convert Word document to PDF.
        
        Args:
            docx_path: Path to input .docx file
            pdf_path: Optional path for output PDF (defaults to same name with .pdf extension)
            
        Returns:
            Path to generated PDF file
            
        Raises:
            FileNotFoundError: If docx_path doesn't exist
            Exception: If conversion fails
        """
        if not os.path.exists(docx_path):
            raise FileNotFoundError(f"Word document not found: {docx_path}")
        
        # Generate PDF path if not provided
        if pdf_path is None:
            pdf_path = os.path.splitext(docx_path)[0] + '.pdf'
        
        # Ensure output directory exists
        pdf_dir = os.path.dirname(pdf_path)
        if pdf_dir:
            os.makedirs(pdf_dir, exist_ok=True)
        
        try:
            from docx2pdf import convert
            
            # Convert docx to pdf
            # docx2pdf.convert() can take either a file path or directory
            # We'll use the file path directly
            convert(docx_path, pdf_path)
            
            if not os.path.exists(pdf_path):
                raise Exception(f"PDF conversion failed: {pdf_path} was not created")
            
            return pdf_path
            
        except Exception as e:
            system = platform.system()
            if system == 'Windows':
                error_msg = (
                    f"PDF conversion failed. Make sure Microsoft Word is installed.\n"
                    f"Error: {str(e)}\n"
                    f"On Windows, docx2pdf requires Microsoft Word to be installed."
                )
            else:
                error_msg = (
                    f"PDF conversion failed. Make sure LibreOffice is installed.\n"
                    f"Error: {str(e)}\n"
                    f"Install LibreOffice: sudo apt-get install libreoffice (Ubuntu/Debian) "
                    f"or brew install --cask libreoffice (macOS)"
                )
            raise Exception(error_msg) from e

