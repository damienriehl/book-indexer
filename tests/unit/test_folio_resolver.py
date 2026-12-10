"""Tests for Tier 3 folio inference between printed margin anchors."""

from __future__ import annotations

import json
from pathlib import Path

import pymupdf
import pytest

from book_indexer.ingest.extractor import extract_all
from book_indexer.ingest.folio_resolver import CascadeFolioResolver, FolioInfo
from book_indexer.ingest.types import YBands


@pytest.mark.parametrize(
    ("right_anchor", "blank_page", "interior_folios", "interior_reasons"),
    [
        pytest.param("11", None, (None,), ("chapter_start_or_blank",), id="single-interior-page"),
        pytest.param(
            "12",
            None,
            (None, "11"),
            ("chapter_start_or_blank", "chapter_start_or_blank"),
            id="longer-chapter-start-gap",
        ),
        pytest.param(
            "12", 2, ("11", None), ("chapter_start_or_blank", "blank_page"), id="actual-blank"
        ),
        pytest.param(
            "13", None, ("11", "12"), ("contiguous_fill", "contiguous_fill"), id="contiguous"
        ),
    ],
)
def test_infer_folios_between_margin_anchors(
    right_anchor: str,
    blank_page: int | None,
    interior_folios: tuple[str | None, ...],
    interior_reasons: tuple[str, ...],
    tmp_path: Path,
) -> None:
    right_page = len(interior_folios) + 1
    anchors = {0: "10", right_page: right_anchor}
    bands = YBands(
        top_cutoff=100,
        bot_cutoff=660,
        body_top=100,
        body_bot=660,
        detection_mode="fallback",
        top_peak=None,
        bot_peak=None,
        warning=None,
    )
    audit_path = tmp_path / "folio.jsonl"
    with pymupdf.open() as doc:
        for pdf_page in range(right_page + 1):
            page = doc.new_page(width=540, height=720)
            if pdf_page != blank_page:
                page.insert_text((72, 360), "Synthetic body text")
            if pdf_page in anchors:
                x = 450 if pdf_page % 2 else 54
                page.insert_text((x, 54), anchors[pdf_page])
        resolver = CascadeFolioResolver(doc, extract_all(doc), bands)
        resolved = resolver.resolve_all()
        resolver.write_audit_jsonl(audit_path)

    expected = {0: FolioInfo("10", "arabic", "TIER_2")}
    for pdf_page, folio in enumerate(interior_folios, start=1):
        expected[pdf_page] = (
            FolioInfo(None, None, None) if folio is None else FolioInfo(folio, "arabic", "TIER_3")
        )
    expected[right_page] = FolioInfo(right_anchor, "arabic", "TIER_2")
    assert resolved == expected

    rows = [json.loads(line) for line in audit_path.read_text(encoding="utf-8").splitlines()]
    assert [
        (row["pdf_page"], row["final_folio"], row["final_tier"], row["tier3_reason"])
        for row in rows
    ] == [
        (pdf_page, info.folio, info.folio_tier or "NONE", reason)
        for (pdf_page, info), reason in zip(
            expected.items(), (None, *interior_reasons, None), strict=True
        )
    ]
