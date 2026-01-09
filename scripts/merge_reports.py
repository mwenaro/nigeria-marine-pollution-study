"""
Thesis Report Merger Script
Merges Results, Discussion, and Conclusion sections into a single comprehensive report.
"""

import os
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_page_break(doc):
    """Add a page break to the document."""
    doc.add_page_break()

def copy_paragraph_formatting(source_para, target_para):
    """Copy formatting from source paragraph to target paragraph."""
    if source_para.style:
        target_para.style = source_para.style
    target_para.alignment = source_para.alignment
    
    # Copy runs with formatting
    for source_run in source_para.runs:
        target_run = target_para.add_run(source_run.text)
        if source_run.bold:
            target_run.bold = True
        if source_run.italic:
            target_run.italic = True
        if source_run.underline:
            target_run.underline = True
        if source_run.font.size:
            target_run.font.size = source_run.font.size
        if source_run.font.color.rgb:
            target_run.font.color.rgb = source_run.font.color.rgb

def copy_table_formatting(source_table, target_table):
    """Copy table formatting from source to target."""
    # Copy table style
    if hasattr(source_table, 'style') and source_table.style:
        target_table.style = source_table.style
    
    # Copy cell content and formatting
    for src_row, tgt_row in zip(source_table.rows, target_table.rows):
        for src_cell, tgt_cell in zip(src_row.cells, tgt_row.cells):
            # Clear target cell
            tgt_cell.text = ""
            
            # Copy paragraphs
            for src_para in src_cell.paragraphs:
                if src_para.text.strip():
                    tgt_para = tgt_cell.paragraphs[0] if tgt_cell.paragraphs[0].text == "" else tgt_cell.add_paragraph()
                    tgt_para.text = src_para.text
                    tgt_para.style = src_para.style
                    tgt_para.alignment = src_para.alignment

def merge_documents(source_path, target_doc, add_break=True):
    """Merge a source document into the target document."""
    source_doc = Document(source_path)
    
    print(f"   Processing: {source_path.name}")
    
    # Skip the first heading if it exists (we'll manage section structure)
    start_index = 0
    if len(source_doc.paragraphs) > 0:
        first_para = source_doc.paragraphs[0]
        if first_para.style.name.startswith('Heading'):
            start_index = 1
    
    # Copy all paragraphs and tables
    element_index = 0
    for element in source_doc.element.body:
        # Handle paragraphs
        if element.tag.endswith('p'):
            para_index = sum(1 for p in source_doc.element.body[:element_index] if p.tag.endswith('p'))
            if para_index >= start_index:
                source_para = source_doc.paragraphs[para_index]
                target_para = target_doc.add_paragraph()
                
                # Copy text with formatting
                target_para.text = ""
                for run in source_para.runs:
                    target_run = target_para.add_run(run.text)
                    target_run.bold = run.bold
                    target_run.italic = run.italic
                    target_run.underline = run.underline
                    if run.font.size:
                        target_run.font.size = run.font.size
                    if run.font.color.rgb:
                        target_run.font.color.rgb = run.font.color.rgb
                
                target_para.style = source_para.style
                target_para.alignment = source_para.alignment
        
        # Handle tables
        elif element.tag.endswith('tbl'):
            table_index = sum(1 for t in source_doc.element.body[:element_index] if t.tag.endswith('tbl'))
            source_table = source_doc.tables[table_index]
            
            # Create new table in target
            target_table = target_doc.add_table(
                rows=len(source_table.rows),
                cols=len(source_table.columns)
            )
            target_table.style = source_table.style if hasattr(source_table, 'style') else 'Table Grid'
            
            # Copy content
            for src_row, tgt_row in zip(source_table.rows, target_table.rows):
                for src_cell, tgt_cell in zip(src_row.cells, tgt_row.cells):
                    tgt_cell.text = ""
                    for src_para in src_cell.paragraphs:
                        tgt_para = tgt_cell.paragraphs[0] if tgt_cell.paragraphs[0].text == "" else tgt_cell.add_paragraph()
                        tgt_para.text = src_para.text
                        tgt_para.style = src_para.style
        
        element_index += 1
    
    # Add page break after section (except for last document)
    if add_break:
        add_page_break(target_doc)

def create_title_page(doc):
    """Create a professional title page."""
    # Add spacing
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Title
    title = doc.add_paragraph()
    title_run = title.add_run('ECOLOGICAL RISK ASSESSMENT\nOF PETROLEUM-CONTAMINATED ENVIRONMENTS\nIN NIGERIA')
    title_run.font.size = Pt(18)
    title_run.bold = True
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add spacing
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle_run = subtitle.add_run('A Comprehensive Analysis of Risk Quotients, Regulatory Compliance,\nand Environmental Management Implications')
    subtitle_run.font.size = Pt(12)
    subtitle_run.italic = True
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add spacing
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Date and document info
    date_para = doc.add_paragraph()
    date_run = date_para.add_run('January 2026')
    date_run.font.size = Pt(11)
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()

