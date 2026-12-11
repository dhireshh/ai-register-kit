"""Tests for the risk tiering rules. Fictional company. Synthetic data."""

import pytest

from register.tiering import REVIEW_MONTHS, ROUTES, tier_for

LOW = {"personal_info": "No", "sensitive_info": "No", "output_audience": "Staff only",
       "decisions_about_people": "No", "vendor_data_location": "New Zealand", "vendor_trains": "No"}


def answers(**changes):
    return {**LOW, **changes}


def test_low_when_no_personal_information_and_staff_only():
    assert tier_for(LOW).tier == "Low"


def test_low_even_when_offshore_and_vendor_trains_if_no_personal_information():
    assert tier_for(answers(vendor_data_location="United States", vendor_trains="Yes")).tier == "Low"


@pytest.mark.parametrize("value", ["Yes", "Not sure"])
def test_sensitive_list_makes_it_high(value):
    assert tier_for(answers(sensitive_info=value)).tier == "High"


def test_decisions_about_people_makes_it_high():
    assert tier_for(answers(decisions_about_people="Yes")).tier == "High"


@pytest.mark.parametrize("location", ["United States", "Australia", "Other overseas", "Not sure", ""])
@pytest.mark.parametrize("trains", ["Yes", "Not sure"])
def test_personal_information_offshore_with_vendor_training_is_high(location, trains):
    r = tier_for(answers(personal_info="Yes", vendor_data_location=location, vendor_trains=trains))
    assert r.tier == "High"


def test_personal_information_in_new_zealand_with_vendor_training_is_medium():
    r = tier_for(answers(personal_info="Yes", vendor_data_location="New Zealand", vendor_trains="Yes"))
    assert r.tier == "Medium"


def test_personal_information_offshore_without_vendor_training_is_medium():
    r = tier_for(answers(personal_info="Yes", vendor_data_location="United States", vendor_trains="No"))
    assert r.tier == "Medium"


@pytest.mark.parametrize("value", ["Yes", "Not sure"])
def test_personal_information_alone_is_medium(value):
    assert tier_for(answers(personal_info=value)).tier == "Medium"


def test_customer_facing_is_medium():
    assert tier_for(answers(output_audience="Customers or the public")).tier == "Medium"


def test_high_wins_over_medium():
    r = tier_for(answers(output_audience="Customers or the public", decisions_about_people="Yes"))
    assert r.tier == "High"


def test_reasons_list_every_high_trigger():
    r = tier_for(answers(sensitive_info="Yes", decisions_about_people="Yes", personal_info="Yes",
                         vendor_data_location="Australia", vendor_trains="Yes"))
    assert len(r.reasons) == 3


@pytest.mark.parametrize("tier,months", [("Low", 12), ("Medium", 6), ("High", 3)])
def test_review_interval_by_tier(tier, months):
    assert REVIEW_MONTHS[tier] == months


def test_routes_name_the_right_approvers():
    assert "Team manager" in ROUTES["Low"]
    assert "Finance manager" in ROUTES["Medium"] and "privacy officer" in ROUTES["Medium"]
    assert "leadership team" in ROUTES["High"] and "Privacy officer" in ROUTES["High"]


def test_result_carries_route_and_interval():
    r = tier_for(answers(decisions_about_people="Yes"))
    assert r.route == ROUTES["High"] and r.review_months == 3
