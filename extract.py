import sys

from pypdf import PdfReader


def extract_text(pdf_path):
    reader = PdfReader(pdf_path)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text(extraction_mode='layout'))
    return "\n".join(pages)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python extract.py path/to/cv.pdf")

    text = extract_text(sys.argv[1])

    if not text.strip():
        sys.exit("No text found. This may be a scanned CV, which is not supported.")

    print(text)
