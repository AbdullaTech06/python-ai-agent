import json
import tempfile
import math
import os

import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() #by default looks for .env file

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL       = os.getenv("EMBED_MODEL")
KB_FOLDER         = os.getenv("KB_FOLDER")
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")


#Get the embedding of a text from Embedding model
def get_embedding(text):
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding

#Get the cosine similarity between two vectors
def cosine_similarity(A, B):
    dot_prod = numpy.dot(A, B)
    norm_a = numpy.linalg.norm(A)
    norm_b = numpy.linalg.norm(B)
    return dot_prod / (norm_a * norm_b)

#Load the documents
def load_documents(folder=KB_FOLDER):
    documents = []
    
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            documents.append(
                {
                    "source": filename,
                    "text":f.read(),
                }
            )
        
    return documents

#Add embeddings in the chunks
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
    
    return chunks
    
# Takes one file and create multiple chunks from it. One Section = One Chunk
def chunk_document(document):
    chunks = []

    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append(
                {
                    "source": document["source"],
                    "chunk_id": chunk_id,
                    "text": part,
                }
            )
            chunk_id += 1
    
    return chunks

#loads the knowledge base and create chunks from each document
def create_chunks():
    documents = load_documents()
    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks


def save_vector_store(chunks):
    # Replace the cache only after the full file has been written.
    folder = os.path.dirname(os.path.abspath(VECTOR_STORE_FILE))
    with tempfile.NamedTemporaryFile(dir=folder, delete=False, mode="w", encoding="utf-8") as f:
        try:
            json.dump(chunks, f)
            f.close()
            os.replace(f.name, VECTOR_STORE_FILE)
        finally:
            if os.path.exists(f.name):
                os.unlink(f.name)


def valid_vector(vector, dimension):
    if not isinstance(vector, list) or not vector:
        return False
    if dimension is not None and len(vector) != dimension:
        return False
    try:
        return (all(type(v) in (int, float) and math.isfinite(v) for v in vector)
                and 0 < math.hypot(*vector) < math.inf)
    except OverflowError:
        return False


def load_chunks(dimension=None):
    try:
        with open(VECTOR_STORE_FILE, encoding="utf-8") as f:
            cached = json.load(f)
    except (FileNotFoundError, ValueError, RecursionError):
        cached = []

    if not isinstance(cached, list):
        cached = []
    vectors = {
        item["text"]: item["vector"]
        for item in cached
        if isinstance(item, dict) and isinstance(item.get("text"), str)
        and item.get("embedding_model") == EMBED_MODEL
        and valid_vector(item.get("vector"), dimension)
    }
    chunks = create_chunks()
    for chunk in chunks:
        text = chunk["text"]
        if text not in vectors:
            vectors[text] = get_embedding(text)
        chunk["vector"] = vectors[text]
        chunk["embedding_model"] = EMBED_MODEL

    if chunks != cached:
        save_vector_store(chunks)
    return chunks


#Search method to search the top_k chunks for a user_query
def search(query, top_k=3):
    query_vector = get_embedding(query)
    chunks = load_chunks(len(query_vector))

    results = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append(
            {
                "score" : float(score),
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "size": len(chunk["text"])
            }
        )

    results.sort(key=lambda rec: rec["score"], reverse=True)
    return results[:top_k]