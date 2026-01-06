from pathlib import Path

from section_index import (
    SectionIndexEntry,
    open_section,
    search_sections,
    split_markdown_sections,
)


def _make_entry(doc_id: str, section_id: str, heading: str, summary: str, tags: list[str], mode: str) -> SectionIndexEntry:
    return SectionIndexEntry(
        doc_id=doc_id,
        section_id=section_id,
        heading=heading,
        summary=summary,
        tags=tags,
        problem_types=[],
        assumptions=[],
        constraints=[],
        complexity="",
        prerequisites=[],
        keywords=tags,
        links={"path": doc_id, "anchor": "#"},
        mode=mode,
    )


def test_split_markdown_sections_two_sections():
    text = "\n".join([
        "## Alpha Section",
        "Alpha content line.",
        "",
        "## Beta Section",
        "Beta content line.",
    ])
    sections = split_markdown_sections(text, doc_id="docs/sample.md")

    assert len(sections) == 2
    assert sections[0].heading == "Alpha Section"
    assert "## Beta Section" not in sections[0].content


def test_split_markdown_sections_intro():
    text = "\n".join([
        "Intro line.",
        "",
        "## Alpha Section",
        "Alpha content line.",
    ])
    sections = split_markdown_sections(text, doc_id="docs/sample.md")

    assert sections[0].heading == "Introduction"
    assert "Intro line." in sections[0].content


def test_search_sections_ranks_heading_and_tags():
    entries = [
        _make_entry(
            doc_id="docs/algorithms/routing.md",
            section_id="docs/algorithms/routing.md::0001-routing",
            heading="Monotonic Routing",
            summary="Routing algorithm details.",
            tags=["routing", "algorithm"],
            mode="it",
        ),
        _make_entry(
            doc_id="docs/algorithms/matrix.md",
            section_id="docs/algorithms/matrix.md::0001-matrix",
            heading="Distance Matrix",
            summary="Matrix computation.",
            tags=["distance", "matrix"],
            mode="it",
        ),
    ]

    hits = search_sections(entries, "routing algorithm", top_k=1, filters={"mode": "it"})

    assert hits
    assert hits[0].heading == "Monotonic Routing"


def test_open_section_bounds(tmp_path: Path):
    doc_path = tmp_path / "docs" / "sample.md"
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join([
        "## First Section",
        "First content line.",
        "",
        "## Second Section",
        "Second content line.",
    ])
    doc_path.write_text(text, encoding="utf-8")

    doc_id = "docs/sample.md"
    section_id = split_markdown_sections(text, doc_id=doc_id)[0].section_id

    section = open_section(tmp_path, doc_id, section_id, max_chars=500)

    assert section is not None
    assert "First Section" in section["content"]
    assert "Second Section" not in section["content"]
