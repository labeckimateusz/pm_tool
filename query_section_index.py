import argparse
from pathlib import Path

from section_index import SectionRouter, open_section


def _resolve_path(base: Path, path_str: str) -> Path:
    path = Path(path_str).expanduser()
    if path.is_absolute():
        return path
    return (base / path).resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description="Query section metadata index.")
    parser.add_argument("--query", required=True, help="Question to route.")
    parser.add_argument("--index", default="data/section_index.jsonl", help="Index JSONL path.")
    parser.add_argument("--docs-root", default="ingest_temp/docs", help="Docs root for open_section.")
    parser.add_argument("--top-k", type=int, default=3, help="Number of sections to return.")
    parser.add_argument("--mode", default="", help="Filter by mode (user/it).")
    parser.add_argument("--min-score", type=float, default=2.5, help="Minimum score for confidence.")
    parser.add_argument("--open", action="store_true", help="Print section content.")
    parser.add_argument("--max-chars", type=int, default=800, help="Max chars for section preview.")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent
    index_path = _resolve_path(project_root, args.index)
    docs_root = _resolve_path(project_root, args.docs_root)
    router = SectionRouter(
        docs_root=docs_root,
        index_path=index_path,
        min_score=args.min_score,
        max_sections=args.top_k,
        max_chars=args.max_chars,
    )

    if not router.is_ready():
        print(f"No index entries found at {index_path}")
        return 1

    filters = {"mode": args.mode} if args.mode else None
    hits, needs_fallback = router.route(args.query, filters=filters, top_k=args.top_k)
    if needs_fallback:
        print("Warning: low confidence routing (consider vector fallback).")

    for idx, hit in enumerate(hits, start=1):
        print(f"[{idx}] {hit.doc_id} :: {hit.heading} (score={hit.score:.2f})")
        if hit.reasons:
            print(f"    reasons: {hit.reasons}")
        if args.open:
            section = open_section(docs_root, hit.doc_id, hit.section_id, max_chars=args.max_chars)
            if section:
                print("---")
                print(section["content"])
                print("---")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
