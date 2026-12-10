"""Characterize the entry-level diff used by verify-against."""

import pytest

from book_indexer.cli.differ import diff_index_trees


def _locator(section_ref: str, folio: str, evidence_id: int) -> dict[str, str | int]:
    return {"section_ref": section_ref, "folio": folio, "evidence_id": evidence_id}


def _entry(
    canonical: str, locators: list[dict[str, str | int]], variants: list[str]
) -> dict[str, object]:
    return {"canonical": canonical, "locators": locators, "variants": variants}


def test_diff_reports_added_removed_and_changed_entries() -> None:
    added = _entry("Objections", [_locator("§3.01", "30", 3)], ["objection"])
    removed = _entry("Appeals", [_locator("§1.01", "10", 1)], ["appeal"])
    old = _entry("Hearsay", [_locator("§2.01", "20", 2)], ["hearsay rule"])
    new = _entry("Hearsay", [_locator("§2.01", "21", 4)], ["hearsay evidence"])

    assert diff_index_trees({"entries": [removed, old]}, {"entries": [new, added]}) == {
        "added": [added],
        "removed": [removed],
        "changed": [
            {
                "canonical": "Hearsay",
                "old": old,
                "new": new,
                "fields_changed": ["locators", "variants"],
            }
        ],
    }


@pytest.mark.parametrize(
    ("section_ref", "folio", "variant", "field"),
    [
        pytest.param("§2.02", "20", "hearsay rule", "locators", id="section-ref"),
        pytest.param("§2.01", "21", "hearsay rule", "locators", id="folio"),
        pytest.param("§2.01", "20", "hearsay evidence", "variants", id="variant"),
    ],
)
def test_diff_reports_only_the_changed_field(
    section_ref: str, folio: str, variant: str, field: str
) -> None:
    old = _entry("Hearsay", [_locator("§2.01", "20", 1)], ["hearsay rule"])
    new = _entry("Hearsay", [_locator(section_ref, folio, 1)], [variant])

    assert diff_index_trees({"entries": [old]}, {"entries": [new]}) == {
        "added": [],
        "removed": [],
        "changed": [{"canonical": "Hearsay", "old": old, "new": new, "fields_changed": [field]}],
    }


@pytest.mark.parametrize(
    "new_locators",
    [
        pytest.param([_locator("§2.01", "20", 11), _locator("§2.02", "21", 12)], id="evidence-ids"),
        pytest.param([_locator("§2.02", "21", 2), _locator("§2.01", "20", 1)], id="locator-order"),
    ],
)
def test_diff_ignores_evidence_id_renumbering_and_locator_order(
    new_locators: list[dict[str, str | int]],
) -> None:
    old_locators = [_locator("§2.01", "20", 1), _locator("§2.02", "21", 2)]
    old = _entry("Hearsay", old_locators, ["hearsay rule"])
    new = _entry("Hearsay", new_locators, ["hearsay rule"])

    assert diff_index_trees({"entries": [old]}, {"entries": [new]}) == {
        "added": [],
        "removed": [],
        "changed": [],
    }
