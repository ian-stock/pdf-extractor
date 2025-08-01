import os
import fitz  # PyMuPDF
import pdfplumber
import tabula
import camelot
import pandas as pd
import numpy as np
from PIL import Image
import cv2
import matplotlib.pyplot as plt
from pathlib import Path
import logging
from typing import List, Dict, Tuple, Optional
import io

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFExtractor:
    """
    A comprehensive PDF extractor that can extract images and tables from PDF files.
    """
    
    def __init__(self, output_dir: str = "extracted_content"):
        """
        Initialize the PDF extractor.
        
        Args:
            output_dir: Directory to save extracted content
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "images").mkdir(exist_ok=True)
        (self.output_dir / "tables").mkdir(exist_ok=True)
        
    def extract_images(self, pdf_path: str, min_width: int = 50, min_height: int = 50) -> List[Dict]:
        """
        Extract images from PDF using PyMuPDF.
        
        Args:
            pdf_path: Path to the PDF file
            min_width: Minimum width for images to extract
            min_height: Minimum height for images to extract
            
        Returns:
            List of dictionaries containing image information
        """
        extracted_images = []
        
        try:
            doc = fitz.open(pdf_path)
            pdf_name = Path(pdf_path).stem
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    try:
                        # Get image data
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        
                        # Skip if image is too small
                        if pix.width < min_width or pix.height < min_height:
                            pix = None
                            continue
                        
                        # Convert to PIL Image
                        img_data = pix.tobytes("png")
                        pil_image = Image.open(io.BytesIO(img_data))
                        
                        # Save image
                        img_filename = f"{pdf_name}_page_{page_num + 1}_img_{img_index + 1}.png"
                        img_path = self.output_dir / "images" / img_filename
                        pil_image.save(img_path)
                        
                        extracted_images.append({
                            'page': page_num + 1,
                            'index': img_index + 1,
                            'filename': img_filename,
                            'path': str(img_path),
                            'width': pix.width,
                            'height': pix.height,
                            'size_bytes': len(img_data)
                        })
                        
                        logger.info(f"Extracted image: {img_filename}")
                        
                    except Exception as e:
                        logger.warning(f"Failed to extract image {img_index} from page {page_num + 1}: {e}")
                    finally:
                        if 'pix' in locals():
                            pix = None
            
            doc.close()
            
        except Exception as e:
            logger.error(f"Error extracting images from {pdf_path}: {e}")
            
        return extracted_images
    
    def extract_tables_pdfplumber(self, pdf_path: str) -> List[Dict]:
        """
        Extract tables using pdfplumber.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing table information
        """
        extracted_tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                pdf_name = Path(pdf_path).stem
                
                for page_num, page in enumerate(pdf.pages):
                    tables = page.extract_tables()
                    
                    for table_index, table in enumerate(tables):
                        if table and len(table) > 1:  # Ensure table has data
                            # Convert to pandas DataFrame
                            df = pd.DataFrame(table[1:], columns=table[0])
                            
                            # Save table
                            table_filename = f"{pdf_name}_page_{page_num + 1}_table_{table_index + 1}.csv"
                            table_path = self.output_dir / "tables" / table_filename
                            df.to_csv(table_path, index=False)
                            
                            extracted_tables.append({
                                'page': page_num + 1,
                                'index': table_index + 1,
                                'filename': table_filename,
                                'path': str(table_path),
                                'rows': len(df),
                                'columns': len(df.columns),
                                'dataframe': df
                            })
                            
                            logger.info(f"Extracted table: {table_filename}")
                            
        except Exception as e:
            logger.error(f"Error extracting tables with pdfplumber from {pdf_path}: {e}")
            
        return extracted_tables
    
    def extract_tables_tabula(self, pdf_path: str) -> List[Dict]:
        """
        Extract tables using tabula-py.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing table information
        """
        extracted_tables = []
        
        try:
            # Extract all tables from all pages
            tables = tabula.read_pdf(pdf_path, pages='all', multiple_tables=True)
            pdf_name = Path(pdf_path).stem
            
            for table_index, df in enumerate(tables):
                if not df.empty:
                    # Save table
                    table_filename = f"{pdf_name}_tabula_table_{table_index + 1}.csv"
                    table_path = self.output_dir / "tables" / table_filename
                    df.to_csv(table_path, index=False)
                    
                    extracted_tables.append({
                        'index': table_index + 1,
                        'filename': table_filename,
                        'path': str(table_path),
                        'rows': len(df),
                        'columns': len(df.columns),
                        'dataframe': df
                    })
                    
                    logger.info(f"Extracted table with tabula: {table_filename}")
                    
        except Exception as e:
            logger.error(f"Error extracting tables with tabula from {pdf_path}: {e}")
            
        return extracted_tables
    
    def extract_tables_camelot(self, pdf_path: str) -> List[Dict]:
        """
        Extract tables using camelot-py.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing table information
        """
        extracted_tables = []
        
        try:
            # Extract tables using camelot
            tables = camelot.read_pdf(pdf_path, pages='all')
            pdf_name = Path(pdf_path).stem
            
            for table_index, table in enumerate(tables):
                if table.df is not None and not table.df.empty:
                    # Save table
                    table_filename = f"{pdf_name}_camelot_table_{table_index + 1}.csv"
                    table_path = self.output_dir / "tables" / table_filename
                    table.df.to_csv(table_path, index=False)
                    
                    extracted_tables.append({
                        'index': table_index + 1,
                        'filename': table_filename,
                        'path': str(table_path),
                        'rows': len(table.df),
                        'columns': len(table.df.columns),
                        'accuracy': table.accuracy,
                        'whitespace': table.whitespace,
                        'dataframe': table.df
                    })
                    
                    logger.info(f"Extracted table with camelot: {table_filename} (accuracy: {table.accuracy:.2f})")
                    
        except Exception as e:
            logger.error(f"Error extracting tables with camelot from {pdf_path}: {e}")
            
        return extracted_tables
    
    def extract_all(self, pdf_path: str) -> Dict:
        """
        Extract both images and tables from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing all extracted content
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        logger.info(f"Starting extraction from: {pdf_path}")
        
        results = {
            'pdf_path': pdf_path,
            'pdf_name': Path(pdf_path).stem,
            'images': [],
            'tables_pdfplumber': [],
            'tables_tabula': [],
            'tables_camelot': []
        }
        
        # Extract images
        logger.info("Extracting images...")
        results['images'] = self.extract_images(pdf_path)
        
        # Extract tables using different methods
        logger.info("Extracting tables with pdfplumber...")
        results['tables_pdfplumber'] = self.extract_tables_pdfplumber(pdf_path)
        
        logger.info("Extracting tables with tabula...")
        results['tables_tabula'] = self.extract_tables_tabula(pdf_path)
        
        logger.info("Extracting tables with camelot...")
        results['tables_camelot'] = self.extract_tables_camelot(pdf_path)
        
        # Print summary
        total_images = len(results['images'])
        total_tables = (len(results['tables_pdfplumber']) + 
                       len(results['tables_tabula']) + 
                       len(results['tables_camelot']))
        
        logger.info(f"Extraction complete!")
        logger.info(f"  - Images extracted: {total_images}")
        logger.info(f"  - Tables extracted: {total_tables}")
        logger.info(f"  - Output directory: {self.output_dir}")
        
        return results
    
    def get_summary(self, results: Dict) -> str:
        """
        Generate a summary of the extraction results.
        
        Args:
            results: Results from extract_all method
            
        Returns:
            Formatted summary string
        """
        summary = f"""
PDF Extraction Summary
=====================
File: {results['pdf_name']}
Output Directory: {self.output_dir}

Images:
  - Total extracted: {len(results['images'])}
  - Saved to: {self.output_dir / 'images'}

Tables:
  - pdfplumber: {len(results['tables_pdfplumber'])} tables
  - tabula: {len(results['tables_tabula'])} tables
  - camelot: {len(results['tables_camelot'])} tables
  - Total: {len(results['tables_pdfplumber']) + len(results['tables_tabula']) + len(results['tables_camelot'])} tables
  - Saved to: {self.output_dir / 'tables'}
"""
        return summary


def main():
    """Command-line interface for the PDF extractor."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Extract images and tables from PDF files')
    parser.add_argument('pdf_path', help='Path to the PDF file')
    parser.add_argument('--output-dir', default='extracted_content', 
                       help='Output directory for extracted content')
    parser.add_argument('--min-width', type=int, default=50,
                       help='Minimum width for images to extract')
    parser.add_argument('--min-height', type=int, default=50,
                       help='Minimum height for images to extract')
    
    args = parser.parse_args()
    
    # Create extractor and extract content
    extractor = PDFExtractor(args.output_dir)
    results = extractor.extract_all(args.pdf_path)
    
    # Print summary
    print(extractor.get_summary(results))


if __name__ == "__main__":
    main() 