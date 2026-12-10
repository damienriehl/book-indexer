"""Snippet builder — ±30 tokens around the match, ≥60 chars, single page only.

Pitfall 6 (RESEARCH): the ±30-token window NEVER crosses pdf_page. If the
match is near a page boundary, the window clips at the page boundary; if the
resulting snippet is <60 chars, the builder widens to ±50 tokens (still on
the same page only) before raising. The Evidence Pydantic model enforces the
60-char floor — this builder targets it by construction.

Uses `tokens.text` (surface form) joined with single spaces — NOT `norm` —
so the snippet reads naturally for human reviewers.
"""

from __future__ import annotations

import sqlite3

from .errors import VerifierError

_WINDOW_DEFAULT = 30
_WINDOW_WIDE = 50
_MIN_CHARS = 60


def build_snippet(
    conn: sqlite3.Connection,
    *,
    pdf_page: int,
    token_start: int,
    token_end: int,
) -> str:
    """Build a >=60-char snippet for the match at (pdf_page, token_start..token_end).

    Raise VerifierError if a position in the match is missing on the page.
    Widen the window from +/-30 to +/-50 if the text is shorter than 60 chars.
    """
    if token_start > token_end:
        raise VerifierError(
            f"reversed match span on pdf_page={pdf_page} "
            f"(token_start={token_start}, token_end={token_end})"
        )

    for window in (_WINDOW_DEFAULT, _WINDOW_WIDE):
        low = max(0, token_start - window)
        high = token_end + window
        rows = conn.execute(
            "SELECT token_index, text FROM tokens "
            "WHERE pdf_page = ? AND token_index BETWEEN ? AND ? "
            "ORDER BY token_index ASC",
            (pdf_page, low, high),
        ).fetchall()
        # Positions are unique per page. SQLite can store fractional offsets
        # in the INTEGER column, so count only actual integer positions.
        match_size = sum(
            isinstance(index, int) and token_start <= index <= token_end for index, _ in rows
        )
        if match_size != token_end - token_start + 1:
            raise VerifierError(
                f"incomplete match span on pdf_page={pdf_page} "
                f"(token_start={token_start}, token_end={token_end})"
            )

        snippet = " ".join(text for _, text in rows).strip()
        if len(snippet) >= _MIN_CHARS:
            return snippet

    raise VerifierError(
        f"could not build >=60-char snippet on pdf_page={pdf_page} "
        f"(token_start={token_start}, token_end={token_end}) without crossing a page boundary"
    )
