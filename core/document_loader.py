# DOCUMENT LOADER
# Reads PDF, DOCX, and TXT files
# and extracts their text content


import os
from pathlib import Path

# pypdf - For reading PDF files
from pypdf import PdfReader

# python-docx - For reading Word documents
from docx import Document
from docx.table import Table


def load_pdf(file_path):
    """Reads a PDF file and returns the extracted text."""
    try:
        reader = PdfReader(file_path)
        text = ""

        for page_num, page in enumerate(reader.pages, start=1):
            page_text = (page.extract_text() or "").strip()
            if page_text:
                text += f"\n--- Page {page_num} ---\n{page_text}"

    except Exception as e:
        print(f"Error reading PDF: {e}")
        raise ValueError(
            "Could not read this PDF. It may be damaged or password protected."
        )

    if not text:
        raise ValueError(
            "No text found in this PDF. It looks like a scanned or image-only file."
        )
    return text


def table_to_lines(table):
    """Turns a Word table into text, one line per row."""
    lines = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            value = cell.text.strip()
            # Merged cells repeat the same text, so keep it once
            if value and (not cells or cells[-1] != value):
                cells.append(value)
        if cells:
            lines.append(" | ".join(cells))
    return lines


def load_docx(file_path):
    """Reads a Word document, including its tables, in document order."""
    try:
        document = Document(file_path)
        lines = []
        for block in document.iter_inner_content():
            if isinstance(block, Table):
                lines.extend(table_to_lines(block))
            elif block.text.strip():
                lines.append(block.text)

        # Headers and footers repeat across sections, so keep each line once
        headers, footers = [], []
        for section in document.sections:
            headers += [p.text for p in section.header.paragraphs if p.text.strip()]
            footers += [p.text for p in section.footer.paragraphs if p.text.strip()]
        lines = list(dict.fromkeys(headers)) + lines + list(dict.fromkeys(footers))

    except Exception as e:
        print(f"Error reading DOCX file: {e}")
        raise ValueError("Could not read this Word file. It may be damaged.")

    return "\n".join(lines)


def load_txt(file_path):
    """Reads a plain text file saved as UTF-8, UTF-16 or Windows-1252."""
    with open(file_path, 'rb') as file:
        data = file.read()

    if data.startswith((b'\xff\xfe', b'\xfe\xff')):
        encodings = ['utf-16']
    else:
        encodings = ['utf-8-sig', 'cp1252']

    for encoding in encodings:
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError("Could not read this text file. Please save it as UTF-8.")


def load_document(file_path):
    """
    MAIN FUNCTION - Automatically detects whether the file is
    a PDF, DOCX, or TXT file and calls the appropriate function
    to extract text.

    Real-life example:
    Just like a receptionist identifies the type of form
    and sends it to the correct department, this function
    identifies the file type and processes it accordingly.
    """

    # Get the file extension (.pdf, .docx, .txt)
    file_extension = Path(file_path).suffix.lower()

    print(f"\nLoading file: {file_path}")
    print(f"File type: {file_extension}")

    # Call the appropriate function based on the file extension
    if file_extension == '.pdf':
        return load_pdf(file_path)

    elif file_extension == '.docx':
        return load_docx(file_path)

    elif file_extension == '.txt':
        return load_txt(file_path)

    else:
        print(f"Sorry! This file type is not supported: {file_extension}")
        print("Supported types: PDF, DOCX, TXT")
        return None



# FOR TESTING
# This code runs only when the file
# is executed directly


if __name__ == "__main__":
    print("Running Document Loader Test...")
    print("=" * 40)

    # Create a test text file
    test_file = "test_document.txt"

    # Create sample content
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write("This is a test document.\n")
        f.write("Created for the DocuMind project.\n")
        f.write("We will ask questions about this text using AI.\n")

    # Load the document
    result = load_document(test_file)

    if result:
        print("\n--- Extracted Text ---")
        print(result)
        print("\nTest SUCCESSFUL! The Document Loader is working correctly!")
    else:
        print("Test FAILED - Something went wrong")

    # Delete the test file
    os.remove(test_file)