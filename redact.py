import re
import sys

from extract import extract_text

KEEP_HEADINGS = [
    "EDUCATION",
    "EXPERIENCE",
    "PROJECTS",
    "SKILLS",
    "ADDITIONAL INFORMATION",
    "LEADERSHIP EXPERIENCE/OTHER ACTIVITIES",
    "LEADERSHIP EXPERIENCE / OTHER ACTIVITIES",
]

DROP_HEADINGS = [
    "SUMMARY",
    "PROFILE",
    "OBJECTIVE",
    "REFERENCES",
]

EMAIL = r"[\w.+-]+@[\w-]+\.[\w.-]+"
LINK = r"(?:https?://|www\.)\S+|(?:github|linkedin)\.com/\S+"
# Either "+" and a country code, or an 8-digit Hong Kong number that is not two years
PHONE = r"\+\d[\d ()-]{6,}\d|(?<![\w.])(?!20\d\d[ -]?20\d\d)[235679]\d{3}[ -]?\d{4}(?!\w|\.\d)"


def keep_sections(text):
    kept_lines = []
    keeping = False

    for line in text.splitlines():
        heading = " ".join(line.split()).upper()

        if heading in KEEP_HEADINGS:
            keeping = True
        elif heading in DROP_HEADINGS:
            keeping = False

        if keeping:
            kept_lines.append(line)

    return "\n".join(kept_lines)


def mask(text):
    text = re.sub(EMAIL, "[EMAIL]", text)
    text = re.sub(LINK, "[LINK]", text, flags=re.IGNORECASE)
    text = re.sub(PHONE, "[PHONE]", text)
    return text


def confirm(text):
    print(text)
    answer = input("\nUse this text? (y/n): ")
    return answer.strip().lower() == "y"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python redact.py path/to/cv.pdf")

    result = mask(keep_sections(extract_text(sys.argv[1])))

    if not result:
        sys.exit("No known section headings found.")

    if not confirm(result):
        sys.exit("Stopped. Nothing was stored or sent.")

    print("Confirmed.")
