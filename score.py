import sys

from job import extract_requirements
from judge import judge_all
from retrieve import open_collection, retrieve

POINTS = {"met": 1, "partial": 0.5, "missing": 0}
WEIGHTS = {"must_have": 2, "nice_to_have": 1}

# Characters that often differ between the PDF and the model's copy of it
SAME_CHARACTERS = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"})


def normalise(text):
    text = text.translate(SAME_CHARACTERS).lower()
    return "".join(text.split())  # remove all spaces


def is_verified(quote, chunks):
    wanted = normalise(quote)
    if not wanted:
        return False
    for chunk in chunks:
        if wanted in normalise(chunk["text"]) or wanted in normalise(chunk["entry"]):
            return True
    return False


def final_status(verdict, chunks):
    # A quote we cannot find in the CV earns nothing
    if verdict.status != "missing" and not is_verified(verdict.quote, chunks):
        return "missing", True
    return verdict.status, False


def calculate_score(results):
    # results is a list of (importance, status) pairs
    earned = 0
    possible = 0
    for importance, status in results:
        earned += POINTS[status] * WEIGHTS[importance]
        possible += WEIGHTS[importance]
    return 100 * earned / possible


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python score.py path/to/job.txt")

    with open(sys.argv[1], encoding="utf-8") as file:
        job_text = file.read()

    if not job_text.strip():
        sys.exit("The job file is empty.")

    collection = open_collection()
    matches = retrieve(extract_requirements(job_text), collection)
    results = []

    for (requirement, chunks), verdict in zip(matches, judge_all(matches)):
        status, unverified = final_status(verdict, chunks)
        results.append((requirement.importance, status))

        print(f"\n[{requirement.importance}] {requirement.text}")
        if unverified:
            print(f'  MISSING (unverified quote: "{verdict.quote}")')
            continue
        label = " (listed by candidate)" if verdict.evidence == "listed" else ""
        print(f"  {status.upper()}{label}")
        if verdict.quote:
            print(f'  "{verdict.quote}"')

    print(f"\nScore: {calculate_score(results):.0f}/100")
