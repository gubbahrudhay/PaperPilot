"""PDF text extraction using Docling with PyMuPDF fallback.

Docling provides structured extraction (headings, sections, paragraphs).
PyMuPDF serves as a fast fallback and handles figure/table extraction.
"""

import logging
import re
from pathlib import Path
from typing import Optional

from app.models.paper import StructuredPaper, PaperMetadata, Figure, Table

logger = logging.getLogger(__name__)

# Section heading patterns for heuristic detection
SECTION_PATTERNS = {
    "abstract": re.compile(r"^(?:abstract)\s*$", re.IGNORECASE),
    "introduction": re.compile(r"^(?:\d+\.?\s*)?introduction\s*$", re.IGNORECASE),
    "methods": re.compile(
        r"^(?:\d+\.?\s*)?(?:method(?:ology|s)?|approach|experimental\s+(?:setup|design)|materials?\s+and\s+methods?)\s*$",
        re.IGNORECASE,
    ),
    "results": re.compile(
        r"^(?:\d+\.?\s*)?(?:results?|experiments?(?:\s+and\s+results?)?|findings|evaluation)\s*$",
        re.IGNORECASE,
    ),
    "discussion": re.compile(
        r"^(?:\d+\.?\s*)?(?:discussion|analysis)\s*$",
        re.IGNORECASE,
    ),
    "conclusion": re.compile(
        r"^(?:\d+\.?\s*)?(?:conclusion(?:s)?|summary(?:\s+and\s+conclusion(?:s)?)?|concluding\s+remarks?)\s*$",
        re.IGNORECASE,
    ),
    "references": re.compile(
        r"^(?:references?|bibliography)\s*$",
        re.IGNORECASE,
    ),
}


async def extract_with_docling(source: str, paper_id: str) -> Optional[StructuredPaper]:
    """
    Extract structured paper content using Docling.

    Args:
        source: File path or URL to the PDF.
        paper_id: Unique identifier for this paper.

    Returns:
        StructuredPaper if extraction succeeds, None otherwise.
    """
    try:
        from docling.document_converter import DocumentConverter

        logger.info(f"Extracting paper {paper_id} with Docling from: {source}")
        converter = DocumentConverter()
        result = converter.convert(source)
        doc = result.document

        # Export to markdown for full text
        markdown_text = doc.export_to_markdown()

        # Build the structured paper by parsing the markdown sections
        paper = StructuredPaper(
            id=paper_id,
            raw_text=markdown_text,
            file_path=str(source),
        )

        # Try to extract title from document metadata
        if hasattr(doc, "title") and doc.title:
            paper.title = doc.title

        # Parse sections from the markdown output
        _parse_sections_from_markdown(paper, markdown_text)

        logger.info(f"Docling extraction complete for {paper_id}: title='{paper.title[:60]}'")
        return paper

    except ImportError:
        logger.warning("Docling not installed. Install with: pip install docling")
        return None
    except Exception as e:
        logger.error(f"Docling extraction failed for {paper_id}: {e}")
        return None


async def extract_with_pymupdf(file_path: str, paper_id: str) -> StructuredPaper:
    """
    Extract paper content using PyMuPDF as fallback.

    Uses font-size analysis to detect section headings and splits text accordingly.

    Args:
        file_path: Path to the PDF file.
        paper_id: Unique identifier for this paper.

    Returns:
        StructuredPaper with extracted content.
    """
    import pymupdf

    logger.info(f"Extracting paper {paper_id} with PyMuPDF from: {file_path}")
    doc = pymupdf.open(file_path)

    paper = StructuredPaper(
        id=paper_id,
        file_path=file_path,
        metadata=PaperMetadata(num_pages=len(doc)),
    )

    # Extract full text
    full_text_parts = []
    for page in doc:
        full_text_parts.append(page.get_text("text"))
    full_text = "\n".join(full_text_parts)
    paper.raw_text = full_text

    # Extract metadata from the first page
    _extract_metadata_pymupdf(doc, paper)

    # Parse sections using heading detection
    _parse_sections_from_text(paper, full_text)

    # Extract figures
    paper.figures = await _extract_figures_pymupdf(doc, paper_id)

    # Extract tables
    paper.tables = _extract_tables_pymupdf(doc, paper_id)

    doc.close()
    logger.info(
        f"PyMuPDF extraction complete for {paper_id}: "
        f"title='{paper.title[:60]}', "
        f"{len(paper.figures)} figures, {len(paper.tables)} tables"
    )
    return paper


