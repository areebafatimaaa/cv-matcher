import csv
import os
import sys

from job import extract_requirements, Requirement
from judge import judge_all
from retrieve import open_collection, retrieve
from score import final_status

COLUMNS = ["requirement", "importance", "my_label"]
RANK = {"missing": 0, "partial": 1, "met": 2}


def prepare(job_path):
    labels_path = os.path.splitext(job_path)[0] + ".labels.csv"
    if os.path.exists(labels_path):
        sys.exit(f"{labels_path} already exists. Not overwriting your labels.")

    with open(job_path, encoding="utf-8") as file:
        requirements = extract_requirements(file.read())

    with open(labels_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for requirement in requirements:
            writer.writerow([requirement.text, requirement.importance, ""])

    print(f"Wrote {len(requirements)} requirements to {labels_path}")


def read_labels(labels_path):
    with open(labels_path, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        row["my_label"] = row["my_label"].strip().lower()
        if row["my_label"] not in RANK:
            sys.exit(f"Label '{row['requirement']}' as met, partial or missing.")

    return rows


def compare(pairs):
    # pairs is a list of (my_label, model_label)
    counts = {"agree": 0, "too generous": 0, "too strict": 0}
    for mine, model in pairs:
        if RANK[model] > RANK[mine]:
            counts["too generous"] += 1
        elif RANK[model] < RANK[mine]:
            counts["too strict"] += 1
        else:
            counts["agree"] += 1
    return counts


def run(labels_path):
    rows = read_labels(labels_path)
    requirements = [
        Requirement(text=row["requirement"], importance=row["importance"])
        for row in rows
    ]
    matches = retrieve(requirements, open_collection())
    pairs = []

    for row, (requirement, chunks), verdict in zip(rows, matches, judge_all(matches)):
        status, unverified = final_status(verdict, chunks)
        pairs.append((row["my_label"], status))
        if status != row["my_label"]:
            print(f"\n{requirement.text}")
            print(f"  you: {row['my_label']}   model: {status}")
            print(f'  quote: "{verdict.quote}"' + (" (unverified)" if unverified else ""))

    print(f"\n{len(pairs)} requirements: {compare(pairs)}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("prepare", "run"):
        sys.exit("Usage: python evaluate.py prepare job.txt | run job.labels.csv")

    if sys.argv[1] == "prepare":
        prepare(sys.argv[2])
    else:
        run(sys.argv[2])
