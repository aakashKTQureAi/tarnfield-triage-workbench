"""Verify broker draft building autofill after reading uploaded evidence."""

import pytest

from conftest import login
from server.reviewer_application import application
from server.reviewer_scenarios import Scenario
from server.samples import workbook


@pytest.mark.parametrize("manual,second_amount,expected", [
    ("", None, "920000"),
    ("830000", None, "830000"),
    ("", 1100000, ""),
])
def test_building_autofill_from_pdf(client, manual, second_amount, expected):
    """@main Upload a readable PDF and verify unambiguous autofill and preserved broker values."""
    login(client, 0)
    case = Scenario(1,"Synthetic Repair Shop","Property","Instrument repair","Demo site",building=920000)
    files = [("files", ("Application.pdf", application(case)))]
    if second_amount:
        files.append(("files", ("Schedule.xlsx", workbook([["Building value", second_amount]]))))
    response = client.post("/", data={
        "op": "draft", "name": case.name, "start": "2027-02-01",
        "coverage": case.coverage, "building": manual,
    }, files=files)
    assert response.status_code == 200
    from html.parser import HTMLParser

    class Controls(HTMLParser):
        """Capture the browser-visible building input attributes."""
        def handle_starttag(self, tag, attrs):
            """@helper Save the matching input's value and accessibility attributes."""
            fields = dict(attrs)
            if tag == "input" and fields.get("name") == "building":
                self.building = fields

    controls = Controls()
    controls.feed(response.text)
    assert controls.building["value"] == expected
    assert ("aria-describedby" in controls.building) == (not manual and second_amount is None)
    assert ("Building value filled from Application.pdf." in response.text) == (not manual and second_amount is None)
    if second_amount:
        assert "$920,000" in response.text and "$1,100,000" in response.text