async def extract_paper(
    source: str,
    paper_id: str,
    file_path: Optional[str] = None,
) -> StructuredPaper:
    """
    Extract structured paper content — tries Docling first, falls back to PyMuPDF.

    Args:
        source: File path or URL for Docling.
        paper_id: Unique identifier.
        file_path: Local file path (required for PyMuPDF figure extraction).

    Returns:
        StructuredPaper with all available content.
    """
    actual_file_path = file_path or source

    # Try Docling first for better structured extraction
    paper = await extract_with_docling(source, paper_id)

    if paper is None:
        # Fall back to PyMuPDF
        logger.info(f"Falling back to PyMuPDF for paper {paper_id}")
        paper = await extract_with_pymupdf(actual_file_path, paper_id)
    else:
        # Even if Docling succeeds, use PyMuPDF for figures and tables
        import pymupdf
        doc = pymupdf.open(actual_file_path)
        paper.figures = await _extract_figures_pymupdf(doc, paper_id)
        paper.tables = _extract_tables_pymupdf(doc, paper_id)
        paper.metadata.num_pages = len(doc)
        _extract_metadata_pymupdf(doc, paper)
        doc.close()

    return paper


def _extract_metadata_pymupdf(doc, paper: StructuredPaper) -> None:
    """Extract metadata (title, authors) from the PDF document properties and first page."""
    import pymupdf

    meta = doc.metadata
    if meta:
        if meta.get("title"):
            paper.title = meta["title"]
        if meta.get("author"):
            # Split authors by common delimiters
            authors_str = meta["author"]
            for delim in [";", ",", " and "]:
                if delim in authors_str:
                    paper.authors = [a.strip() for a in authors_str.split(delim) if a.strip()]
                    break
            else:
                paper.authors = [authors_str.strip()]

    # If title not found in metadata, try first page (usually largest font)
    if not paper.title and len(doc) > 0:
        page = doc[0]
        blocks = page.get_text("dict")["blocks"]
        max_size = 0
        title_text = ""
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        if span["size"] > max_size:
                            max_size = span["size"]
                            title_text = span["text"]
        if title_text:
            paper.title = title_text.strip()


async def _extract_figures_pymupdf(doc, paper_id: str) -> list[Figure]:
    """Extract all embedded images from the PDF using PyMuPDF."""
    import pymupdf
    import base64

    from app.config import settings

    figures = []
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        image_list = page.get_images(full=True)

        for img_idx, img_info in enumerate(image_list):
            try:
                xref = img_info[0]
                pix = pymupdf.Pixmap(doc, xref)

                # Convert CMYK to RGB if needed
                if pix.n - pix.alpha > 3:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)

                # Skip very small images (likely icons/bullets)
                if pix.width < 50 or pix.height < 50:
                    continue

                figure_id = f"fig_{page_idx}_{img_idx}"

                # Save to disk
                img_path = settings.figures_dir / f"{paper_id}_{figure_id}.png"
                pix.save(str(img_path))

                # Also encode as base64 for inline display
                img_bytes = pix.tobytes("png")
                img_base64 = base64.b64encode(img_bytes).decode("utf-8")

                figures.append(Figure(
                    figure_id=figure_id,
                    page_number=page_idx + 1,
                    image_base64=img_base64,
                    image_path=str(img_path),
                    width=pix.width,
                    height=pix.height,
                ))

                pix = None  # Free memory

            except Exception as e:
                logger.warning(f"Failed to extract image {img_idx} from page {page_idx}: {e}")

    return figures


