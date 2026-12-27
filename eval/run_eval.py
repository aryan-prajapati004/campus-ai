import argparse
import csv
import json
import resource
import sys
from pathlib import Path

import ollama

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import rag

QUESTIONS_PATH = ROOT / "eval" / "questions.json"
VECTOR_RESULTS_PATH = ROOT / "eval" / "results_vector.csv"
HYBRID_RESULTS_PATH = ROOT / "eval" / "results_hybrid.csv"
FIELDNAMES = [
    "id",
    "level",
    "question",
    "expected_answer",
    "expected_page",
    "model_answer",
    "retrieved_pages",
    "response_time",
    "score",
    "made_up",
]


def python_peak_bytes() -> int:
    # On Linux, ru_maxrss is reported in KiB.
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024


def ollama_memory_bytes() -> int:
    ps = ollama.ps()
    return sum((m.size or 0) for m in ps.models)


def sample_peak_memory(current: tuple[int, int, int]) -> tuple[int, int, int]:
    py_peak = max(current[0], python_peak_bytes())
    ol_bytes = ollama_memory_bytes()
    ol_peak = max(current[1], ol_bytes)
    total_peak = max(current[2], py_peak + ol_bytes)
    return py_peak, ol_peak, total_peak


def to_mib(num_bytes: int) -> float:
    return num_bytes / (1024 * 1024)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate rag.py on eval/questions.json.")
    parser.add_argument("--vector-only", action="store_true", help="Run vector-only baseline and write results_vector.csv.")
    parser.add_argument("--model", default=rag.DEFAULT_MODEL, help=f"Ollama chat model (default: {rag.DEFAULT_MODEL}).")
    parser.add_argument("--top-k", type=int, default=rag.TOP_K, help=f"Passages to retrieve (default: {rag.TOP_K}).")
    parser.add_argument("--output", type=Path, help="Optional output CSV path.")
    args = parser.parse_args()

    hybrid = not args.vector_only
    results_path = args.output or (HYBRID_RESULTS_PATH if hybrid else VECTOR_RESULTS_PATH)

    if not QUESTIONS_PATH.exists():
        print(f"Error: Questions file not found at {QUESTIONS_PATH}.", file=sys.stderr)
        raise SystemExit(1)

    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    if not questions:
        print(f"Error: {QUESTIONS_PATH} contains no questions.", file=sys.stderr)
        raise SystemExit(1)

    try:
        # Warm up both embedding and chat models before timing any question.
        rag.ask(questions[0]["question"], model=args.model, hybrid=hybrid, top_k=args.top_k)
        peaks = sample_peak_memory((0, 0, 0))

        rows = []
        times = []
        for q in questions:
            result = rag.ask(q["question"], model=args.model, hybrid=hybrid, top_k=args.top_k)
            peaks = sample_peak_memory(peaks)
            times.append(result["response_time"])
            pages = ", ".join(str(p["page"]) for p in result["passages"])
            expected_page = q.get("page")
            rows.append(
                {
                    "id": q.get("id", ""),
                    "level": q.get("level", ""),
                    "question": q["question"],
                    "expected_answer": q.get("answer", ""),
                    "expected_page": "" if expected_page is None else expected_page,
                    "model_answer": result["answer"],
                    "retrieved_pages": pages,
                    "response_time": f"{result['response_time']:.2f}",
                    "score": "",
                    "made_up": "",
                }
            )
    except (FileNotFoundError, ValueError, RuntimeError, ConnectionError, ollama.ResponseError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    results_path.parent.mkdir(parents=True, exist_ok=True)
    with results_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    avg_time = sum(times) / len(times)
    py_peak, ol_peak, total_peak = peaks
    print(f"Wrote {len(rows)} rows to {results_path}")
    print(f"Average response time: {avg_time:.2f}s")
    print(f"Peak memory (Python RSS): {to_mib(py_peak):.1f} MiB")
    print(f"Peak memory (Ollama ps):  {to_mib(ol_peak):.1f} MiB")
    print(f"Peak memory (combined):   {to_mib(total_peak):.1f} MiB")


if __name__ == "__main__":
    main()
