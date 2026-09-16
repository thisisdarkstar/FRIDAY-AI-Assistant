"""
FRIDAY Document & Data Analysis Tools
Extracts and analyzes content from PDFs, Microsoft Word (.docx), and Excel (.xlsx) / CSV spreadsheets.
"""

import logging
import os
import re
import time
from typing import Any, Dict, List, Optional
import pypdf
import docx
import pandas as pd

logger = logging.getLogger(__name__)


def read_pdf_document(file_path: str, max_pages: int = 20, **kwargs) -> Dict[str, Any]:
    """
    Extract text and metadata from a PDF file.
    Supports reading specific page limits to prevent context overload.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"PDF file not found: {file_path}"}

        reader = pypdf.PdfReader(norm_path)
        total_pages = len(reader.pages)
        pages_to_read = min(total_pages, max(1, int(max_pages)))

        extracted_text = []
        for i in range(pages_to_read):
            page = reader.pages[i]
            text = page.extract_text() or ""
            extracted_text.append(f"--- Page {i+1} ---\n{text.strip()}")

        meta = reader.metadata or {}
        return {
            "success": True,
            "file_path": norm_path,
            "total_pages": total_pages,
            "pages_read": pages_to_read,
            "title": str(meta.get("/Title", "")),
            "author": str(meta.get("/Author", "")),
            "content": "\n\n".join(extracted_text)
        }
    except Exception as e:
        logger.error(f"Error reading PDF {file_path}: {e}")
        return {"success": False, "error": str(e)}


def read_docx_document(file_path: str, **kwargs) -> Dict[str, Any]:
    """
    Extract text paragraphs, headings, and tables from a Microsoft Word (.docx) document.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Word document not found: {file_path}"}

        doc = docx.Document(norm_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

        # Extract table data
        tables_data = []
        for t_idx, table in enumerate(doc.tables):
            table_rows = []
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells]
                table_rows.append(" | ".join(row_cells))
            tables_data.append(f"Table {t_idx+1}:\n" + "\n".join(table_rows))

        full_content = "\n\n".join(paragraphs)
        if tables_data:
            full_content += "\n\n=== Tables ===\n" + "\n\n".join(tables_data)

        return {
            "success": True,
            "file_path": norm_path,
            "paragraph_count": len(paragraphs),
            "table_count": len(doc.tables),
            "content": full_content
        }
    except Exception as e:
        logger.error(f"Error reading docx {file_path}: {e}")
        return {"success": False, "error": str(e)}


