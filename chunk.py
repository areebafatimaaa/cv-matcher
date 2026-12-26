import re
import sys

from extract import extract_text
from redact import KEEP_HEADINGS, confirm, keep_sections, mask

# In these sections there are no bullets, so each line is its own chunk
LINE_SECTIONS = ["SKILLS", "ADDITIONAL INFORMATION"]


def split_into_chunks(text):
    chunks = []
    section = ""
    entry = ""
    current = None  # the chunk that a wrapped line would be joined to
    bullet_indent = 0

    for line in text.splitlines():
        if not line.strip():
            continue

        indent = len(line) - len(line.lstrip())
        left_part = re.split(r" {5,}", line.strip())[0]  # drop the right column
        words = " ".join(left_part.split())

        if " ".join(line.split()).upper() in KEEP_HEADINGS:
            section = words
            entry = ""
            current = None
        elif section.upper() in LINE_SECTIONS:
            if words.startswith("(") and current:
                current["text"] += " " + words
            else:
                current = {"section": section, "entry": entry, "text": words}
                chunks.append(current)
        elif words.startswith("•"):
            bullet_indent = indent
            current = {"section": section, "entry": entry, "text": words.lstrip("• ")}
            chunks.append(current)
        elif current and indent > bullet_indent:
            current["text"] += " " + words
        else:
            entry = words
            current = None

    return chunks


def get_chunks(pdf_path):
    redacted = mask(keep_sections(extract_text(pdf_path)))

    if not redacted:
        sys.exit("No known section headings found.")

    if not confirm(redacted):
        sys.exit("Stopped. Nothing was stored or sent.")

    return split_into_chunks(redacted)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python chunk.py path/to/cv.pdf")

    for chunk in get_chunks(sys.argv[1]):
        print(chunk)
