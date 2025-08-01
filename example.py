#!/usr/bin/env python3
"""
Example script demonstrating how to use the PDF Extractor.

This script shows various ways to extract images and tables from PDF files.
"""

from pdf_extractor import PDFExtractor
import os
from pathlib import Path

def main():
    """Demonstrate different usage patterns of the PDF extractor."""
    
    print("📄 PDF Extractor - Example Usage")
    print("=" * 50)
    
    # Example 1: Basic extraction
    print("\n1️⃣ Basic Extraction Example")
    print("-" * 30)
    
    # Check if there's a sample PDF in the current directory
    sample_pdfs = list(Path(".").glob("*.pdf"))
    
    if sample_pdfs:
        pdf_path = str(sample_pdfs[0])
        print(f"Found PDF: {pdf_path}")
        
        # Create extractor
        extractor = PDFExtractor("example_output")
        
        # Extract everything
        print("Extracting images and tables...")
        results = extractor.extract_all(pdf_path)
        
        # Print summary
        print(extractor.get_summary(results))
        
    else:
        print("No PDF files found in current directory.")
        print("Please place a PDF file in this directory to test the extractor.")
        return
    
    # Example 2: Extract only images with custom settings
    print("\n2️⃣ Image-Only Extraction Example")
    print("-" * 30)
    
    extractor_images = PDFExtractor("example_images_only")
    images = extractor_images.extract_images(pdf_path, min_width=100, min_height=100)
    
    print(f"Extracted {len(images)} images (min size: 100x100)")
    for img in images:
        print(f"  - {img['filename']} ({img['width']}x{img['height']})")
    
    # Example 3: Extract tables using different methods
    print("\n3️⃣ Table Extraction Methods Comparison")
    print("-" * 30)
    
    extractor_tables = PDFExtractor("example_tables_only")
    
    # pdfplumber tables
    pdfplumber_tables = extractor_tables.extract_tables_pdfplumber(pdf_path)
    print(f"pdfplumber: {len(pdfplumber_tables)} tables")
    
    # tabula tables
    tabula_tables = extractor_tables.extract_tables_tabula(pdf_path)
    print(f"tabula: {len(tabula_tables)} tables")
    
    # camelot tables
    camelot_tables = extractor_tables.extract_tables_camelot(pdf_path)
    print(f"camelot: {len(camelot_tables)} tables")
    
    # Example 4: Show table details
    print("\n4️⃣ Table Details Example")
    print("-" * 30)
    
    all_tables = []
    all_tables.extend([(t, 'pdfplumber') for t in pdfplumber_tables])
    all_tables.extend([(t, 'tabula') for t in tabula_tables])
    all_tables.extend([(t, 'camelot') for t in camelot_tables])
    
    for table, method in all_tables:
        print(f"\nMethod: {method}")
        print(f"File: {table['filename']}")
        print(f"Size: {table['rows']} rows x {table['columns']} columns")
        
        if 'accuracy' in table:
            print(f"Accuracy: {table['accuracy']:.2f}")
        
        # Show first few rows
        if 'dataframe' in table and table['dataframe'] is not None:
            print("First 3 rows:")
            print(table['dataframe'].head(3).to_string())
    
    # Example 5: Batch processing (if multiple PDFs)
    print("\n5️⃣ Batch Processing Example")
    print("-" * 30)
    
    if len(sample_pdfs) > 1:
        batch_extractor = PDFExtractor("batch_output")
        
        for pdf_file in sample_pdfs:
            print(f"\nProcessing: {pdf_file.name}")
            try:
                results = batch_extractor.extract_all(str(pdf_file))
                print(f"  - Images: {len(results['images'])}")
                print(f"  - Tables: {len(results['tables_pdfplumber']) + len(results['tables_tabula']) + len(results['tables_camelot'])}")
            except Exception as e:
                print(f"  - Error: {e}")
    else:
        print("Only one PDF found. Add more PDFs to see batch processing in action.")
    
    print("\n✅ Examples completed!")
    print("\n📁 Check the following directories for extracted content:")
    print("  - example_output/")
    print("  - example_images_only/")
    print("  - example_tables_only/")
    if len(sample_pdfs) > 1:
        print("  - batch_output/")
    
    print("\n🚀 To run the web interface:")
    print("  streamlit run streamlit_app.py")
    
    print("\n💡 To use from command line:")
    print(f"  python pdf_extractor.py {sample_pdfs[0].name}")

if __name__ == "__main__":
    main() 