def analyze_spreadsheet(file_path: str, query_type: str = "summary", **kwargs) -> Dict[str, Any]:
    """
    Load an Excel (.xlsx, .xls) or CSV spreadsheet and perform analytical summaries.
    query_type: 'summary' (stats & columns), 'head' (first 10 rows), 'describe' (numeric statistics).
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Spreadsheet not found: {file_path}"}

        if norm_path.endswith(".csv"):
            df = pd.read_csv(norm_path)
        else:
            df = pd.read_excel(norm_path)

        rows, cols = df.shape
        columns_info = list(df.columns)
        dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}

        if query_type == "head":
            preview = df.head(10).to_string()
        elif query_type == "describe":
            preview = df.describe().to_string()
        else:
            preview = f"Columns: {columns_info}\n\nFirst 5 Rows:\n{df.head(5).to_string()}\n\nSummary Stats:\n{df.describe().to_string()}"

        return {
            "success": True,
            "file_path": norm_path,
            "row_count": rows,
            "column_count": cols,
            "columns": columns_info,
            "analysis": preview
        }
    except Exception as e:
        logger.error(f"Error analyzing spreadsheet {file_path}: {e}")
        return {"success": False, "error": str(e)}



def generate_data_chart(
    chart_type: str,
    title: str,
    data: Any,
    x_label: Optional[str] = None,
    y_label: Optional[str] = None,
    output_path: Optional[str] = None,
    theme: str = "dark",
    **kwargs
) -> Dict[str, Any]:
    """
    Generate publication-grade, high-DPI (300 DPI) data visualization charts using Matplotlib.
    Supported chart_type: 'bar', 'horizontal_bar', 'line', 'pie', 'donut', 'area', 'scatter'.
    
    Data formats:
      - Dictionary of labels and values: {"labels": ["Q1", "Q2", "Q3"], "values": [120, 230, 310]}
      - Direct key-value mapping: {"Ollama": 45, "Groq": 85, "OpenRouter": 60}
      - Multi-series dict: {"categories": ["Jan", "Feb"], "series": [{"name": "2025", "values": [10, 20]}, {"name": "2026", "values": [15, 30]}]}
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import datetime
    import re

    try:
        # Normalize data format
        labels = []
        values = []
        series_data = []

        if isinstance(data, dict):
            if "labels" in data and "values" in data:
                labels = [str(lbl) for lbl in data["labels"]]
                values = [float(v) for v in data["values"]]
            elif "categories" in data and "series" in data:
                labels = [str(lbl) for lbl in data["categories"]]
                series_data = data["series"]
            else:
                # Key-value mapping
                labels = [str(k) for k in data.keys()]
                values = [float(v) for v in data.values()]
        elif isinstance(data, list):
            for idx, item in enumerate(data):
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    labels.append(str(item[0]))
                    values.append(float(item[1]))
                elif isinstance(item, dict) and "label" in item and "value" in item:
                    labels.append(str(item["label"]))
                    values.append(float(item["value"]))
                else:
                    labels.append(f"Item {idx+1}")
                    values.append(float(item))

        # Modern Hex Color Palette
        palette = ["#06b6d4", "#3b82f6", "#8b5cf6", "#10b981", "#f59e0b", "#f43f5e", "#ec4899", "#14b8a6"]

        is_dark = theme.lower() == "dark"
        bg_color = "#0f172a" if is_dark else "#ffffff"
        panel_color = "#1e293b" if is_dark else "#f8fafc"
        text_color = "#f8fafc" if is_dark else "#0f172a"
        grid_color = "#334155" if is_dark else "#e2e8f0"
        subtext_color = "#94a3b8" if is_dark else "#64748b"

        fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
        fig.patch.set_facecolor(bg_color)
        ax.set_facecolor(panel_color)

        c_type = chart_type.lower().strip()

        if c_type in ("bar", "column"):
            if series_data:
                x = np.arange(len(labels))
                width = 0.8 / len(series_data)
                for s_idx, s in enumerate(series_data):
                    s_name = s.get("name", f"Series {s_idx+1}")
                    s_vals = s.get("values", [])
                    c = palette[s_idx % len(palette)]
                    offset = (s_idx - len(series_data) / 2 + 0.5) * width
                    rects = ax.bar(x + offset, s_vals, width, label=s_name, color=c, edgecolor="none", zorder=3)
                ax.set_xticks(x)
                ax.set_xticklabels(labels, color=text_color, fontsize=10)
                ax.legend(facecolor=panel_color, edgecolor=grid_color, labelcolor=text_color)
            else:
                x = np.arange(len(labels))
                bar_colors = [palette[i % len(palette)] for i in range(len(labels))]
                bars = ax.bar(x, values, color=bar_colors, width=0.6, edgecolor="none", zorder=3)
                ax.set_xticks(x)
                ax.set_xticklabels(labels, color=text_color, fontsize=10, rotation=25 if len(labels) > 6 else 0)
                # Annotate value labels on top of bars
                for bar in bars:
                    height = bar.get_height()
                    ax.annotate(f"{height:g}",
                                xy=(bar.get_x() + bar.get_width() / 2, height),
                                xytext=(0, 4),
                                textcoords="offset points",
                                ha='center', va='bottom', color=text_color, fontsize=9, fontweight='bold')

        elif c_type in ("horizontal_bar", "hbar"):
            y = np.arange(len(labels))
            bar_colors = [palette[i % len(palette)] for i in range(len(labels))]
            bars = ax.barh(y, values, color=bar_colors, height=0.6, edgecolor="none", zorder=3)
            ax.set_yticks(y)
            ax.set_yticklabels(labels, color=text_color, fontsize=10)
            ax.invert_yaxis()
            for bar in bars:
                width = bar.get_width()
                ax.annotate(f"{width:g}",
                            xy=(width, bar.get_y() + bar.get_height() / 2),
                            xytext=(5, 0),
                            textcoords="offset points",
                            ha='left', va='center', color=text_color, fontsize=9, fontweight='bold')

        elif c_type in ("line", "trend"):
            if series_data:
                for s_idx, s in enumerate(series_data):
                    s_name = s.get("name", f"Series {s_idx+1}")
                    s_vals = s.get("values", [])
                    c = palette[s_idx % len(palette)]
                    ax.plot(labels, s_vals, marker='o', linewidth=2.5, markersize=6, label=s_name, color=c, zorder=3)
                ax.legend(facecolor=panel_color, edgecolor=grid_color, labelcolor=text_color)
            else:
                c = palette[0]
                ax.plot(labels, values, marker='o', linewidth=3, markersize=7, color=c, zorder=3)
                ax.fill_between(range(len(labels)), values, color=c, alpha=0.15, zorder=2)
            ax.tick_params(colors=text_color, labelsize=10)

        elif c_type in ("pie", "donut"):
            ax.set_facecolor(bg_color)
            wedges, texts, autotexts = ax.pie(
                values,
                labels=labels,
                autopct='%1.1f%%',
                startangle=140,
                colors=[palette[i % len(palette)] for i in range(len(labels))],
                textprops={'color': text_color, 'fontsize': 10},
                wedgeprops={'edgecolor': bg_color, 'linewidth': 2, 'width': 0.5 if c_type == 'donut' else 1.0}
            )
            for at in autotexts:
                at.set_color('#ffffff')
                at.set_fontweight('bold')

        elif c_type in ("area",):
            c = palette[0]
            ax.fill_between(range(len(labels)), values, color=c, alpha=0.4, zorder=2)
            ax.plot(range(len(labels)), values, color=c, linewidth=2.5, zorder=3)
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, color=text_color, fontsize=10)

        elif c_type in ("scatter",):
            c = palette[0]
            ax.scatter(range(len(labels)), values, s=120, color=c, alpha=0.85, edgecolors=text_color, linewidth=1.5, zorder=3)
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, color=text_color, fontsize=10)

        # Styling grid & spines
        if c_type not in ("pie", "donut"):
            ax.grid(True, linestyle="--", alpha=0.35, color=grid_color, zorder=1)
            for spine in ax.spines.values():
                spine.set_color(grid_color)
            if x_label:
                ax.set_xlabel(x_label, color=subtext_color, fontsize=11, fontweight='bold', labelpad=8)
            if y_label:
                ax.set_ylabel(y_label, color=subtext_color, fontsize=11, fontweight='bold', labelpad=8)

        ax.set_title(title, color=text_color, fontsize=14, fontweight='bold', pad=14)
        plt.tight_layout()

        # Output resolution and path
        if not output_path:
            charts_dir = os.path.abspath("data/charts")
            os.makedirs(charts_dir, exist_ok=True)
            safe_title = re.sub(r'[^a-zA-Z0-9_-]+', '_', title).strip('_')
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(charts_dir, f"{safe_title or 'chart'}_{ts}.png")

        fig.savefig(output_path, facecolor=fig.get_facecolor(), edgecolor='none', dpi=300)
        plt.close(fig)

        return {
            "success": True,
            "file_path": output_path,
            "chart_type": chart_type,
            "title": title,
            "markdown_image": f"![{title}]({output_path})"
        }
    except Exception as e:
        logger.error(f"Error generating chart '{title}': {e}")
        return {"success": False, "error": str(e)}


