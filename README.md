# PDF Extractor

A comprehensive Python application for extracting images and tables from PDF files. This tool provides both a command-line interface and a beautiful web interface built with Streamlit.

## Features

### 🖼️ Image Extraction
- Extract images from PDF files using PyMuPDF
- Configurable minimum image size filters
- High-quality image preservation
- Automatic organization by page and image index

### 📊 Table Extraction
- **Multiple extraction methods** for maximum accuracy:
  - **pdfplumber**: Fast and reliable for simple tables
  - **tabula-py**: Excellent for complex table structures
  - **camelot-py**: Advanced table detection with accuracy metrics
- Export tables to CSV format
- Maintain table structure and formatting

### 🎯 Key Capabilities
- **Batch processing** support
- **Configurable extraction parameters**
- **Multiple output formats** (PNG for images, CSV for tables)
- **Comprehensive logging** and error handling
- **Beautiful web interface** with real-time progress tracking
- **Download functionality** for individual files or complete archives

## Installation

### Prerequisites
- Python 3.8 or higher
- Java Runtime Environment (JRE) - required for tabula-py

### Setup

1. **Clone or download the project:**
   ```bash
   git clone <repository-url>
   cd pdf_extractor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Java (if not already installed):**
   - **macOS:** `brew install openjdk`
   - **Ubuntu/Debian:** `sudo apt-get install default-jre`
   - **Windows:** Download from [Oracle Java](https://www.oracle.com/java/technologies/downloads/)

## Usage

### Command Line Interface

#### Basic Usage
```bash
python pdf_extractor.py path/to/your/file.pdf
```

#### Advanced Options
```bash
python pdf_extractor.py path/to/your/file.pdf \
    --output-dir my_extracted_content \
    --min-width 100 \
    --min-height 100
```

#### Command Line Arguments
- `pdf_path`: Path to the PDF file (required)
- `--output-dir`: Output directory for extracted content (default: "extracted_content")
- `--min-width`: Minimum width for images to extract (default: 50)
- `--min-height`: Minimum height for images to extract (default: 50)

### Web Interface (Streamlit)

1. **Launch the web application:**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Open your browser** and navigate to the provided URL (usually `http://localhost:8501`)

3. **Upload a PDF file** and configure extraction settings in the sidebar

4. **Click "Start Extraction"** to begin processing

5. **View and download results** in the web interface

## Output Structure

The application creates the following directory structure:

```
extracted_content/
├── images/
│   ├── document_page_1_img_1.png
│   ├── document_page_1_img_2.png
│   └── ...
└── tables/
    ├── document_page_1_table_1.csv
    ├── document_tabula_table_1.csv
    ├── document_camelot_table_1.csv
    └── ...
```

## Dependencies

The application uses the following key libraries:

- **PyMuPDF (fitz)**: High-performance PDF processing and image extraction
- **pdfplumber**: Text and table extraction
- **tabula-py**: Advanced table extraction using Apache PDFBox
- **camelot-py**: Machine learning-based table detection
- **Pillow (PIL)**: Image processing and manipulation
- **pandas**: Data manipulation and CSV export
- **streamlit**: Web interface framework
- **opencv-python**: Computer vision for image processing
- **matplotlib**: Plotting and visualization

## Configuration Options

### Image Extraction Settings
- **Minimum width/height**: Filter out small images (icons, bullets, etc.)
- **Output format**: PNG format for maximum compatibility
- **Quality preservation**: Maintain original image quality

### Table Extraction Settings
- **Multiple methods**: Use one or more extraction methods for best results
- **Accuracy metrics**: camelot-py provides accuracy scores for table detection
- **CSV export**: Clean, structured data output

## Examples

### Example 1: Extract from a research paper
```bash
python pdf_extractor.py research_paper.pdf --output-dir research_extracted
```

### Example 2: Extract only images with size filter
```python
from pdf_extractor import PDFExtractor

extractor = PDFExtractor("my_output")
images = extractor.extract_images("document.pdf", min_width=100, min_height=100)
print(f"Extracted {len(images)} images")
```

### Example 3: Extract only tables using specific method
```python
from pdf_extractor import PDFExtractor

extractor = PDFExtractor("my_output")
tables = extractor.extract_tables_camelot("document.pdf")
for table in tables:
    print(f"Table accuracy: {table['accuracy']:.2f}")
```

## Troubleshooting

### Common Issues

1. **Java not found error:**
   - Ensure Java is installed and in your PATH
   - For tabula-py, Java 8 or higher is required

2. **Memory issues with large PDFs:**
   - Process PDFs in smaller batches
   - Increase system memory allocation

3. **Table extraction not working:**
   - Try different extraction methods (pdfplumber, tabula, camelot)
   - Check if tables are actually images in the PDF

4. **Image quality issues:**
   - Images are extracted at original resolution
   - Use image processing libraries for post-processing if needed

### Performance Tips

- **Large PDFs**: Process page by page for better memory management
- **Multiple tables**: Use camelot-py for complex table structures
- **Batch processing**: Use the command-line interface for multiple files

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for:

- Bug reports
- Feature requests
- Performance improvements
- Documentation updates

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **PyMuPDF** for excellent PDF processing capabilities
- **pdfplumber** for reliable text and table extraction
- **tabula-py** for Java-based table extraction
- **camelot-py** for advanced table detection algorithms
- **Streamlit** for the beautiful web interface framework

---

**Happy PDF extracting! 📄✨** 