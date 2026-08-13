#!/usr/bin/env python3
import zipfile
import os
import xml.dom.minidom as minidom
import re
import sys

docx_path = r"D:\Study\Backup of research\Leveraging Synthetic Mandarin Speech and Empirical Tone Simulation for Data-extended(1).docx"
extract_dir = r"D:\Study\Backup of research\docx_unpacked"

# Create output directory
os.makedirs(extract_dir, exist_ok=True)

# Extract the DOCX
try:
    with zipfile.ZipFile(docx_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    print(f"Extracted to {extract_dir}")
except Exception as e:
    print(f"Error extracting: {e}", file=sys.stderr)
    sys.exit(1)

# Read document.xml
doc_xml_path = os.path.join(extract_dir, "word", "document.xml")
try:
    with open(doc_xml_path, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"Read document.xml ({len(content)} bytes)")

    # Pretty print it
    try:
        dom = minidom.parseString(content)
        pretty = dom.toprettyxml(indent="  ")
        pretty_path = os.path.join(extract_dir, "word", "document_pretty.xml")
        with open(pretty_path, 'w', encoding='utf-8') as f:
            f.write(pretty)
        print(f"Wrote prettified XML to document_pretty.xml")
    except Exception as e:
        print(f"Note: Could not pretty-print XML: {e}")

except Exception as e:
    print(f"Error reading document.xml: {e}", file=sys.stderr)
    sys.exit(1)

print("Success!")
