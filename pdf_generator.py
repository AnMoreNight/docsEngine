"""
PDF document generator using reportlab.
Supports Japanese fonts and preserves formatting from Google Docs.
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.lib.colors import black
from typing import Optional, List, Dict, Any
import os
import platform


class PDFGenerator:
    """Generates PDF documents from text content with formatting support."""
    
    def __init__(self, output_dir: str = "output"):
        """Initialize PDF generator.
        
        Args:
            output_dir: Directory to save generated PDFs
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self._style_counter = 0  # Counter for unique style names
        self._setup_japanese_fonts()
        self._setup_styles()
    
    def _setup_japanese_fonts(self):
        """Setup Japanese font support using system fonts or fallback."""
        try:
            # Try to use system Japanese fonts
            system = platform.system()
            japanese_fonts = []
            
            if system == 'Windows':
                # Windows Japanese fonts
                japanese_fonts = [
                    ('C:/Windows/Fonts/msgothic.ttc', 'MS Gothic'),
                    ('C:/Windows/Fonts/msmincho.ttc', 'MS Mincho'),
                    ('C:/Windows/Fonts/meiryo.ttc', 'Meiryo'),
                ]
            elif system == 'Darwin':  # macOS
                japanese_fonts = [
                    ('/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc', 'Hiragino Sans'),
                    ('/System/Library/Fonts/ヒラギノ明朝 W3.ttc', 'Hiragino Mincho'),
                ]
            elif system == 'Linux':
                japanese_fonts = [
                    ('/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc', 'Noto Sans CJK'),
                    ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 'Noto Sans CJK'),
                ]
            
            # Try to register a Japanese font
            self.japanese_font_name = None
            for font_path, font_name in japanese_fonts:
                if os.path.exists(font_path):
                    try:
                        # Register TTF/TTC font
                        # TTC files may need special handling, try TTFont first
                        pdfmetrics.registerFont(TTFont(font_name, font_path))
                        self.japanese_font_name = font_name
                        break
                    except Exception as e:
                        # If TTFont fails, try with fontNumber parameter for TTC
                        try:
                            if font_path.endswith('.ttc'):
                                # TTC files may need fontNumber parameter
                                pdfmetrics.registerFont(TTFont(font_name, font_path, subfontIndex=0))
                                self.japanese_font_name = font_name
                                break
                            else:
                                continue
                        except:
                            continue
            
            # If no TTF/TTC found, use Unicode CID font (built-in support for CJK)
            if not self.japanese_font_name:
                try:
                    # Use HeiseiKakuGo-W5 for Japanese (built into reportlab)
                    pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
                    self.japanese_font_name = 'HeiseiKakuGo-W5'
                except:
                    try:
                        # Try HeiseiMin-W3 as alternative
                        pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))
                        self.japanese_font_name = 'HeiseiMin-W3'
                    except:
                        # Final fallback - use Helvetica (may show boxes for Japanese)
                        self.japanese_font_name = 'Helvetica'
                    
        except Exception as e:
            # Fallback to Helvetica if font setup fails
            self.japanese_font_name = 'Helvetica'
    
    def _setup_styles(self):
        """Setup paragraph styles for PDF."""
        self.styles = getSampleStyleSheet()
        
        # Base font name (use Japanese font if available)
        base_font = self.japanese_font_name or 'Helvetica'
        bold_font = base_font  # Same font for bold (reportlab handles bold via style)
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=black,
            spaceAfter=12,
            alignment=TA_LEFT,
            fontName=base_font
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=12,
            textColor=black,
            spaceAfter=6,
            spaceBefore=12,
            alignment=TA_LEFT,
            fontName=base_font
        ))
        
        # Body style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=black,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName=base_font,
            leading=14
        ))
    
    def generate(self, content: Any, filename: str) -> str:
        """Generate PDF from content.
        
        Args:
            content: Either plain text string or list of structured paragraphs from Google Docs
            filename: Output filename (without extension)
            
        Returns:
            Path to generated PDF file
        """
        output_path = os.path.join(self.output_dir, f"{filename}.pdf")
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,  # Use A4 for Japanese documents
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Check if content is structured (list of dicts) or plain text
        if isinstance(content, list) and len(content) > 0 and isinstance(content[0], dict):
            # Structured content from Google Docs
            for para_info in content:
                para_elem = self._create_paragraph_from_formatting(para_info)
                if para_elem:
                    story.append(para_elem)
        else:
            # Plain text content (backward compatibility)
            paragraphs = self._parse_content(str(content))
            
            for para in paragraphs:
                if para.strip().startswith('PRENUPTIAL AGREEMENT') or para.strip().startswith('DIVORCE SETTLEMENT AGREEMENT'):
                    story.append(Paragraph(self._escape_xml(para.strip()), self.styles['CustomTitle']))
                    story.append(Spacer(1, 0.2*inch))
                elif para.strip() and self._is_heading(para):
                    story.append(Spacer(1, 0.1*inch))
                    story.append(Paragraph(self._escape_xml(para.strip()), self.styles['CustomHeading']))
                elif para.strip():
                    story.append(Paragraph(self._escape_xml(para.strip()), self.styles['CustomBody']))
                    story.append(Spacer(1, 0.05*inch))
        
        doc.build(story)
        return output_path
    
    def _create_paragraph_from_formatting(self, para_info: Dict[str, Any]) -> Optional[Paragraph]:
        """Create a Paragraph element from structured formatting information."""
        text = para_info.get('text', '').strip()
        if not text:
            return None
        
        # Get formatting properties
        font_size = para_info.get('font_size', 11.0)
        font_family = para_info.get('font_family', 'Arial')
        bold = para_info.get('bold', False)
        italic = para_info.get('italic', False)
        underline = para_info.get('underline', False)
        alignment_str = para_info.get('alignment', 'LEFT')
        line_spacing = para_info.get('line_spacing', 1.15)
        space_before = para_info.get('space_before', 0.0)
        space_after = para_info.get('space_after', 6.0)
        heading = para_info.get('heading')
        text_runs = para_info.get('text_runs', [])
        
        # Convert alignment
        alignment_map = {
            'LEFT': TA_LEFT,
            'CENTER': TA_CENTER,
            'RIGHT': TA_RIGHT,
            'JUSTIFY': TA_JUSTIFY
        }
        alignment = alignment_map.get(alignment_str, TA_LEFT)
        
        # Determine style based on heading or create custom style
        if heading == 'HEADING_1' or heading == 'TITLE':
            style_name = 'CustomTitle'
            base_style = self.styles['CustomTitle']
        elif heading and heading.startswith('HEADING_'):
            style_name = 'CustomHeading'
            base_style = self.styles['CustomHeading']
        else:
            style_name = 'CustomBody'
            base_style = self.styles['CustomBody']
        
        # Create custom style with specific formatting
        font_name = self.japanese_font_name or 'Helvetica'
        # Generate unique style name using counter
        self._style_counter += 1
        custom_style = ParagraphStyle(
            name=f'Dynamic_{self._style_counter}',
            parent=base_style,
            fontSize=font_size,
            fontName=font_name,
            alignment=alignment,
            leading=font_size * line_spacing,
            spaceBefore=space_before / 20.0,  # Convert points to inches (approx)
            spaceAfter=space_after / 20.0,
            textColor=black
        )
        # Add style to stylesheet
        self.styles.add(custom_style)
        
        # Build paragraph text with inline formatting if we have text runs
        if text_runs and len(text_runs) > 1:
            # Multiple text runs with different formatting
            para_html = ''
            for run in text_runs:
                run_text = self._escape_xml(run['text'])
                if not run_text:
                    continue
                
                # Apply formatting tags
                if run.get('bold', False):
                    run_text = f'<b>{run_text}</b>'
                if run.get('italic', False):
                    run_text = f'<i>{run_text}</i>'
                if run.get('underline', False):
                    run_text = f'<u>{run_text}</u>'
                
                para_html += run_text
        else:
            # Single formatting or no runs
            para_html = self._escape_xml(text)
            if bold:
                para_html = f'<b>{para_html}</b>'
            if italic:
                para_html = f'<i>{para_html}</i>'
            if underline:
                para_html = f'<u>{para_html}</u>'
        
        try:
            return Paragraph(para_html, custom_style)
        except Exception as e:
            # Fallback to plain text if formatting fails
            return Paragraph(self._escape_xml(text), custom_style)
    
    def _escape_xml(self, text: str) -> str:
        """Escape XML special characters for reportlab Paragraph."""
        if not text:
            return ""
        # Remove NULL bytes and control characters
        text = text.replace('\x00', '').replace('\x0B', '').replace('\x0C', '')
        # Escape XML entities
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        return text
    
    def _is_heading(self, text: str) -> bool:
        """Check if text is a heading (numbered section)."""
        text = text.strip()
        # Check for numbered sections like "1. ", "2.1 ", etc.
        if text and (text[0].isdigit() or text.startswith('WHEREAS') or text.startswith('NOW, THEREFORE')):
            # Check if it's a short line (likely a heading)
            if len(text) < 100 and ('.' in text[:5] or text.startswith('WHEREAS') or text.startswith('NOW, THEREFORE')):
                return True
        return False
    
    def _parse_content(self, content: str) -> list:
        """Parse content into paragraphs."""
        # Split by double newlines first
        sections = content.split('\n\n')
        paragraphs = []
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Further split by single newlines if needed
            lines = section.split('\n')
            current_para = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    if current_para:
                        paragraphs.append(' '.join(current_para))
                        current_para = []
                    continue
                
                # Check if it's a heading (numbered section)
                if self._is_heading(line) and current_para:
                    paragraphs.append(' '.join(current_para))
                    current_para = [line]
                else:
                    current_para.append(line)
            
            if current_para:
                paragraphs.append(' '.join(current_para))
        
        return paragraphs

