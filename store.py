import sys

import chromadb
from chromadb.config import Settings

from chunk import get_chunks

DB_PATH = "data/chroma"


def store_chunks(chunks, db_path=DB_PATH):
    client = chromadb.PersistentClient(
        path=db_path, settings=Settings(anonymized_telemetry=False)
    )

    # Start fresh, so bullets from an older version of the CV do not stay behind
    client.get_or_create_collection("cv_chunks")
    client.delete_collection("cv_chunks")
    collection = client.create_collection("cv_chunks")

    ids = []
    documents = []
    metadatas = []
    for number, chunk in enumerate(chunks):
        ids.append(f"chunk-{number}")
        # Search on title + bullet, but keep the bullet by itself for quoting later
        if chunk["entry"]:
            documents.append(f"{chunk['entry']}: {chunk['text']}")
        else:
            documents.append(chunk["text"])
        metadatas.append(chunk)

    # ChromaDB embeds the documents here, using its default local model
    collection.add(ids=ids, documents=documents, metadatas=metadatas)
    return collection


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python store.py path/to/cv.pdf")

    chunks = get_chunks(sys.argv[1])

    if not chunks:
        sys.exit("No chunks to store.")

    collection = store_chunks(chunks)
    print(f"Stored {collection.count()} chunks in {DB_PATH}")
