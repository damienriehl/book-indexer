"""D-03 page-range collapse.

Given a list of Locators for a single entry, collapse contiguous integer
folios within the same section_ref to a range '§ N.NN (pp. N–M)' with
U+00A0 (NBSP) between § and N.NN AND between p./pp. and the folio digits,
and U+2013 (en-dash, NOT hyphen) as the range separator.

Per RESEARCH §H-6 this is VACUOUSLY EXERCISED on the reference corpus because
Phase 4's hybrid deepest-section cite-rule already coalesces multi-folio
occurrences within a section_ref to ONE Locator. Phase 5 ships
range_collapse.py with full unit fixtures (per RESEARCH §H-6's 6 synthetic
cases) for forward-compat with companion volumes.

Pitfall §P-4: ALWAYS reference the module-level NBSP constant (never
inline ' '/U+0020). A single space between § and N would break Word's
'do not break across line' semantics.

requirements_addressed: implicit D-03 (CONTEXT-locked); contributes to
OUT-01 (markdown locator format) and OUT-02 (DOCX locator format).
"""
from __future__ import annotations

from collections.abc import Iterable

from .ir import FormattedLocator, Locator

# Pitfall §P-4: hard-coded codepoints; NEVER use a regular ASCII space here.
NBSP: str = " "   # U+00A0 NO-BREAK SPACE
EN_DASH: str = "–"  # U+2013 EN DASH


def _is_arabic(folio: str) -> bool:
    """True iff folio is a non-empty string of ASCII digits."""
    return folio.isascii() and folio.isdigit()


def _format_section_ref(section_ref: str) -> str:
    """Strip leading § from Phase 4 IR shape, prepend `§` + NBSP.

    Phase 4 IR emits '§2.04' (no space). Render emits '§ 2.04' (with
    NBSP) preserving non-break semantics.
    """
    s = section_ref.lstrip("§").lstrip()
    return f"§{NBSP}{s}"


def format_single_locator(section_ref: str, folio: str) -> str:
    """'§ 2.04 (p. 78)' — single-folio render with NBSP after § and after p."""
    return f"{_format_section_ref(section_ref)} (p.{NBSP}{folio})"


def _format_range_locator(section_ref: str, low: int, high: int) -> str:
    """'§ 2.04 (pp. 78–80)' — collapsed-range render.

    Plural 'pp.' (not 'p.'); en-dash (not hyphen) per CONTEXT D-03.
    """
    return f"{_format_section_ref(section_ref)} (pp.{NBSP}{low}{EN_DASH}{high})"


def collapse_locators(locators: Iterable[Locator]) -> list[FormattedLocator]:
    """Collapse consecutive Arabic folios within each section.

    Each exact Arabic folio label contributes one page to the collapse.
    Evidence IDs are ordered by folio, then by ID within each folio.
    Non-Arabic hits follow the Arabic runs in each section as singletons.
    """
    by_section: dict[str, list[Locator]] = {}
    for loc in locators:
        by_section.setdefault(loc.section_ref, []).append(loc)

    out: list[FormattedLocator] = []

    for section_ref, locs in sorted(by_section.items()):
        formatted_section = _format_section_ref(section_ref)

        arabic_ids: dict[str, list[int]] = {}
        non_arabic: list[Locator] = []
        for loc in locs:
            if _is_arabic(loc.folio):
                arabic_ids.setdefault(loc.folio, []).append(loc.evidence_id)
            else:
                non_arabic.append(loc)

        arabic = sorted((int(folio), folio) for folio in arabic_ids)
        i = 0
        while i < len(arabic):
            j = i
            while j + 1 < len(arabic) and arabic[j + 1][0] == arabic[j][0] + 1:
                j += 1
            low, first_folio = arabic[i]
            high, _ = arabic[j]
            is_range = j > i
            rendered = (
                _format_range_locator(section_ref, low, high)
                if is_range
                else format_single_locator(section_ref, first_folio)
            )
            evidence_ids = tuple(
                evidence_id
                for _, folio in arabic[i : j + 1]
                for evidence_id in sorted(arabic_ids[folio])
            )
            out.append(
                FormattedLocator(
                    section_ref=formatted_section,
                    rendered=rendered,
                    is_range=is_range,
                    evidence_ids=evidence_ids,
                )
            )
            i = j + 1

        for loc in sorted(non_arabic, key=lambda loc: (loc.folio, loc.evidence_id)):
            out.append(
                FormattedLocator(
                    section_ref=formatted_section,
                    rendered=format_single_locator(section_ref, loc.folio),
                    is_range=False,
                    evidence_ids=(loc.evidence_id,),
                )
            )

    return out
