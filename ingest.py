import json
import re
import sys
from pathlib import Path

import ollama
from pypdf import PdfReader

PDF_PATH = Path("data/curriculum.pdf")
INDEX_PATH = Path("data/index.json")
MODEL = "nomic-embed-text"
HEADER = "AICTE Model Curriculum for UG Degree Course in Computer Science and Engineering (Artificial Intelligence and Data Science (AI&DS))"
CHUNK_WORDS = 250
OVERLAP_WORDS = 50


def main() -> None:
    reader = PdfReader(PDF_PATH)
    records = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
        text = text.replace(HEADER, "").strip()
        words = text.split()
        for start in range(0, len(words), CHUNK_WORDS - OVERLAP_WORDS):
            piece = words[start : start + CHUNK_WORDS]
            if not piece:
                continue
            chunk_text = " ".join(piece)
            try:
                res = ollama.embed(model=MODEL, input=f"search_document: {chunk_text}")
            except ConnectionError:
                print(
                    "Error: Cannot reach Ollama. Make sure Ollama is installed and running (`ollama serve`).",
                    file=sys.stderr,
                )
                raise SystemExit(1)
            except ollama.ResponseError as exc:
                print(f"Error: Ollama embedding error for model '{MODEL}': {exc.error}", file=sys.stderr)
                raise SystemExit(1)
            records.append({"page": page_num, "text": chunk_text, "vector": res["embeddings"][0]})
            if start + CHUNK_WORDS >= len(words):
                break
    INDEX_PATH.write_text(json.dumps(records), encoding="utf-8")
    print(f"Saved {len(records)} chunks to {INDEX_PATH}")


if __name__ == "__main__":
    main()
