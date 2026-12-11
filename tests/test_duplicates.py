"""Tests for the duplicate check. Fictional company. Synthetic data."""

from register.duplicates import check, name_match, purpose_overlap, vendor_match

REGISTER = [
    {"id": "AR-08", "tool_name": "Product description writer", "vendor": "Anthropic",
     "purpose": "Writes product descriptions for the online store from supplier product data"},
    {"id": "AR-16", "tool_name": "AI features in Canva", "vendor": "Canva",
     "purpose": "Creates images and social media posts for campaigns"},
    {"id": "AR-03", "tool_name": "Cursor", "vendor": "Anysphere", "purpose": "Coding assistant for the website team"},
]


def request(**kw):
    return {"tool_name": "Something new", "vendor": "New Vendor Ltd", "purpose": "Plans delivery routes", **kw}


def test_unrelated_request_is_not_flagged():
    r = check(request(), REGISTER)
    assert not r.flagged and r.matches == []


def test_same_tool_name_is_flagged():
    r = check(request(tool_name="cursor"), REGISTER)
    assert r.flagged and r.matches == ["AR-03"]


def test_tool_name_containing_existing_name_is_flagged():
    assert name_match("Canva Pro", "AI features in Canva")


def test_near_identical_tool_name_is_flagged():
    assert name_match("Product description writer", "Product descriptions writer")


def test_short_unrelated_names_do_not_match():
    assert not name_match("Gamma", "Grammarly free version")


def test_same_vendor_is_flagged_ignoring_company_suffix():
    assert vendor_match("Anysphere Inc.", "Anysphere")
    r = check(request(vendor="Anysphere Inc"), REGISTER)
    assert r.flagged and "same vendor" in r.reasons[0]


def test_fictional_vendor_label_is_ignored():
    assert vendor_match("Canva (fictional vendor)", "Canva")


def test_similar_purpose_is_flagged():
    r = check(request(purpose="Drafts online store product descriptions from supplier spec sheets"), REGISTER)
    assert r.flagged and r.matches == ["AR-08"] and "similar purpose" in r.reasons[0]


def test_different_purpose_has_low_overlap():
    assert purpose_overlap("Builds slide decks for the monthly trading update",
                           "Writes product descriptions for the online store") < 0.5


def test_strongest_match_listed_first():
    reg = REGISTER + [{"id": "AR-07", "tool_name": "Forecast script", "vendor": "Anthropic",
                       "purpose": "Forecasts sales"}]
    r = check(request(vendor="Anthropic", purpose="Writes product descriptions for the online store"), reg)
    assert r.matches[0] == "AR-08" and set(r.matches) == {"AR-08", "AR-07"}
