from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


_STOPWORDS = {
    "the", "and", "or", "for", "with", "from", "that", "this", "these", "those",
    "about", "into", "over", "under", "after", "before", "when", "then", "than",
    "how", "what", "which", "why", "where", "who", "can", "could", "should",
    "jak", "jaki", "jakie", "jakies", "cos", "czy", "oraz", "dla", "jest", "sa",
    "sie", "ten", "taka", "takie", "tam", "tu", "tutaj", "pod", "nad", "aby",
    "nie", "tak", "tez", "po", "przez", "z", "na", "w",
}

_PROBLEM_TYPE_KEYWORDS = {
    "routing": "routing",
    "route": "routing",
    "vrp": "routing",
    "tsp": "routing",
    "graph": "graph",
    "graphs": "graph",
    "knapsack": "knapsack",
    "matching": "matching",
    "clustering": "clustering",
    "scheduling": "scheduling",
    "optimization": "optimization",
    "optimisation": "optimization",
    "linear": "linear_programming",
    "integer": "integer_programming",
    "lp": "linear_programming",
    "dp": "dynamic_programming",
    "dynamic": "dynamic_programming",
    "heuristic": "heuristic",
    "metaheuristic": "heuristic",
}

_CONSTRAINT_KEYWORDS = {
    "metric", "integer", "sparse", "noise", "capacity", "deadline", "window",
    "time", "weights", "weight", "distance", "precedence", "balance",
}

_TOKEN_EXPANSIONS = {
    "algorytm": ["algorithm", "algorithms"],
    "metoda": ["method", "methods"],
    "zlozonosc": ["complexity"],
    "ograniczenia": ["constraints"],
    "wymagania": ["prerequisites"],
    "przyklady": ["examples"],
    "dowod": ["proof"],
}


@dataclass(frozen=True)
class Section:
    doc_id: str
    section_id: str
    heading: str
    level: int
    content: str
    line_start: int
    line_end: int


@dataclass(frozen=True)
class SectionIndexEntry:
    doc_id: str
    section_id: str
    heading: str
    summary: str
    tags: List[str]
    problem_types: List[str]
    assumptions: List[str]
    constraints: List[str]
    complexity: str
    prerequisites: List[str]
    keywords: List[str]
    links: Dict[str, str]
    mode: str


@dataclass(frozen=True)
class SectionHit:
    doc_id: str
    section_id: str
    heading: str
    summary: str
    score: float
    reasons: List[str]