def _inline_local_images_as_base64(html_content: str) -> str:
    """Inline all local file images in HTML as base64 Data URIs for pixel-perfect PDF rendering."""
    import base64
    import re
    import os

    def repl(match):
        full_tag = match.group(0)
        src = match.group(1)
        if src.startswith("data:") or src.startswith("http://") or src.startswith("https://"):
            return full_tag
        
        clean_path = src.replace("file:///", "").replace("file://", "")
        # Handle Windows paths
        if os.path.exists(clean_path):
            ext = os.path.splitext(clean_path)[1].lower().strip(".")
            mime = "image/png" if ext == "png" else ("image/jpeg" if ext in ("jpg", "jpeg") else ("image/svg+xml" if ext == "svg" else "image/png"))
            try:
                with open(clean_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("utf-8")
                return full_tag.replace(src, f"data:{mime};base64,{b64}")
            except Exception as e:
                logger.debug(f"Could not inline image {clean_path}: {e}")
        return full_tag

    return re.sub(r'<img\s+[^>]*src=["\']([^"\']+)["\']', repl, html_content)


def _render_html_to_pdf_sync(html_content: str, output_path: str) -> None:
    """Render HTML content to a pixel-perfect PDF using Playwright headless Chromium."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content, wait_until="load")
        page.pdf(
            path=output_path,
            format="A4",
            print_background=True,
            margin={"top": "18mm", "bottom": "18mm", "left": "15mm", "right": "15mm"}
        )
        browser.close()


def create_pdf_document(
    title: str,
    content_markdown: str,
    filename: Optional[str] = None,
    output_dir: Optional[str] = None,
    author: str = "FRIDAY AI Research",
    subtitle: Optional[str] = None,
    open_after_create: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Create a beautifully formatted, publication-grade PDF document or research report from Markdown.
    Automatically styles headers, metadata, tables, callouts, images/charts, and code blocks.
    Saves to the user's Downloads folder or specified path, and opens it on Windows.
    """
    import asyncio
    import concurrent.futures
    import datetime
    import markdown
    import re

    try:
        # Determine output directory and safe filename
        if not output_dir:
            user_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
            if os.path.exists(user_downloads):
                output_dir = user_downloads
            else:
                output_dir = os.path.abspath("data/documents")
        
        os.makedirs(output_dir, exist_ok=True)

        if not filename:
            safe_title = re.sub(r'[^a-zA-Z0-9_-]+', '_', title).strip('_')
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{safe_title or 'Research_Report'}_{timestamp}.pdf"
        elif not filename.lower().endswith(".pdf"):
            filename = f"{filename}.pdf"

        output_path = os.path.abspath(os.path.join(output_dir, filename))

        # Convert Markdown to HTML with table & code extensions
        raw_html = markdown.markdown(
            content_markdown,
            extensions=["tables", "fenced_code", "nl2br", "sane_lists"]
        )

        # Inline local chart/diagram images as Base64 Data URIs
        html_body = _inline_local_images_as_base64(raw_html)

        date_str = datetime.datetime.now().strftime("%B %d, %Y")
        subtitle_html = f'<div class="doc-subtitle">{subtitle}</div>' if subtitle else ''

        styled_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
    @page {{
        size: A4;
        margin: 18mm 15mm 18mm 15mm;
        @bottom-right {{
            content: counter(page);
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 9pt;
            color: #64748b;
        }}
    }}
    * {{
        box-sizing: border-box;
    }}
    body {{
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
        color: #1e293b;
        background-color: #ffffff;
        line-height: 1.65;
        font-size: 11pt;
        margin: 0;
        padding: 0;
    }}
    .header-banner {{
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0369a1 100%);
        color: #ffffff;
        padding: 28px 24px;
        border-radius: 12px;
        margin-bottom: 28px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.12);
    }}
    .header-banner h1 {{
        margin: 0 0 8px 0;
        font-size: 22pt;
        font-weight: 700;
        letter-spacing: -0.5px;
        color: #ffffff;
    }}
    .doc-subtitle {{
        font-size: 12pt;
        color: #bae6fd;
        margin-bottom: 14px;
        font-weight: 400;
    }}
    .meta-row {{
        display: flex;
        gap: 18px;
        font-size: 9pt;
        color: #94a3b8;
        border-top: 1px solid rgba(255,255,255,0.15);
        padding-top: 12px;
        margin-top: 8px;
    }}
    .meta-item strong {{
        color: #e2e8f0;
    }}
    h1, h2, h3, h4 {{
        color: #0f172a;
        font-weight: 700;
        line-height: 1.3;
    }}
    h1 {{
        font-size: 16pt;
        border-bottom: 2px solid #0284c7;
        padding-bottom: 6px;
        margin-top: 24px;
        margin-bottom: 12px;
    }}
    h2 {{
        font-size: 13.5pt;
        border-bottom: 1px solid #e2e8f0;
        padding-bottom: 4px;
        margin-top: 20px;
        margin-bottom: 10px;
        color: #0369a1;
    }}
    h3 {{
        font-size: 11.5pt;
        margin-top: 16px;
        margin-bottom: 8px;
        color: #334155;
    }}
    p {{
        margin-top: 0;
        margin-bottom: 12px;
        text-align: justify;
    }}
    ul, ol {{
        margin-top: 0;
        margin-bottom: 14px;
        padding-left: 24px;
    }}
    li {{
        margin-bottom: 5px;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 18px 0;
        font-size: 10pt;
        page-break-inside: avoid;
    }}
    th {{
        background-color: #0f172a;
        color: #ffffff;
        font-weight: 600;
        text-align: left;
        padding: 10px 12px;
        border: 1px solid #0f172a;
    }}
    td {{
        padding: 8px 12px;
        border: 1px solid #e2e8f0;
    }}
    tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    blockquote {{
        border-left: 4px solid #0284c7;
        background-color: #f0f9ff;
        margin: 16px 0;
        padding: 12px 18px;
        color: #0369a1;
        font-style: italic;
        border-radius: 0 8px 8px 0;
        page-break-inside: avoid;
    }}
    code {{
        background-color: #f1f5f9;
        color: #0f172a;
        padding: 2px 5px;
        border-radius: 4px;
        font-family: 'Consolas', 'Courier New', monospace;
        font-size: 9.5pt;
    }}
    pre {{
        background-color: #0f172a;
        color: #f8fafc;
        padding: 14px;
        border-radius: 8px;
        overflow-x: auto;
        font-family: 'Consolas', 'Courier New', monospace;
        font-size: 9pt;
        line-height: 1.45;
        margin: 16px 0;
        page-break-inside: avoid;
    }}
    pre code {{
        background-color: transparent;
        color: #f8fafc;
        padding: 0;
    }}
    img {{
        max-width: 100% !important;
        width: auto !important;
        max-height: 380px !important;
        display: block;
        margin: 16px auto;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
        page-break-inside: avoid;
        break-inside: avoid;
    }}
    h1, h2, h3, h4, h5, h6 {{
        page-break-after: avoid;
        break-after: avoid;
    }}
    table, pre, blockquote {{
        page-break-inside: avoid;
        break-inside: avoid;
    }}
    .content-body {{
        width: 100%;
        max-width: 100%;
        overflow: hidden;
    }}
    .footer-note {{
        margin-top: 36px;
        padding-top: 14px;
        border-top: 1px solid #e2e8f0;
        font-size: 8.5pt;
        color: #94a3b8;
        display: flex;
        justify-content: space-between;
        page-break-inside: avoid;
    }}
