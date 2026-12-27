import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import ollama
from rank_bm25 import BM25Okapi

INDEX_PATH = Path("data/index.json")
EMBED_MODEL = "nomic-embed-text"
DEFAULT_MODEL = "qwen-local"
TOP_K = 4
RRF_K = 60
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


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(
    question: str,
    records: list[dict],
    vectors: np.ndarray,
    top_k: int = TOP_K,
    hybrid: bool = True,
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
    vector_order = np.argsort(scores)[::-1]
    if not hybrid:
        top_indices = vector_order[:top_k]
        return [
            {"page": records[i]["page"], "text": records[i]["text"], "score": float(scores[i])}
            for i in top_indices
        ]

    bm25 = BM25Okapi([tokenize(r["text"]) for r in records])
    bm25_scores = bm25.get_scores(tokenize(question))
    bm25_order = np.argsort(bm25_scores)[::-1]

    rrf_scores: dict[int, float] = {}
    for rank, idx in enumerate(vector_order, start=1):
        i = int(idx)
        rrf_scores[i] = rrf_scores.get(i, 0.0) + 1.0 / (RRF_K + rank)
    for rank, idx in enumerate(bm25_order, start=1):
        i = int(idx)
        rrf_scores[i] = rrf_scores.get(i, 0.0) + 1.0 / (RRF_K + rank)

    top_indices = sorted(rrf_scores, key=rrf_scores.get, reverse=True)[:top_k]
    return [
        {"page": records[i]["page"], "text": records[i]["text"], "score": float(rrf_scores[i])}
        for i in top_indices
    ]


def ask(
    question: str,
    model: str = DEFAULT_MODEL,
    index_path: Path = INDEX_PATH,
    hybrid: bool = True,
    top_k: int = TOP_K,
) -> dict:
    records, vectors = load_index(index_path)
    start = time.perf_counter()
    passages = retrieve(question, records, vectors, top_k=top_k, hybrid=hybrid)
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
    parser.add_argument("--vector-only", action="store_true", help="Use vector search only (disable BM25 + RRF).")
    args = parser.parse_args()

    try:
        result = ask(args.question, model=args.model, hybrid=not args.vector_only)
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
