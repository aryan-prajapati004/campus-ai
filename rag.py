import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import ollama

INDEX_PATH = Path("data/index.json")
EMBED_MODEL = "nomic-embed-text"
DEFAULT_MODEL = "qwen-local"
TOP_K = 4
NOT_FOUND = "Not found in the provided document."
SYSTEM_PROMPT = (
    "Answer the question using only the provided excerpts, in at most 3 sentences. "
    "Include a [Page N] citation after every factual sentence. "
    f'If the answer is not in the excerpts, reply exactly: "{NOT_FOUND}"'
)


def load_index(path: Path = INDEX_PATH) -> tuple[list[dict], np.ndarray]:
    if not path.exists():
        raise FileNotFoundError(
            f"Index not found at {path}. Run `uv run python ingest.py` first."
        )
    records = json.loads(path.read_text(encoding="utf-8"))
    if not records:
        raise ValueError(f"Index at {path} is empty. Run `uv run python ingest.py` again.")
    vectors = np.array([r["vector"] for r in records], dtype=np.float32)
    return records, vectors


def retrieve(
    question: str,
    records: list[dict],
    vectors: np.ndarray,
    top_k: int = TOP_K,
) -> list[dict]:
    try:
        res = ollama.embed(model=EMBED_MODEL, input=f"search_query: {question}")
    except ConnectionError as exc:
        raise RuntimeError(
            "Cannot reach Ollama. Make sure Ollama is installed and running (`ollama serve`)."
        ) from exc
    except ollama.ResponseError as exc:
        raise RuntimeError(
            f"Ollama embedding error for model '{EMBED_MODEL}': {exc.error}"
        ) from exc

    query = np.array(res["embeddings"][0], dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1) * np.linalg.norm(query)
    scores = np.divide(
        vectors @ query, norms, out=np.zeros(len(vectors), dtype=np.float32), where=norms > 0
    )
    top_indices = np.argsort(scores)[::-1][:top_k]
    return [
        {"page": records[i]["page"], "text": records[i]["text"], "score": float(scores[i])}
        for i in top_indices
    ]


def ask(
    question: str,
    model: str = DEFAULT_MODEL,
    index_path: Path = INDEX_PATH,
) -> dict:
    records, vectors = load_index(index_path)
    start = time.perf_counter()
    passages = retrieve(question, records, vectors)
    context = "\n\n".join(f"[Page {p['page']}]\n{p['text']}" for p in passages)

    try:
        res = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question} /no_think"},
            ],
            think=False if "qwen" in model.lower() else None,
            options={"temperature": 0, "num_ctx": 4096},
        )
    except ConnectionError as exc:
        raise RuntimeError(
            "Cannot reach Ollama. Make sure Ollama is installed and running (`ollama serve`)."
        ) from exc
    except ollama.ResponseError as exc:
        raise RuntimeError(
            f"Ollama chat error for model '{model}': {exc.error}"
        ) from exc

    elapsed = time.perf_counter() - start
    content = res["message"]["content"]
    if "</think>" in content:
        content = content.rsplit("</think>", 1)[1]
    return {
        "answer": content.strip(),
        "passages": passages,
        "response_time": elapsed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask a question over data/index.json.")
    parser.add_argument("question", help="Question to ask about the curriculum PDF.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Ollama chat model (default: {DEFAULT_MODEL}).")
    args = parser.parse_args()

    try:
        result = ask(args.question, model=args.model)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    print(result["answer"])
    print(f"\nResponse time: {result['response_time']:.2f}s")
    print("\nPassages:")
    for p in result["passages"]:
        print(f"- [Page {p['page']}] (score={p['score']:.4f}): {p['text']}")


if __name__ == "__main__":
    main()
