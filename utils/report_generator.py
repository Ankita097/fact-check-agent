from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from datetime import datetime
import io
from typing import List, Dict

def generate_pdf_report(verified_claims: List[Dict], pdf_name: str) -> bytes:
    """
    Generate a PDF report from verified claims.

    Args:
        verified_claims: List of dictionaries containing claim verification results
        pdf_name: Name of the original PDF file

    Returns:
        PDF content as bytes
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                          rightMargin=72, leftMargin=72,
                          topMargin=72, bottomMargin=18)

    # Container for the 'Flowable' objects
    elements = []

    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        spaceAfter=12,
        textColor=colors.darkblue
    )
    normal_style = styles['Normal']
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )

    # Title
    title = Paragraph(f"Fact Check Report", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))

    # Subtitle
    subtitle = Paragraph(f"Analysis of: {pdf_name}", heading_style)
    elements.append(subtitle)
    elements.append(Spacer(1, 12))

    # Date
    date_para = Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %P')}", normal_style)
    elements.append(date_para)
    elements.append(Spacer(1, 20))

    # Summary
    elements.append(Paragraph("Executive Summary", heading_style))

    total_claims = len(verified_claims)
    verified_count = len([c for c in verified_claims if c.get('status') == 'VERIFIED'])
    inaccurate_count = len([c for c in verified_claims if c.get('status') == 'INACCURATE'])
    false_count = len([c for c in verified_claims if c.get('status') == 'FALSE'])

    summary_data = [
        ["Metric", "Count"],
        ["Total Claims Analyzed", str(total_claims)],
        ["✅ Verified", str(verified_count)],
        ["⚠️ Inaccurate", str(inaccurate_count)],
        ["❌ False", str(false_count)],
        ["Accuracy Rate", f"{(verified_count/total_claims*100) if total_claims > 0 else 0:.1f}%"]
    ]

    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # Detailed Results
    elements.append(Paragraph("Detailed Verification Results", heading_style))
    elements.append(Spacer(1, 12))

    if verified_claims:
        # Prepare table data
        data = [["#", "Claim", "Status", "Confidence", "Sources"]]

        for i, claim in enumerate(verified_claims, 1):
            # Truncate claim for table display
            claim_text = claim.get('claim', '')
            if len(claim_text) > 50:
                claim_text = claim_text[:47] + "..."

            status = claim.get('status', 'UNKNOWN')
            confidence = claim.get('confidence', 'Low')

            # Format sources
            sources = claim.get('sources', [])
            if sources:
                source_text = f"{len(sources)} source(s)"
                if len(sources) <= 2:
                    source_text = ", ".join([s.get('title', 'Source') if isinstance(s, dict) else str(s) for s in sources])
            else:
                source_text = "None"

            data.append([str(i), claim_text, status, confidence, source_text])

        # Create table
        results_table = Table(data, colWidths=[0.5*inch, 2.5*inch, 1*inch, 1*inch, 1.5*inch])
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))

        elements.append(results_table)
    else:
        elements.append(Paragraph("No claims were found in the document.", normal_style))

    elements.append(Spacer(1, 20))

    # Detailed explanations
    elements.append(Paragraph("Detailed Explanations", heading_style))
    elements.append(Spacer(1, 12))

    for i, claim in enumerate(verified_claims, 1):
        elements.append(Paragraph(f"{i}. {claim.get('claim', '')}", normal_style))
        elements.append(Paragraph(f"<b>Status:</font> {claim.get('status', 'UNKNOWN')}", normal_style))
        elements.append(Paragraph(f"<b>Confidence:</font> {claim.get('confidence', 'Low')}", normal_style))
        elements.append(Paragraph(f"<b>Explanation:</font> {claim.get('explanation', 'No explanation provided')}", normal_style))

        if claim.get('correct_fact'):
            elements.append(Paragraph(f"<b>Corrected Font:</font> {claim.get('correct_fact')}", normal_style))

        sources = claim.get('sources', [])
        if sources:
            elements.append(Paragraph("<b>Sources:</font>", normal_style))
            for j, source in enumerate(sources, 1):
                if isinstance(source, dict):
                    elements.append(Paragraph(
                        f"{j}. <a href=\"{source.get('url', '#')}\">{source.get('title', 'Source')}</a>",
                        normal_style
                    ))
                else:
                    elements.append(Paragraph(f"{j}. {source}", normal_style))
        elements.append(Spacer(1, 12))

    # Footer
    elements.append(Spacer(1, 30))
    footer = Paragraph(
        "This report was generated by Fact Check Agent using AI-powered analysis. "
        "For verification purposes, please consult the original sources.",
        footer_style
    )
    elements.append(footer)

    # Build PDF
    doc.build(elements)

    # Get the value of the BytesIO buffer
    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes

# Alternative class-based interface
class ReportGenerator:
    def __init__(self):
        pass

    def generate_report(self, document_name: str, verification_results: List[Dict], summary_metrics: Dict) -> bytes:
        """
        Generate report (compatible with previous interface).

        Args:
            document_name: Name of the document
            verification_results: List of verification results
            summary_metrics: Summary metrics dictionary

        Returns:
            PDF bytes
        """
        return generate_pdf_report(verification_results, document_name)