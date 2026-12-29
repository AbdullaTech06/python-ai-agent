from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag import search


def main():
    query = "What are the benefits of maternity leave?"
    print(f"User query: {query}")
    for result in search(query, top_k=3):
        print(f"{result['score']:.2f} - {result['source']} #{result['chunk_id']}")
        print(result["text"])


if __name__ == "__main__":
    main()