</style>
</head>
<body>
    <div class="header-banner">
        <h1>{title}</h1>
        {subtitle_html}
        <div class="meta-row">
            <div class="meta-item"><strong>Generated by:</strong> {author}</div>
            <div class="meta-item"><strong>Date:</strong> {date_str}</div>
            <div class="meta-item"><strong>Status:</strong> Completed Analysis</div>
        </div>
    </div>

    <div class="content-body">
        {html_body}
    </div>

    <div class="footer-note">
        <span>Confidential Research Report &bull; Compiled by FRIDAY AI Desktop Engine</span>
        <span>{date_str}</span>
    </div>
</body>
</html>"""

        # Render PDF via Playwright worker
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            loop = None

        if loop and loop.is_running():
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(_render_html_to_pdf_sync, styled_html, output_path)
                future.result(timeout=30)
        else:
            _render_html_to_pdf_sync(styled_html, output_path)

        if not os.path.exists(output_path):
            return {"success": False, "error": f"Failed to verify created PDF at {output_path}"}

        file_size = os.path.getsize(output_path)
        logger.info(f"Successfully created PDF document: {output_path} ({file_size} bytes)")

        # Automatically open in Windows default PDF viewer if requested
        if open_after_create:
            try:
                os.startfile(output_path)
                logger.info(f"Launched default PDF viewer for {output_path}")
            except Exception as e:
                logger.warning(f"Could not automatically open PDF: {e}")

        return {
            "success": True,
            "file_path": output_path,
            "filename": os.path.basename(output_path),
            "size_bytes": file_size,
            "title": title,
            "message": f"Successfully created PDF report at: {output_path}"
        }
    except Exception as e:
        logger.error(f"Error creating PDF document: {e}")
        return {"success": False, "error": str(e)}


def _add_formatted_runs(paragraph: Any, text: str) -> None:
    """Parse inline **bold** and *italic* markdown syntax into Word runs."""
    parts = re.split(r'(\*\*.*?\*\*|\*.*?\*)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) >= 4:
            run = paragraph.add_run(part[2:-2])
            run.font.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) >= 2:
            run = paragraph.add_run(part[1:-1])
            run.font.italic = True
        else:
            paragraph.add_run(part)


def _render_markdown_table_to_docx(doc: Any, table_lines: List[str]) -> None:
    """Parse markdown table rows and insert a styled docx table."""
    try:
        from docx.shared import Pt, RGBColor
        parsed_rows = []
        for line in table_lines:
            # Skip separator row like |---|---|
            if re.match(r'^\|(\s*:?-+:?\s*\|)+$', line):
                continue
            cells = [c.strip() for c in line.strip('|').split('|')]
            if cells:
                parsed_rows.append(cells)

        if not parsed_rows:
            return

        cols_count = max(len(r) for r in parsed_rows)
        for r in parsed_rows:
            while len(r) < cols_count:
                r.append("")

        table = doc.add_table(rows=len(parsed_rows), cols=cols_count)
        table.style = 'Table Grid'

        for row_idx, row_data in enumerate(parsed_rows):
            row = table.rows[row_idx]
            is_header = (row_idx == 0)
            for col_idx, cell_value in enumerate(row_data):
                cell = row.cells[col_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                run = p.add_run(cell_value)
                if is_header:
                    run.font.bold = True
                    run.font.color.rgb = RGBColor(15, 23, 42)

        after_p = doc.add_paragraph()
        after_p.paragraph_format.space_before = Pt(6)
    except Exception as e:
        logger.warning(f"Error rendering markdown table to docx: {e}")


def create_word_document(
    title: str,
    content_markdown: str,
    filename: Optional[str] = None,
    save_dir: Optional[str] = None,
    open_after_create: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Create a formatted Microsoft Word (.docx) document from Markdown content.
    Supports title, styled headings (#, ##, ###), bullet lists, bold/italic text, tables, and auto-opening.
    """
    try:
        from docx.shared import Inches, Pt, RGBColor

        clean_title = str(title).strip()
        if not clean_title:
            clean_title = "Untitled Document"

        if not filename:
            safe_name = re.sub(r'[^\w\s-]', '', clean_title).strip().replace(' ', '_')
            filename = f"{safe_name}.docx"
        elif not filename.endswith(".docx"):
            filename = f"{filename}.docx"

        if save_dir and os.path.isdir(os.path.abspath(os.path.expanduser(save_dir))):
            target_folder = os.path.abspath(os.path.expanduser(save_dir))
        else:
            user_home = os.path.expanduser("~")
            downloads_dir = os.path.join(user_home, "Downloads")
            target_folder = downloads_dir if os.path.exists(downloads_dir) else os.getcwd()

        os.makedirs(target_folder, exist_ok=True)
        out_path = os.path.join(target_folder, filename)

        doc = docx.Document()

        for section in doc.sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)

        # Title
        title_p = doc.add_paragraph()
        title_run = title_p.add_run(clean_title)
        title_run.font.size = Pt(22)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(30, 41, 59)
        title_p.paragraph_format.space_after = Pt(14)

        lines = content_markdown.strip().splitlines()
        i = 0
        in_code_block = False
        code_lines: List[str] = []

        while i < len(lines):
            line = lines[i]
            stripped = line.strip()

            if stripped.startswith("```"):
                if in_code_block:
                    code_text = "\n".join(code_lines)
                    cp = doc.add_paragraph()
                    c_run = cp.add_run(code_text)
                    c_run.font.name = "Consolas"
                    c_run.font.size = Pt(9.5)
                    cp.paragraph_format.left_indent = Inches(0.25)
                    code_lines = []
                    in_code_block = False
                else:
                    in_code_block = True
                    code_lines = []
                i += 1
                continue

            if in_code_block:
                code_lines.append(line)
                i += 1
                continue

            if not stripped:
                i += 1
                continue

            if stripped.startswith("# ") and not stripped.startswith("## "):
                h = doc.add_heading(level=1)
                hrun = h.add_run(stripped[2:].strip())
                hrun.font.size = Pt(16)
                hrun.font.bold = True
                h.paragraph_format.space_before = Pt(14)
                h.paragraph_format.space_after = Pt(6)
                i += 1
                continue

            if stripped.startswith("## ") and not stripped.startswith("### "):
                h = doc.add_heading(level=2)
                hrun = h.add_run(stripped[3:].strip())
                hrun.font.size = Pt(13)
                hrun.font.bold = True
                h.paragraph_format.space_before = Pt(12)
                h.paragraph_format.space_after = Pt(4)
                i += 1
                continue

            if stripped.startswith("### "):
                h = doc.add_heading(level=3)
                hrun = h.add_run(stripped[4:].strip())
                hrun.font.size = Pt(11.5)
                hrun.font.bold = True
                h.paragraph_format.space_before = Pt(10)
                h.paragraph_format.space_after = Pt(3)
                i += 1
                continue

            if stripped.startswith(("* ", "- ", "+ ")):
                bullet_text = stripped[2:].strip()
                p = doc.add_paragraph(style='List Bullet')
                _add_formatted_runs(p, bullet_text)
                i += 1
                continue

            num_match = re.match(r'^\d+\.\s+(.*)', stripped)
            if num_match:
                num_text = num_match.group(1).strip()
                p = doc.add_paragraph(style='List Number')
                _add_formatted_runs(p, num_text)
                i += 1
                continue

            if stripped.startswith("|") and stripped.endswith("|"):
                table_lines = []
                while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    table_lines.append(lines[i].strip())
                    i += 1

                _render_markdown_table_to_docx(doc, table_lines)
                continue

            p = doc.add_paragraph()
            _add_formatted_runs(p, stripped)
            p.paragraph_format.space_after = Pt(6)
            i += 1

        doc.save(out_path)
        file_size = os.path.getsize(out_path)

        if open_after_create:
            try:
                os.startfile(out_path)
            except Exception as e:
                logger.warning(f"Could not open created Word document: {e}")

        return {
            "success": True,
            "file_path": out_path,
            "filename": filename,
            "size_bytes": file_size,
            "title": clean_title,
            "message": f"Successfully created Word document at '{out_path}'"
        }
    except Exception as e:
        logger.error(f"Error creating Word document: {e}")
        return {"success": False, "error": str(e)}


