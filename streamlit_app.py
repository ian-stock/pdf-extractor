import streamlit as st
import pandas as pd
import os
from pathlib import Path
import tempfile
import base64
from pdf_extractor import PDFExtractor
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
import io

# Page configuration
st.set_page_config(
    page_title="PDF Extractor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .file-uploader {
        border: 2px dashed #1f77b4;
        border-radius: 0.5rem;
        padding: 2rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">📄 PDF Extractor</h1>', unsafe_allow_html=True)
    st.markdown("Extract images and tables from PDF files with ease!")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Output directory
        output_dir = st.text_input("Output Directory", value="extracted_content")
        
        # Image extraction settings
        st.subheader("🖼️ Image Settings")
        min_width = st.number_input("Minimum Image Width", min_value=10, value=50, step=10)
        min_height = st.number_input("Minimum Image Height", min_value=10, value=50, step=10)
        
        # Table extraction settings
        st.subheader("📊 Table Settings")
        use_pdfplumber = st.checkbox("Use pdfplumber", value=True)
        use_tabula = st.checkbox("Use tabula", value=True)
        use_camelot = st.checkbox("Use camelot", value=True)
        
        # Extraction options
        st.subheader("🔧 Extraction Options")
        extract_images = st.checkbox("Extract Images", value=True)
        extract_tables = st.checkbox("Extract Tables", value=True)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📁 Upload PDF File")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload a PDF file to extract images and tables"
        )
        
        if uploaded_file is not None:
            # Display file info
            file_details = {
                "Filename": uploaded_file.name,
                "File size": f"{uploaded_file.size / 1024:.2f} KB",
                "File type": uploaded_file.type
            }
            
            st.json(file_details)
            
            # Extract button
            if st.button("🚀 Start Extraction", type="primary"):
                with st.spinner("Processing PDF..."):
                    try:
                        # Save uploaded file temporarily
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_path = tmp_file.name
                        
                        # Create extractor
                        extractor = PDFExtractor(output_dir)
                        
                        # Perform extraction based on selected options
                        results = {
                            'pdf_path': tmp_path,
                            'pdf_name': Path(uploaded_file.name).stem,
                            'images': [],
                            'tables_pdfplumber': [],
                            'tables_tabula': [],
                            'tables_camelot': []
                        }
                        
                        if extract_images:
                            results['images'] = extractor.extract_images(tmp_path, min_width, min_height)
                        
                        if extract_tables:
                            if use_pdfplumber:
                                results['tables_pdfplumber'] = extractor.extract_tables_pdfplumber(tmp_path)
                            if use_tabula:
                                results['tables_tabula'] = extractor.extract_tables_tabula(tmp_path)
                            if use_camelot:
                                results['tables_camelot'] = extractor.extract_tables_camelot(tmp_path)
                        
                        # Clean up temporary file
                        os.unlink(tmp_path)
                        
                        # Store results in session state
                        st.session_state.extraction_results = results
                        st.session_state.extractor = extractor
                        
                        st.success("✅ Extraction completed successfully!")
                        
                    except Exception as e:
                        st.error(f"❌ Error during extraction: {str(e)}")
                        if 'tmp_path' in locals():
                            os.unlink(tmp_path)
    
    with col2:
        st.header("📈 Quick Stats")
        
        if 'extraction_results' in st.session_state:
            results = st.session_state.extraction_results
            
            # Metrics
            total_images = len(results['images'])
            total_tables = (len(results['tables_pdfplumber']) + 
                           len(results['tables_tabula']) + 
                           len(results['tables_camelot']))
            
            # Display metrics
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Images", total_images)
            with col_b:
                st.metric("Tables", total_tables)
            
            # Pie chart for table extraction methods
            if total_tables > 0:
                table_methods = {
                    'pdfplumber': len(results['tables_pdfplumber']),
                    'tabula': len(results['tables_tabula']),
                    'camelot': len(results['tables_camelot'])
                }
                
                fig = px.pie(
                    values=list(table_methods.values()),
                    names=list(table_methods.keys()),
                    title="Tables by Extraction Method"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # Results section
    if 'extraction_results' in st.session_state:
        st.header("📋 Extraction Results")
        
        results = st.session_state.extraction_results
        extractor = st.session_state.extractor
        
        # Summary
        st.subheader("📊 Summary")
        summary = extractor.get_summary(results)
        st.text(summary)
        
        # Images section
        if results['images']:
            st.subheader("🖼️ Extracted Images")
            
            # Create columns for image display
            cols = st.columns(min(3, len(results['images'])))
            
            for i, img_info in enumerate(results['images']):
                col_idx = i % 3
                with cols[col_idx]:
                    try:
                        # Display image
                        img_path = Path(img_info['path'])
                        if img_path.exists():
                            image = Image.open(img_path)
                            st.image(image, caption=f"Page {img_info['page']} - {img_info['filename']}", use_column_width=True)
                            
                            # Image details
                            st.caption(f"Size: {img_info['width']}x{img_info['height']} | {img_info['size_bytes']} bytes")
                            
                            # Download button
                            with open(img_path, "rb") as file:
                                btn = st.download_button(
                                    label=f"Download {img_info['filename']}",
                                    data=file,
                                    file_name=img_info['filename'],
                                    mime="image/png"
                                )
                    except Exception as e:
                        st.error(f"Error displaying image: {e}")
        
        # Tables section
        all_tables = []
        if results['tables_pdfplumber']:
            all_tables.extend([(t, 'pdfplumber') for t in results['tables_pdfplumber']])
        if results['tables_tabula']:
            all_tables.extend([(t, 'tabula') for t in results['tables_tabula']])
        if results['tables_camelot']:
            all_tables.extend([(t, 'camelot') for t in results['tables_camelot']])
        
        if all_tables:
            st.subheader("📊 Extracted Tables")
            
            # Table selector
            table_options = [f"{method} - {table['filename']}" for table, method in all_tables]
            selected_table = st.selectbox("Select a table to view:", table_options)
            
            if selected_table:
                # Find the selected table
                for table, method in all_tables:
                    if f"{method} - {table['filename']}" == selected_table:
                        st.write(f"**Method:** {method}")
                        st.write(f"**File:** {table['filename']}")
                        
                        if 'rows' in table:
                            st.write(f"**Rows:** {table['rows']}, **Columns:** {table['columns']}")
                        
                        if 'accuracy' in table:
                            st.write(f"**Accuracy:** {table['accuracy']:.2f}")
                        
                        # Display table
                        if 'dataframe' in table and table['dataframe'] is not None:
                            st.dataframe(table['dataframe'], use_container_width=True)
                            
                            # Download button
                            csv = table['dataframe'].to_csv(index=False)
                            st.download_button(
                                label=f"Download {table['filename']}",
                                data=csv,
                                file_name=table['filename'],
                                mime="text/csv"
                            )
                        break
        
        # Download all results
        st.subheader("💾 Download All Results")
        
        if st.button("📦 Download All Extracted Content"):
            # Create a zip file with all extracted content
            import zipfile
            
            zip_path = Path(output_dir) / f"{results['pdf_name']}_extracted_content.zip"
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                # Add images
                for img_info in results['images']:
                    img_path = Path(img_info['path'])
                    if img_path.exists():
                        zipf.write(img_path, f"images/{img_info['filename']}")
                
                # Add tables
                for table, method in all_tables:
                    table_path = Path(table['path'])
                    if table_path.exists():
                        zipf.write(table_path, f"tables/{table['filename']}")
            
            # Provide download link
            with open(zip_path, "rb") as file:
                st.download_button(
                    label="📦 Download ZIP Archive",
                    data=file,
                    file_name=f"{results['pdf_name']}_extracted_content.zip",
                    mime="application/zip"
                )

if __name__ == "__main__":
    main() 