def create_table_of_contents(doc, sections):
    """Create a table of contents page."""
    toc_heading = doc.add_heading('TABLE OF CONTENTS', level=1)
    toc_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()
    
    for i, section in enumerate(sections, 1):
        toc_para = doc.add_paragraph(f'{i}. {section}', style='List Number')
        toc_para.paragraph_format.left_indent = Inches(0.5)
    
    doc.add_page_break()

def create_executive_summary(doc):
    """Create an executive summary page."""
    doc.add_heading('EXECUTIVE SUMMARY', level=1)
    
    summary_text = (
        "This comprehensive ecological risk assessment evaluates contamination patterns in petroleum-impacted "
        "environments within Nigeria's maritime zone. The analysis integrates Risk Quotient methodology, regulatory "
        "compliance assessment, and policy implications to provide evidence-based guidance for environmental management.\n\n"
        
        "Key Findings:\n\n"
        "• Multiple inorganic contaminants exceed established protective thresholds across distributed sampling sites\n"
        "• Significant regulatory compliance failures identified relative to DPR intervention values\n"
        "• Meta-analytical approaches confirm consistency of risk signals across geographic zones\n"
        "• Substantial constraints on sustainable maritime development and blue economy implementation\n"
        "• Urgent need for enhanced operational standards, legacy remediation, and regulatory strengthening\n\n"
        
        "The assessment demonstrates that current contamination levels require decisive institutional action grounded "
        "in scientific evidence and principles of environmental stewardship. Strategic implementation of evidence-based "
        "policy recommendations can simultaneously advance environmental protection and sustainable development objectives."
    )
    add_paragraph(doc, summary_text, justify=False)
    
    doc.add_page_break()

def add_paragraph(doc, text, style='Normal', justify=True):
    """Add a formatted paragraph to the document."""
    para = doc.add_paragraph(text, style=style)
    if justify:
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return para

def main():
    # Define paths
    output_dir = Path('outputs')
    reports_dir = output_dir / 'reports'
    
    results_file = reports_dir / 'Results_Section.docx'
    discussion_file = reports_dir / 'Discussion_Section.docx'
    conclusion_file = reports_dir / 'Conclusion_and_Policy.docx'
    final_file = reports_dir / 'Final_Thesis_Report.docx'
    
    print("=" * 70)
    print("THESIS REPORT MERGER")
    print("=" * 70)
    
    # Check if source files exist
    print("\n1. Checking for source documents...")
    missing_files = []
    
    if not results_file.exists():
        missing_files.append(f"Results_Section.docx")
        print(f"   ✗ {results_file.name} NOT FOUND")
    else:
        print(f"   ✓ {results_file.name} found")
    
    if not discussion_file.exists():
        missing_files.append(f"Discussion_Section.docx")
        print(f"   ✗ {discussion_file.name} NOT FOUND")
    else:
        print(f"   ✓ {discussion_file.name} found")
    
    if not conclusion_file.exists():
        missing_files.append(f"Conclusion_and_Policy.docx")
        print(f"   ✗ {conclusion_file.name} NOT FOUND")
    else:
        print(f"   ✓ {conclusion_file.name} found")
    
    if missing_files:
        print(f"\n   ERROR: Missing {len(missing_files)} source file(s):")
        for f in missing_files:
            print(f"      - {f}")
        print("\n   Please ensure all section documents have been generated first.")
        return
    
    print("\n   All source documents located successfully!")
    
    # Create new document
    print("\n2. Creating merged document...")
    final_doc = Document()
    
    # Set document margins
    section = final_doc.sections[0]
    section.page_height = Inches(11)
    section.page_width = Inches(8.5)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    
    # Create title page
    print("   - Creating title page...")
    create_title_page(final_doc)
    
    # Create table of contents
    print("   - Creating table of contents...")
    sections = [
        'Results',
        'Discussion',
        'Conclusion and Policy Recommendations'
    ]
    create_table_of_contents(final_doc, sections)
    
    # Create executive summary
    print("   - Creating executive summary...")
    create_executive_summary(final_doc)
    
    # Merge documents
    print("\n3. Merging report sections...")
    merge_documents(results_file, final_doc, add_break=True)
    merge_documents(discussion_file, final_doc, add_break=True)
    merge_documents(conclusion_file, final_doc, add_break=False)
    
    # Save merged document
    print(f"\n4. Saving merged document...")
    final_doc.save(final_file)
    
    # Get file size
    file_size = final_file.stat().st_size / 1024  # Size in KB
    
    print(f"\n{'=' * 70}")
    print("THESIS REPORT MERGER COMPLETED SUCCESSFULLY")
    print(f"{'=' * 70}")
    print(f"\nMerged document saved to: {final_file}")
    print(f"File size: {file_size:.1f} KB")
    print(f"\nDocument structure:")
    print("  1. Title Page")
    print("  2. Table of Contents")
    print("  3. Executive Summary")
    print("  4. Results Section")
    print("  5. Discussion Section")
    print("  6. Conclusion and Policy Recommendations")
    print(f"\nTotal pages: ~{5 + 10 + 8 + 15} (estimated)")
    print(f"\n{'=' * 70}")
    print("\nThe final thesis report is ready for review and submission.")
    print("=" * 70)

if __name__ == "__main__":
    main()
