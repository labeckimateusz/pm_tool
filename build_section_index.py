import argparse
from pathlib import Path

from section_index import build_index_for_paths, iter_doc_paths, write_index_duckdb, write_index_jsonl


def _parse_extensions(raw: str) -> list[str]:
    return [ext.strip() for ext in raw.split(",") if ext.strip()]


def _resolve_path(base: Path, path_str: str) -> Path:
    path = Path(path_str).expanduser()
    if path.is_absolute():
        return path
    return (base / path).resolve()


def main() -> int:
    parser = argparse.ArgumentParser(description="Build section-level metadata index.")
    parser.add_argument("--docs-root", default="ingest_temp/docs", help="Root directory with markdown docs.")
    parser.add_argument("--output", default="data/section_index.jsonl", help="Output JSONL path.")
    parser.add_argument("--duckdb", default="", help="Optional DuckDB output path.")
    parser.add_argument("--extensions", default=".md", help="Comma-separated list of extensions.")
    parser.add_argument("--include", action="append", default=[], help="Extra files to include.")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent
    docs_root = _resolve_path(project_root, args.docs_root)
    output_path = _resolve_path(project_root, args.output)
    extensions = _parse_extensions(args.extensions)

    paths = list(iter_doc_paths(docs_root, extensions))
    for extra in args.include:
        path = _resolve_path(project_root, extra)
        if path.exists() and path.is_file():
            paths.append(path)

    entries = build_index_for_paths(paths, docs_root)
    write_index_jsonl(entries, output_path)
    print(f"Wrote {len(entries)} sections to {output_path}")

    if args.duckdb:
        duckdb_path = _resolve_path(project_root, args.duckdb)
        write_index_duckdb(entries, duckdb_path)
        print(f"Wrote DuckDB index to {duckdb_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
