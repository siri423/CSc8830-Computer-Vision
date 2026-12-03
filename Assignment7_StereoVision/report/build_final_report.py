"""Build the LaTeX report and append the original handwritten Part 2 scan.

From this folder: python build_final_report.py
Requires tectonic on PATH and the Python package pypdf.
"""
from pathlib import Path
import subprocess
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent

def main():
    handwritten = ROOT / "Part2_Handwritten.pdf"
    if not handwritten.exists():
        raise FileNotFoundError("Part2_Handwritten.pdf is required for the final report")
    subprocess.run(["tectonic", "Assignment7_Report_Body.tex"], cwd=ROOT, check=True)
    body = PdfReader(ROOT / "Assignment7_Report_Body.pdf")
    scan = PdfReader(handwritten)
    writer = PdfWriter()
    writer.append(body, import_outline=False)
    writer.append(scan, import_outline=False)
    writer.add_outline_item("Report", 0)
    writer.add_outline_item("Part 2: handwritten derivation", len(body.pages))
    writer.add_metadata({"/Title": "Assignment 7: Stereo Vision and Room Measurement", "/Author": "Sirichandana Bikkasani"})
    destination = ROOT / "Assignment7_Report.pdf"
    with destination.open("wb") as stream:
        writer.write(stream)
    print(f"Built {destination.name}: {len(body.pages)} report pages + {len(scan.pages)} handwritten pages")

if __name__ == "__main__":
    main()