def draft_and_paste_document(content: str, **kwargs) -> Dict[str, Any]:
    """
    Draft or generate content and immediately paste it via clipboard into the currently active application window.
    Ideal for drafting responses directly into Slack, Discord, email compose, Google Docs, Word, or code editor.
    """
    try:
        import pyperclip
        import pyautogui

        clean_content = str(content).strip()
        if not clean_content:
            return {"success": False, "error": "No content provided to paste"}

        pyperclip.copy(clean_content)
        time.sleep(0.1)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.1)

        return {
            "success": True,
            "length": len(clean_content),
            "lines": len(clean_content.splitlines()),
            "message": f"Successfully copied and pasted {len(clean_content)} characters into active window"
        }
    except Exception as e:
        logger.error(f"Error in draft_and_paste_document: {e}")
        return {"success": False, "error": str(e)}


def merge_pdf_documents(input_paths: List[str], output_path: str, **kwargs) -> Dict[str, Any]:
    """
    Merge multiple PDF files in order into a single unified PDF document.
    """
    try:
        if not input_paths or not isinstance(input_paths, list):
            return {"success": False, "error": "input_paths must be a non-empty list of PDF paths"}

        norm_output = os.path.abspath(os.path.expanduser(output_path))
        os.makedirs(os.path.dirname(norm_output), exist_ok=True)

        writer = pypdf.PdfWriter()
        valid_paths = []
        for p in input_paths:
            norm_p = os.path.abspath(os.path.expanduser(p))
            if not os.path.exists(norm_p):
                writer.close()
                return {"success": False, "error": f"Input PDF not found: {p}"}
            writer.append(norm_p)
            valid_paths.append(norm_p)

        with open(norm_output, "wb") as f_out:
            writer.write(f_out)
        writer.close()

        return {
            "success": True,
            "output_path": norm_output,
            "merged_count": len(valid_paths),
            "source_files": valid_paths,
            "message": f"Successfully merged {len(valid_paths)} PDF(s) into {os.path.basename(norm_output)}"
        }
    except Exception as e:
        logger.error(f"Error merging PDFs: {e}")
        return {"success": False, "error": str(e)}


