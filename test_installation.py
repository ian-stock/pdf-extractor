#!/usr/bin/env python3
"""
Test script to verify that all dependencies are properly installed.
Run this script to check if your PDF extractor setup is working correctly.
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    try:
        importlib.import_module(module_name)
        print(f"✅ {package_name or module_name}")
        return True
    except ImportError as e:
        print(f"❌ {package_name or module_name}: {e}")
        return False

def main():
    """Test all required dependencies."""
    print("🔍 Testing PDF Extractor Dependencies")
    print("=" * 50)
    
    # List of required modules and their display names
    modules = [
        ("fitz", "PyMuPDF"),
        ("pdfplumber", "pdfplumber"),
        ("tabula", "tabula-py"),
        ("camelot", "camelot-py"),
        ("pandas", "pandas"),
        ("numpy", "numpy"),
        ("PIL", "Pillow"),
        ("cv2", "opencv-python"),
        ("matplotlib", "matplotlib"),
        ("streamlit", "streamlit"),
        ("plotly", "plotly"),
    ]
    
    print("\n📦 Testing Python packages:")
    print("-" * 30)
    
    failed_imports = []
    for module, name in modules:
        if not test_import(module, name):
            failed_imports.append(name)
    
    # Test Java installation (required for tabula-py)
    print("\n☕ Testing Java installation:")
    print("-" * 30)
    
    import subprocess
    try:
        result = subprocess.run(['java', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Java is installed")
            # Extract version from stderr
            version_line = result.stderr.split('\n')[0]
            print(f"   Version: {version_line}")
        else:
            print("❌ Java is not working properly")
            failed_imports.append("Java")
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Java is not installed or not in PATH")
        failed_imports.append("Java")
    
    # Test PDF extractor class
    print("\n🔧 Testing PDF Extractor class:")
    print("-" * 30)
    
    try:
        from pdf_extractor import PDFExtractor
        print("✅ PDFExtractor class imported successfully")
        
        # Test creating an instance
        extractor = PDFExtractor("test_output")
        print("✅ PDFExtractor instance created successfully")
        
    except Exception as e:
        print(f"❌ PDFExtractor: {e}")
        failed_imports.append("PDFExtractor")
    
    # Summary
    print("\n📊 Test Summary:")
    print("=" * 50)
    
    if failed_imports:
        print(f"❌ {len(failed_imports)} issues found:")
        for issue in failed_imports:
            print(f"   - {issue}")
        
        print("\n🔧 To fix these issues:")
        if "Java" in failed_imports:
            print("   - Install Java: https://www.oracle.com/java/technologies/downloads/")
        if any(pkg in failed_imports for pkg in ["PyMuPDF", "pdfplumber", "tabula-py", "camelot-py", "pandas", "numpy", "Pillow", "opencv-python", "matplotlib", "streamlit", "plotly"]):
            print("   - Run: pip install -r requirements.txt")
        if "PDFExtractor" in failed_imports:
            print("   - Check that pdf_extractor.py is in the current directory")
    else:
        print("✅ All tests passed! Your PDF extractor is ready to use.")
        print("\n🚀 You can now:")
        print("   - Run: python pdf_extractor.py your_file.pdf")
        print("   - Run: streamlit run streamlit_app.py")
        print("   - Run: python example.py")

if __name__ == "__main__":
    main() 