def _extract_tables_pymupdf(doc, paper_id: str) -> list[Table]:
    """Extract tables from the PDF using PyMuPDF's find_tables()."""
    tables = []

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        try:
            tab_finder = page.find_tables()
            for tab_idx, tab in enumerate(tab_finder.tables):
                table_id = f"tab_{page_idx}_{tab_idx}"

                # Extract headers and rows
                df_data = tab.extract()
                headers = df_data[0] if df_data else []
                rows = df_data[1:] if len(df_data) > 1 else []

                # Clean None values
                headers = [str(h) if h else "" for h in headers]
                rows = [[str(c) if c else "" for c in row] for row in rows]

                tables.append(Table(
                    table_id=table_id,
                    page_number=page_idx + 1,
                    headers=headers,
                    rows=rows,
                    raw_text=str(df_data),
                ))

        except Exception as e:
            logger.warning(f"Failed to extract tables from page {page_idx}: {e}")

    return tables


def _parse_sections_from_markdown(paper: StructuredPaper, markdown: str) -> None:
    """Parse sections from Docling's markdown output using heading markers."""
    lines = markdown.split("\n")
    current_section = None
    section_content: dict[str, list[str]] = {}

    for line in lines:
        # Check if this line is a heading
        stripped = line.strip().lstrip("#").strip()
        matched_section = None

        for section_name, pattern in SECTION_PATTERNS.items():
            if pattern.match(stripped):
                matched_section = section_name
                break

        if matched_section:
            current_section = matched_section
            section_content.setdefault(current_section, [])
        elif current_section:
            section_content.setdefault(current_section, []).append(line)

    # Assign to paper fields
    if "abstract" in section_content:
        paper.abstract = "\n".join(section_content["abstract"]).strip()
    if "introduction" in section_content:
        paper.introduction = "\n".join(section_content["introduction"]).strip()
    if "methods" in section_content:
        paper.methods = "\n".join(section_content["methods"]).strip()
    if "results" in section_content:
        paper.results = "\n".join(section_content["results"]).strip()
    if "discussion" in section_content:
        paper.discussion = "\n".join(section_content["discussion"]).strip()
    if "conclusion" in section_content:
        paper.conclusion = "\n".join(section_content["conclusion"]).strip()
    if "references" in section_content:
        refs_text = "\n".join(section_content["references"]).strip()
        paper.references = [r.strip() for r in refs_text.split("\n") if r.strip()]


def _parse_sections_from_text(paper: StructuredPaper, full_text: str) -> None:
    """Parse sections from raw text using heading pattern matching."""
    lines = full_text.split("\n")
    current_section = None
    section_content: dict[str, list[str]] = {}

    for line in lines:
        stripped = line.strip()
        matched_section = None

        for section_name, pattern in SECTION_PATTERNS.items():
            if pattern.match(stripped):
                matched_section = section_name
                break

        if matched_section:
            current_section = matched_section
            section_content.setdefault(current_section, [])
        elif current_section:
            section_content.setdefault(current_section, []).append(line)

    # Assign to paper fields
    if "abstract" in section_content:
        paper.abstract = "\n".join(section_content["abstract"]).strip()
    if "introduction" in section_content:
        paper.introduction = "\n".join(section_content["introduction"]).strip()
    if "methods" in section_content:
        paper.methods = "\n".join(section_content["methods"]).strip()
    if "results" in section_content:
        paper.results = "\n".join(section_content["results"]).strip()
    if "discussion" in section_content:
        paper.discussion = "\n".join(section_content["discussion"]).strip()
    if "conclusion" in section_content:
        paper.conclusion = "\n".join(section_content["conclusion"]).strip()
    if "references" in section_content:
        refs_text = "\n".join(section_content["references"]).strip()
        paper.references = [r.strip() for r in refs_text.split("\n") if r.strip()]

    # If abstract not found via heading, try to extract from first page
    if not paper.abstract and full_text:
        abstract_match = re.search(
            r"(?:abstract|summary)\s*[:\-]?\s*(.+?)(?=\n\s*\n|\n\s*(?:\d+\.?\s*)?introduction)",
            full_text,
            re.IGNORECASE | re.DOTALL,
        )
        if abstract_match:
            paper.abstract = abstract_match.group(1).strip()