def split_pdf_document(file_path: str, page_ranges: List[Any], output_dir: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Split a PDF document into multiple PDFs by page ranges (1-indexed, e.g. ['1-3', '4-5', 6]).
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"PDF file not found: {file_path}"}

        reader = pypdf.PdfReader(norm_path)
        total_pages = len(reader.pages)
        if total_pages == 0:
            return {"success": False, "error": "PDF contains no pages"}

        target_dir = os.path.abspath(os.path.expanduser(output_dir)) if output_dir else os.path.dirname(norm_path)
        os.makedirs(target_dir, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(norm_path))[0]

        created_files = []
        for pr in page_ranges:
            pr_str = str(pr).strip()
            if "-" in pr_str:
                parts = pr_str.split("-")
                start_p = int(parts[0])
                end_p = int(parts[1])
                pages_to_extract = list(range(start_p, end_p + 1))
            else:
                pages_to_extract = [int(pr_str)]

            writer = pypdf.PdfWriter()
            for p_num in pages_to_extract:
                if 1 <= p_num <= total_pages:
                    writer.add_page(reader.pages[p_num - 1])
                else:
                    return {"success": False, "error": f"Page number {p_num} out of bounds (1-{total_pages})"}

            out_file = os.path.join(target_dir, f"{base_name}_part_{pr_str.replace(' ', '')}.pdf")
            with open(out_file, "wb") as f_out:
                writer.write(f_out)
            created_files.append(out_file)

        return {
            "success": True,
            "source_file": norm_path,
            "created_files": created_files,
            "total_parts": len(created_files),
            "message": f"Successfully split {os.path.basename(norm_path)} into {len(created_files)} files"
        }
    except Exception as e:
        logger.error(f"Error splitting PDF {file_path}: {e}")
        return {"success": False, "error": str(e)}


