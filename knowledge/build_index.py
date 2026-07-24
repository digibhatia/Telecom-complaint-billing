"""
Build the ChromaDB vector store for Module 2's billing dispute assistant.
Run once (and again if knowledge/billing_policy.txt changes):
    python knowledge/build_index.py
"""

import os
import chromadb

KNOWLEDGE_DIR = os.path.dirname(__file__)
STORE_PATH = os.path.join(os.path.dirname(KNOWLEDGE_DIR), "vector_store", "chroma")


def chunk(text, chunk_size=150):
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)] or [text]


def build_index():
    client = chromadb.PersistentClient(path=STORE_PATH)
    collection = client.get_or_create_collection("billing_policy")

    path = os.path.join(KNOWLEDGE_DIR, "billing_policy.txt")
    with open(path, "r") as f:
        text = f.read()
    chunks = chunk(text)
    collection.add(documents=chunks, ids=[f"billing_policy_{i}" for i in range(len(chunks))])
    print(f"Indexed {len(chunks)} chunk(s) into 'billing_policy' at {STORE_PATH}")


if __name__ == "__main__":
    build_index()
