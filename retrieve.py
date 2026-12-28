import sys

import chromadb
from chromadb.config import Settings

from job import extract_requirements
from store import DB_PATH

TOP_K = 5  # how many chunks to fetch for each requirement


def open_collection(db_path=DB_PATH):
    client = chromadb.PersistentClient(
        path=db_path, settings=Settings(anonymized_telemetry=False)
    )
    try:
        return client.get_collection("cv_chunks")
    except chromadb.errors.NotFoundError:
        sys.exit("No stored CV found. Run store.py first.")


def retrieve(requirements, collection, k=TOP_K):
    result = collection.query(
        query_texts=[requirement.text for requirement in requirements], n_results=k
    )

    matches = []
    for number, requirement in enumerate(requirements):
        chunks = []
        for metadata, distance in zip(
            result["metadatas"][number],
            result["distances"][number],
        ):
            chunks.append({"distance": distance, **metadata})
        matches.append((requirement, chunks))

    return matches


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python retrieve.py path/to/job.txt")

    with open(sys.argv[1], encoding="utf-8") as file:
        job_text = file.read()

    if not job_text.strip():
        sys.exit("The job file is empty.")

    collection = open_collection()  # check this before paying for an LLM call

    for requirement, chunks in retrieve(extract_requirements(job_text), collection):
        print(f"\n[{requirement.importance}] {requirement.text}")
        for chunk in chunks:
            print(f"  {chunk['distance']:.3f} ({chunk['section']}) {chunk['text']}")