def append_to_word_document(file_path: str, content: str, heading: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Append text, bullet items, numbered lists, or new sections to an existing Microsoft Word (.docx) document.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Word document not found: {file_path}"}

        doc = docx.Document(norm_path)

        if heading:
            doc.add_heading(heading, level=2)

        for line in str(content).splitlines():
            line_str = line.strip()
            if not line_str:
                continue
            if line_str.startswith(("- ", "* ", "+ ")):
                doc.add_paragraph(line_str[2:], style='List Bullet')
            elif re.match(r'^\d+\.\s+', line_str):
                text_part = re.sub(r'^\d+\.\s+', '', line_str)
                doc.add_paragraph(text_part, style='List Number')
            else:
                doc.add_paragraph(line_str)

        doc.save(norm_path)
        return {
            "success": True,
            "file_path": norm_path,
            "message": f"Successfully appended content to {os.path.basename(norm_path)}"
        }
    except Exception as e:
        logger.error(f"Error appending to Word document {file_path}: {e}")
        return {"success": False, "error": str(e)}


def append_spreadsheet_rows(file_path: str, rows_data: List[Dict[str, Any]], sheet_name: Optional[str] = None, **kwargs) -> Dict[str, Any]:
    """
    Append rows (as list of dictionaries) to an existing CSV or Excel (.xlsx) spreadsheet.
    """
    try:
        norm_path = os.path.abspath(os.path.expanduser(file_path))
        if not os.path.exists(norm_path):
            return {"success": False, "error": f"Spreadsheet not found: {file_path}"}

        if not isinstance(rows_data, list) or len(rows_data) == 0:
            return {"success": False, "error": "rows_data must be a non-empty list of dictionary rows"}

        if norm_path.lower().endswith(".csv"):
            new_df = pd.DataFrame(rows_data)
            new_df.to_csv(norm_path, mode="a", header=False, index=False)
        elif norm_path.lower().endswith((".xlsx", ".xls")):
            import openpyxl
            wb = openpyxl.load_workbook(norm_path)
            ws = wb[sheet_name] if (sheet_name and sheet_name in wb.sheetnames) else wb.active
            headers = [cell.value for cell in ws[1]] if ws.max_row >= 1 else []
            if not headers:
                headers = list(rows_data[0].keys())
                ws.append(headers)

            for row_dict in rows_data:
                row_vals = [row_dict.get(h, "") for h in headers]
                ws.append(row_vals)
            wb.save(norm_path)
        else:
            return {"success": False, "error": f"Unsupported spreadsheet format: {file_path}"}

        return {
            "success": True,
            "file_path": norm_path,
            "rows_appended": len(rows_data),
            "message": f"Successfully appended {len(rows_data)} rows to {os.path.basename(norm_path)}"
        }
    except Exception as e:
        logger.error(f"Error appending to spreadsheet {file_path}: {e}")
        return {"success": False, "error": str(e)}


def register_document_tools(bridge: Any) -> None:
    """Register Document analysis and creation tools into MCP bridge."""
    bridge.register_manual_tool(
        name="create_pdf_document",
        description="Create a beautifully formatted, publication-grade PDF report or document from Markdown/text. Automatically styles headers, tables, callouts, and code blocks, saves to the user's Downloads folder, and opens it on desktop.",
        input_schema={
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The title of the PDF document/report (e.g. 'Bliss Point Media: Comprehensive Research Report')"
                },
                "content_markdown": {
                    "type": "string",
                    "description": "The complete markdown text content for the document with headings (#, ##), bullet points, tables, and analysis"
                },
                "filename": {
                    "type": "string",
                    "description": "Optional custom filename for the PDF (e.g. 'Blisspoint_Media_Report.pdf')"
                },
                "subtitle": {
                    "type": "string",
                    "description": "Optional subtitle for the document"
                },
                "author": {
                    "type": "string",
                    "default": "FRIDAY AI Research",
                    "description": "Author name or organization to display in the document header"
                },
                "open_after_create": {
                    "type": "boolean",
                    "default": True,
                    "description": "Whether to immediately open the generated PDF in the default Windows PDF viewer"
                }
            },
            "required": ["title", "content_markdown"]
        },
        handler=create_pdf_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="read_pdf_document",
        description="Extract text and metadata from PDF files with page limits",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to PDF file"},
                "max_pages": {"type": "integer", "default": 20, "description": "Max pages to extract"}
            },
            "required": ["file_path"]
        },
        handler=read_pdf_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="read_docx_document",
        description="Extract text, headings, and tables from Microsoft Word (.docx) documents",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to .docx file"}
            },
            "required": ["file_path"]
        },
        handler=read_docx_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="analyze_spreadsheet",
        description="Analyze Excel (.xlsx) and CSV spreadsheets, inspect columns, row counts, and summary statistics",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Path to Excel/CSV file"},
                "query_type": {"type": "string", "enum": ["summary", "head", "describe"], "default": "summary"}
            },
            "required": ["file_path"]
        },
        handler=analyze_spreadsheet,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="generate_data_chart",
        description="Generate publication-grade, high-DPI (300 DPI) data visualization charts (bar, horizontal_bar, line, pie, donut, area, scatter) using Matplotlib and return the chart image path.",
        input_schema={
            "type": "object",
            "properties": {
                "chart_type": {
                    "type": "string",
                    "enum": ["bar", "horizontal_bar", "line", "pie", "donut", "area", "scatter"],
                    "description": "Type of visual chart to generate"
                },
                "title": {"type": "string", "description": "Title displayed on top of the chart"},
                "data": {
                    "type": "object",
                    "description": "Chart data dictionary, e.g. {'labels': ['Q1', 'Q2', 'Q3'], 'values': [120, 230, 310]} or {'OpenAI': 40, 'Anthropic': 35, 'Ollama': 25}"
                },
                "x_label": {"type": "string", "description": "Optional X-axis label"},
                "y_label": {"type": "string", "description": "Optional Y-axis label"},
                "theme": {
                    "type": "string",
                    "enum": ["dark", "light"],
                    "default": "dark",
                    "description": "Color theme for the chart"
                },
                "output_path": {"type": "string", "description": "Optional custom file path to save the chart PNG"}
            },
            "required": ["chart_type", "title", "data"]
        },
        handler=generate_data_chart,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="create_word_document",
        description="Create a formatted Microsoft Word (.docx) document from Markdown/text with headings, bullet lists, bold/italic runs, and tables, saves it, and opens it on desktop",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Title of the Word document"},
                "content_markdown": {"type": "string", "description": "Content of the document in Markdown format"},
                "filename": {"type": "string", "description": "Optional custom filename (e.g. 'Project_Summary.docx')"},
                "save_dir": {"type": "string", "description": "Optional directory to save file (defaults to Downloads)"},
                "open_after_create": {"type": "boolean", "default": True, "description": "Whether to automatically open document in Word"}
            },
            "required": ["title", "content_markdown"]
        },
        handler=create_word_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="draft_and_paste_document",
        description="Draft text/report/content and immediately paste it via clipboard (Ctrl+V) into the active application window (Slack, Word, browser, etc.)",
        input_schema={
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "Text content to copy and paste"}
            },
            "required": ["content"]
        },
        handler=draft_and_paste_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="merge_pdf_documents",
        description="Merge multiple PDF files in ordered sequence into a single unified PDF file",
        input_schema={
            "type": "object",
            "properties": {
                "input_paths": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of absolute or relative paths to the PDF files to merge"
                },
                "output_path": {
                    "type": "string",
                    "description": "Path where the merged PDF should be saved"
                }
            },
            "required": ["input_paths", "output_path"]
        },
        handler=merge_pdf_documents,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="split_pdf_document",
        description="Split a PDF document into multiple PDFs by page ranges (e.g. ['1-3', '4-5'])",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the source PDF file to split"
                },
                "page_ranges": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Page ranges to split into individual files (e.g. ['1-2', '3-5'])"
                },
                "output_dir": {
                    "type": "string",
                    "description": "Optional directory to save split PDFs"
                }
            },
            "required": ["file_path", "page_ranges"]
        },
        handler=split_pdf_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="append_to_word_document",
        description="Append text, bullet points, or new sections to an existing Microsoft Word (.docx) document",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to existing .docx file"
                },
                "content": {
                    "type": "string",
                    "description": "Text content to append (supports bullet points starting with - or *)"
                },
                "heading": {
                    "type": "string",
                    "description": "Optional section heading to insert before the content"
                }
            },
            "required": ["file_path", "content"]
        },
        handler=append_to_word_document,
        server_name="documents"
    )
    bridge.register_manual_tool(
        name="append_spreadsheet_rows",
        description="Append rows of data (list of dictionaries) to an existing CSV or Excel (.xlsx) spreadsheet",
        input_schema={
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to existing CSV or Excel file"
                },
                "rows_data": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "List of row dictionaries to append"
                },
                "sheet_name": {
                    "type": "string",
                    "description": "Optional sheet name for Excel workbooks"
                }
            },
            "required": ["file_path", "rows_data"]
        },
        handler=append_spreadsheet_rows,
        server_name="documents"
    )

