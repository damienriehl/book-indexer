"""Corpus publication regressions through run_ingest with real SQLite and FTS5."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing, nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from book_indexer.ingest import corpus_writer, pipeline
from book_indexer.ingest.folio_resolver import FolioInfo
from book_indexer.ingest.tokenizer import TokenRecord
from book_indexer.ingest.types import PageExtraction, YBands

_FOLIOS = {0: FolioInfo("1", "arabic", "TIER_1")}
_BBOX = (10.0, 100.0, 200.0, 120.0)


def _tokens(*words: str) -> list[TokenRecord]:
    return [
        TokenRecord(0, index, word, word, word, "body", None, _BBOX, 12.0, "Helvetica", 0)
        for index, word in enumerate(words)
    ]


def _fts_matches(path: Path, query: str) -> list[tuple[int, str]]:
    with closing(sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)) as conn:
        return conn.execute(
            "SELECT rowid, norm FROM tokens_fts WHERE tokens_fts MATCH ? ORDER BY rowid",
            (query,),
        ).fetchall()


@pytest.fixture
def synthetic_pdf(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    pdf_path = tmp_path / "input.pdf"
    pdf_path.write_bytes(b"synthetic input for the production metadata hash")
    page = PageExtraction(
        0,
        540.0,
        720.0,
        {
            "blocks": [
                {
                    "type": 0,
                    "bbox": _BBOX,
                    "lines": [
                        {"spans": [{"text": "appeal judgment", "size": 12.0, "font": "Helvetica"}]}
                    ],
                }
            ]
        },
    )
    y_bands = YBands(50.0, 680.0, 50.0, 680.0, "fallback", None, None, None)

    monkeypatch.setattr(
        pipeline.PdfLoader, "open_document", lambda _: nullcontext(SimpleNamespace(page_count=1))
    )
    monkeypatch.setattr(pipeline, "extract_all", lambda _: [page])
    monkeypatch.setattr(pipeline, "detect_y_bands", lambda _: y_bands)
    monkeypatch.setattr(
        pipeline,
        "CascadeFolioResolver",
        lambda *_: SimpleNamespace(resolve_all=lambda: _FOLIOS, audit_rows=list),
    )
    monkeypatch.setattr(pipeline, "load_tokenizer", lambda _: object())
    monkeypatch.setattr(pipeline, "spacy_model_sha256", lambda: "0" * 64)
    monkeypatch.setattr(pipeline, "tokenize_block", lambda *_: _tokens("appeal", "judgment"))
    return pdf_path


@pytest.fixture
def published_corpus(tmp_path: Path) -> Path:
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    corpus = out_dir / "page_corpus.sqlite"
    with closing(corpus_writer.open_deterministic(corpus)) as conn:
        corpus_writer.create_schema(conn)
        corpus_writer.write_pages(conn, _FOLIOS, {}, {}, {}, {})
        corpus_writer.write_tokens(conn, _tokens("precedent"))
        corpus_writer.finalize(conn)
    return corpus


@pytest.mark.parametrize("stage", ["setup", "schema", "tokens", "finalize", "replace"])
def test_failed_rebuild_preserves_published_corpus(
    stage: str,
    synthetic_pdf: Path,
    published_corpus: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out_dir = published_corpus.parent
    old_bytes = published_corpus.read_bytes()
    other_staging_dir = out_dir / ".page_corpus.sqlite-other-run"
    other_staging_dir.mkdir()
    other_staging_file = other_staging_dir / "page_corpus.sqlite"
    other_staging_file.write_bytes(b"other build")
    failure = OSError(f"injected {stage} failure")
    connections: list[sqlite3.Connection] = []

    class FailingConnection(sqlite3.Connection):
        def execute(self, sql, parameters=(), /):
            if (stage, sql) in {("setup", "PRAGMA foreign_keys = ON"), ("finalize", "VACUUM")}:
                raise failure
            if stage in {"schema", "tokens"} and sql == "VACUUM":
                pytest.fail("finalization ran after a write failure")
            return super().execute(sql, parameters)

    connect = sqlite3.connect
    create_schema = corpus_writer.create_schema
    write_tokens = corpus_writer.write_tokens

    def track_connect(*args, **kwargs):
        conn = connect(*args, **kwargs, factory=FailingConnection)
        connections.append(conn)
        return conn

    def fail_schema(conn: sqlite3.Connection) -> None:
        create_schema(conn)
        raise failure

    def fail_tokens(conn: sqlite3.Connection, tokens: list[TokenRecord]) -> None:
        conn.execute("BEGIN")
        write_tokens(conn, tokens[:1])
        raise failure

    def fail_replace(source: Path, destination: Path) -> None:
        assert destination == published_corpus
        assert source.parent != out_dir and source.parent.parent == out_dir
        with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
            connections[0].execute("SELECT 1")
        raise failure

    try:
        with monkeypatch.context() as patch:
            patch.setattr(corpus_writer.sqlite3, "connect", track_connect)
            if stage == "schema":
                patch.setattr(corpus_writer, "create_schema", fail_schema)
            if stage == "tokens":
                patch.setattr(corpus_writer, "write_tokens", fail_tokens)
            if stage == "replace":
                patch.setattr(os, "replace", fail_replace)
            with pytest.raises(OSError) as raised:
                pipeline.run_ingest(synthetic_pdf, out_dir)
            assert raised.value is failure

        assert published_corpus.read_bytes() == old_bytes
        assert _fts_matches(published_corpus, "precedent") == [(1, "precedent")]
        assert set(out_dir.iterdir()) == {other_staging_dir, published_corpus}
        assert other_staging_file.read_bytes() == b"other build"
        assert len(connections) == 1
        with pytest.raises(sqlite3.ProgrammingError, match="closed database"):
            connections[0].execute("SELECT 1")
    finally:
        for conn in connections:
            conn.close()

    assert pipeline.run_ingest(synthetic_pdf, out_dir) == published_corpus
    assert _fts_matches(published_corpus, "appeal OR judgment") == [(1, "appeal"), (2, "judgment")]
    assert _fts_matches(published_corpus, "precedent") == []
    assert set(out_dir.iterdir()) == {other_staging_dir, published_corpus}
    rebuilt_bytes = published_corpus.read_bytes()
    pipeline.run_ingest(synthetic_pdf, out_dir)
    assert published_corpus.read_bytes() == rebuilt_bytes