def _strip_diacritics(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return normalized.encode("ascii", "ignore").decode("ascii")


def _normalize_text(text: str) -> str:
    return _strip_diacritics(text).lower()


def _tokenize(text: str) -> List[str]:
    normalized = _normalize_text(text)
    tokens = re.findall(r"[a-z0-9]+", normalized)
    tokens = [t for t in tokens if len(t) > 2 and t not in _STOPWORDS]
    expanded: List[str] = []
    for token in tokens:
        expanded.append(token)
        expanded.extend(_TOKEN_EXPANSIONS.get(token, []))
    return expanded


def _slugify(text: str) -> str:
    normalized = _normalize_text(text)
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    return slug or "section"


def infer_doc_mode(doc_id: str) -> str:
    doc_id = doc_id.lower()
    if "04-user-guides" in doc_id:
        return "user"
    if any(token in doc_id for token in [
        "02-specifications",
        "05-analysis",
        "03-guides",
        "architecture",
        "algorithms",
        "feat-",
    ]):
        return "it"
    return "both"


def split_markdown_sections(text: str, doc_id: str) -> List[Section]:
    lines = text.splitlines()
    sections: List[Section] = []
    current_heading = ""
    current_level = 0
    current_lines: List[str] = []
    current_start = 1
    section_index = 0

    def flush(end_line: int) -> None:
        nonlocal section_index, current_heading, current_level, current_lines, current_start
        if not current_lines:
            return
        heading = current_heading or "Introduction"
        level = current_level or 1
        section_index += 1
        slug = _slugify(heading)
        section_id = f"{doc_id}::{section_index:04d}-{slug}"
        content = "\n".join(current_lines).rstrip()
        sections.append(
            Section(
                doc_id=doc_id,
                section_id=section_id,
                heading=heading,
                level=level,
                content=content,
                line_start=current_start,
                line_end=end_line,
            )
        )
        current_lines = []

    for idx, line in enumerate(lines, start=1):
        match = re.match(r"^(#{1,6})\s+(.*)", line)
        if match:
            flush(idx - 1)
            current_heading = match.group(2).strip()
            current_level = len(match.group(1))
            current_lines = [line]
            current_start = idx
            continue

        if not current_lines and not current_heading:
            current_heading = "Introduction"
            current_level = 1
            current_start = idx
        current_lines.append(line)

    flush(len(lines))
    return sections


def _first_paragraph(lines: List[str]) -> str:
    buffer: List[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if buffer:
                break
            continue
        if stripped.startswith("#"):
            continue
        buffer.append(stripped)
    paragraph = " ".join(buffer).strip()
    if not paragraph:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", paragraph)
    summary = " ".join(sentences[:2]).strip()
    return summary[:280]


def _extract_inline_list(lines: List[str], labels: Iterable[str]) -> List[str]:
    items: List[str] = []
    normalized_labels = [_normalize_text(label) for label in labels]
    for line in lines:
        normalized = _normalize_text(line)
        for label in normalized_labels:
            prefix = f"{label}:"
            if normalized.startswith(prefix):
                raw = line.split(":", 1)[1]
                for part in re.split(r"[,;]", raw):
                    item = part.strip(" -\t")
                    if item:
                        items.append(item)
    return _dedupe(items)


def _extract_bullets_under_heading(lines: List[str], labels: Iterable[str]) -> List[str]:
    items: List[str] = []
    capture = False
    normalized_labels = [_normalize_text(label) for label in labels]
    for line in lines:
        heading_match = re.match(r"^#{2,6}\s+(.*)", line)
        if heading_match:
            heading = _normalize_text(heading_match.group(1))
            capture = any(label in heading for label in normalized_labels)
            continue
        if not capture:
            continue
        if line.strip().startswith("#"):
            break
        bullet_match = re.match(r"^\s*[-*+]\s+(.*)", line)
        if bullet_match:
            items.append(bullet_match.group(1).strip())
        elif line.strip():
            items.append(line.strip())
    return _dedupe(items)


def _extract_complexity(lines: List[str]) -> str:
    for line in lines:
        match = re.search(r"O\([^)]+\)", line)
        if match:
            return match.group(0)
        normalized = _normalize_text(line)
        if "complexity" in normalized or "zlozonosc" in normalized:
            return line.strip()
    return ""


def _extract_problem_types(tokens: List[str]) -> List[str]:
    types = {_PROBLEM_TYPE_KEYWORDS[token] for token in tokens if token in _PROBLEM_TYPE_KEYWORDS}
    return sorted(types)


def _extract_constraints(tokens: List[str], lines: List[str]) -> List[str]:
    constraints = {token for token in tokens if token in _CONSTRAINT_KEYWORDS}
    constraints.update(_extract_inline_list(lines, ["constraints", "ograniczenia"]))
    constraints.update(_extract_bullets_under_heading(lines, ["constraints", "ograniczenia"]))
    return sorted(constraints)


def _dedupe(items: Iterable[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for item in items:
        cleaned = item.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


def build_section_index_entry(section: Section, mode: Optional[str] = None) -> SectionIndexEntry:
    lines = section.content.splitlines()
    summary = _first_paragraph(lines) or section.heading
    tags = _extract_inline_list(lines, ["tags", "tagi", "keywords", "slowa kluczowe"])
    assumptions = _extract_inline_list(lines, ["assumptions", "zalozenia"])
    assumptions += _extract_bullets_under_heading(lines, ["assumptions", "zalozenia"])
    prerequisites = _extract_inline_list(lines, ["prerequisites", "wymagania"])
    prerequisites += _extract_bullets_under_heading(lines, ["prerequisites", "wymagania"])
    complexity = _extract_complexity(lines)

    heading_tokens = _tokenize(section.heading)
    summary_tokens = _tokenize(summary)
    content_tokens = _tokenize(section.content)
    tokens = heading_tokens + summary_tokens + content_tokens

    problem_types = _extract_problem_types(tokens)
    constraints = _extract_constraints(tokens, lines)

    keyword_counts = Counter(t for t in tokens if t not in _STOPWORDS)
    keywords = [token for token, _ in keyword_counts.most_common(12)]

    if not tags:
        tags = sorted(set(problem_types + heading_tokens[:5]))

    links = {
        "path": section.doc_id,
        "anchor": f"#{_slugify(section.heading)}",
    }

    return SectionIndexEntry(
        doc_id=section.doc_id,
        section_id=section.section_id,
        heading=section.heading,
        summary=summary,
        tags=tags,
        problem_types=problem_types,
        assumptions=_dedupe(assumptions),
        constraints=constraints,
        complexity=complexity,
        prerequisites=_dedupe(prerequisites),
        keywords=keywords,
        links=links,
        mode=mode or infer_doc_mode(section.doc_id),
    )


def build_index_for_paths(paths: Iterable[Path], docs_root: Path) -> List[SectionIndexEntry]:
    entries: List[SectionIndexEntry] = []
    for path in sorted(paths):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if not text.strip():
            continue
        doc_id = _rel_doc_id(path, docs_root)
        sections = split_markdown_sections(text, doc_id)
        for section in sections:
            entries.append(build_section_index_entry(section))
    return entries


def iter_doc_paths(root: Path, extensions: Iterable[str]) -> Iterable[Path]:
    allowed = {ext if ext.startswith(".") else f".{ext}" for ext in extensions}
    for path in root.rglob("*"):
        if path.is_dir():
            continue
        if path.suffix.lower() not in allowed:
            continue
        yield path


def write_index_jsonl(entries: Iterable[SectionIndexEntry], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for entry in entries:
            payload = entry.__dict__.copy()
            handle.write(json.dumps(payload, ensure_ascii=True) + "\n")


def write_index_duckdb(entries: Iterable[SectionIndexEntry], db_path: Path) -> None:
    try:
        import duckdb
    except ImportError as exc:
        raise RuntimeError("duckdb is not installed") from exc
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS section_index (
            doc_id TEXT,
            section_id TEXT,
            heading TEXT,
            summary TEXT,
            tags_json TEXT,
            problem_types_json TEXT,
            assumptions_json TEXT,
            constraints_json TEXT,
            complexity TEXT,
            prerequisites_json TEXT,
            keywords_json TEXT,
            links_json TEXT,
            mode TEXT
        )
        """
    )
    con.execute("DELETE FROM section_index")
    rows = []
    for entry in entries:
        rows.append(
            (
                entry.doc_id,
                entry.section_id,
                entry.heading,
                entry.summary,
                json.dumps(entry.tags, ensure_ascii=True),
                json.dumps(entry.problem_types, ensure_ascii=True),
                json.dumps(entry.assumptions, ensure_ascii=True),
                json.dumps(entry.constraints, ensure_ascii=True),
                entry.complexity,
                json.dumps(entry.prerequisites, ensure_ascii=True),
                json.dumps(entry.keywords, ensure_ascii=True),
                json.dumps(entry.links, ensure_ascii=True),
                entry.mode,
            )
        )
    con.executemany(
        """
        INSERT INTO section_index VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    con.close()


def load_index_jsonl(index_path: Path) -> List[SectionIndexEntry]:
    if not index_path.exists():
        return []
    entries: List[SectionIndexEntry] = []
    with index_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            entries.append(SectionIndexEntry(**data))
    return entries


def load_index_duckdb(db_path: Path) -> List[SectionIndexEntry]:
    try:
        import duckdb
    except ImportError:
        return []
    if not db_path.exists():
        return []
    con = duckdb.connect(str(db_path), read_only=True)
    rows = con.execute("SELECT * FROM section_index").fetchall()
    con.close()
    entries: List[SectionIndexEntry] = []
    for row in rows:
        entries.append(
            SectionIndexEntry(
                doc_id=row[0],
                section_id=row[1],
                heading=row[2],
                summary=row[3],
                tags=json.loads(row[4]),
                problem_types=json.loads(row[5]),
                assumptions=json.loads(row[6]),
                constraints=json.loads(row[7]),
                complexity=row[8],
                prerequisites=json.loads(row[9]),
                keywords=json.loads(row[10]),
                links=json.loads(row[11]),
                mode=row[12],
            )
        )
    return entries


def _rel_doc_id(path: Path, docs_root: Path) -> str:
    try:
        return str(path.relative_to(docs_root))
    except Exception:
        return str(path)


def _build_entry_tokens(entry: SectionIndexEntry) -> Dict[str, List[str]]:
    return {
        "heading": _tokenize(entry.heading),
        "summary": _tokenize(entry.summary),
        "tags": _tokenize(" ".join(entry.tags)),
        "keywords": _tokenize(" ".join(entry.keywords)),
        "problem_types": _tokenize(" ".join(entry.problem_types)),
        "doc_id": _tokenize(entry.doc_id),
        "constraints": _tokenize(" ".join(entry.constraints)),
        "assumptions": _tokenize(" ".join(entry.assumptions)),
        "prerequisites": _tokenize(" ".join(entry.prerequisites)),
    }


def _score_entry(query_tokens: List[str], tokens: Dict[str, List[str]]) -> Tuple[float, List[str]]:
    score = 0.0
    reasons: List[str] = []

    def add_score(field: str, weight: float) -> None:
        nonlocal score
        matches = sorted(set(query_tokens).intersection(tokens.get(field, [])))
        if matches:
            score += weight * len(matches)
            reasons.append(f"{field}={','.join(matches)}")

    add_score("heading", 3.0)
    add_score("tags", 2.0)
    add_score("problem_types", 2.0)
    add_score("keywords", 1.5)
    add_score("summary", 1.0)
    add_score("doc_id", 0.5)
    add_score("constraints", 0.5)
    add_score("assumptions", 0.5)
    add_score("prerequisites", 0.5)

    return score, reasons


def _match_filters(entry: SectionIndexEntry, filters: Optional[Dict[str, str]]) -> bool:
    if not filters:
        return True
    mode = filters.get("mode")
    if mode:
        if entry.mode != "both" and entry.mode != mode:
            return False
    doc_prefix = filters.get("doc_prefix")
    if doc_prefix and not entry.doc_id.startswith(doc_prefix):
        return False
    return True


def _is_vague_query(query: str, tokens: List[str]) -> bool:
    if len(tokens) < 2:
        return True
    normalized = _normalize_text(query)
    vague_phrases = ("something like", "cos jak", "jakis", "jakies", "podobne")
    return any(phrase in normalized for phrase in vague_phrases)


def search_sections(
    entries: List[SectionIndexEntry],
    query: str,
    top_k: int = 5,
    filters: Optional[Dict[str, str]] = None,
) -> List[SectionHit]:
    query_tokens = _tokenize(query)
    if not query_tokens:
        return []
    hits: List[SectionHit] = []
    for entry in entries:
        if not _match_filters(entry, filters):
            continue
        token_map = _build_entry_tokens(entry)
        score, reasons = _score_entry(query_tokens, token_map)
        if score <= 0:
            continue
        hits.append(
            SectionHit(
                doc_id=entry.doc_id,
                section_id=entry.section_id,
                heading=entry.heading,
                summary=entry.summary,
                score=score,
                reasons=reasons,
            )
        )
    hits.sort(key=lambda h: (-h.score, h.doc_id, h.section_id))
    return hits[:max(1, top_k)]


def open_section(
    docs_root: Path,
    doc_id: str,
    section_id: str,
    max_chars: int = 2400,
) -> Optional[Dict[str, str]]:
    path = Path(doc_id)
    if not path.is_absolute():
        path = docs_root / doc_id
    if not path.exists():
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None
    for section in split_markdown_sections(text, doc_id):
        if section.section_id != section_id:
            continue
        content = section.content.strip()
        if len(content) > max_chars:
            content = content[:max_chars].rstrip() + "..."
        return {
            "doc_id": section.doc_id,
            "section_id": section.section_id,
            "heading": section.heading,
            "content": content,
        }
    return None


def vector_search(
    query: str,
    top_k: int,
    backend=None,
    enabled: bool = False,
) -> List[Dict[str, str]]:
    if not enabled or backend is None:
        return []
    if callable(backend):
        return backend(query, top_k) or []
    search_fn = getattr(backend, "search", None)
    if callable(search_fn):
        return search_fn(query, top_k) or []
    return []


def search_code(
    query: str,
    root: Path,
    include_exts: Optional[Iterable[str]] = None,
    max_hits: int = 5,
) -> List[Dict[str, str]]:
    include_exts = include_exts or [".py"]
    try:
        import subprocess
        result = subprocess.run(
            ["rg", "-n", "--no-heading", "--color", "never", query, str(root)],
            check=False,
            capture_output=True,
            text=True,
        )
    except Exception:
        return []
    hits: List[Dict[str, str]] = []
    for line in result.stdout.splitlines():
        if len(hits) >= max_hits:
            break
        parts = line.split(":", 2)
        if len(parts) < 3:
            continue
        path_str, line_no, match_text = parts
        path = Path(path_str)
        if path.suffix not in include_exts:
            continue
        hits.append({
            "path": path_str,
            "line": line_no,
            "match": match_text.strip(),
        })
    return hits


class SectionRouter:
    def __init__(
        self,
        docs_root: Path,
        index_path: Path,
        min_score: float = 2.5,
        max_sections: int = 5,
        max_chars: int = 2400,
    ) -> None:
        self.docs_root = docs_root
        self.index_path = index_path
        self.min_score = min_score
        self.max_sections = max_sections
        self.max_chars = max_chars
        self.entries = load_index_jsonl(index_path)

    def is_ready(self) -> bool:
        return bool(self.entries)

    def route(
        self,
        query: str,
        filters: Optional[Dict[str, str]] = None,
        top_k: Optional[int] = None,
    ) -> Tuple[List[SectionHit], bool]:
        limit = top_k or self.max_sections
        hits = search_sections(self.entries, query, top_k=limit, filters=filters)
        tokens = _tokenize(query)
        best_score = hits[0].score if hits else 0.0
        if not hits or best_score < self.min_score or _is_vague_query(query, tokens):
            return hits, True
        return hits, False

    def build_contexts(
        self,
        query: str,
        filters: Optional[Dict[str, str]] = None,
        top_k: Optional[int] = None,
    ) -> Tuple[List[Dict[str, str]], bool]:
        hits, needs_fallback = self.route(query, filters=filters, top_k=top_k)
        contexts: List[Dict[str, str]] = []
        for hit in hits:
            section = open_section(
                self.docs_root,
                hit.doc_id,
                hit.section_id,
                max_chars=self.max_chars,
            )
            if not section:
                continue
            contexts.append({
                "title": f"DOC: {hit.doc_id} :: {hit.heading}",
                "content": section["content"],
                "doc_id": hit.doc_id,
                "section": hit.heading,
                "section_id": hit.section_id,
                "score": f"{hit.score:.2f}",
                "reasons": "; ".join(hit.reasons),
            })
        return contexts, needs_fallback


def retrieve_contexts(
    query: str,
    router: SectionRouter,
    filters: Optional[Dict[str, str]] = None,
    vector_backend=None,
    allow_vector_fallback: bool = False,
    top_k: Optional[int] = None,
) -> Tuple[List[Dict[str, str]], bool]:
    contexts, needs_fallback = router.build_contexts(query, filters=filters, top_k=top_k)
    if needs_fallback and allow_vector_fallback:
        vector_hits = vector_search(query, top_k or router.max_sections, backend=vector_backend, enabled=True)
        if vector_hits:
            return vector_hits, True
    return contexts, needs_fallback
