"""Verify dashboard routing and role-scoped preview rendering."""
import re

import pytest

from conftest import login


@pytest.mark.parametrize("role,scope,case_count", [
    (6, "Across the portal", 18),
    (1, "Cases in your review scope", 8),
    (2, "Cases in your review scope", 10),
    (3, "Cases in your review scope", 10),
])
def test_case_analytics_preview(client, role, scope, case_count):
    """@main Verify authorized roles can see their labeled preview and assignment table."""
    login(client, role)
    response = client.get("/?analytics=1")
    assert response.status_code == 200
    assert "Sample data" in response.text and scope in response.text
    assert f"<strong>{case_count}</strong>" in response.text
    assert "Submitting brokers" in response.text and "Assignment by stage" in response.text


@pytest.mark.parametrize("role", [0, 5])
def test_case_analytics_hidden(client, role):
    """@main Ensure brokers and auditors cannot open the staff dashboard by query string."""
    login(client, role)
    response = client.get("/?analytics=1")
    assert "Case analytics" not in response.text
    assert "Assignment by stage" not in response.text

@pytest.mark.parametrize("role,key,count", [(6,"active",11),(6,"archived",4),(1,"released",0),(2,"waiting",2)])
def test_analytics_drilldown(client, role, key, count):
    """@main Verify case rows match the selected count and show an assignee within the role scope."""
    login(client, role)
    page = client.get("/?analytics=1&case_filter=" + key).text
    section = re.search(r'<article id="analytics-cases".*?</article>',page,re.S)
    assert section
    listed = section.group(0)
    assert listed.count('<th scope="row">') == count
    assert ("Assigned underwriter" in listed) is bool(count)
    if key == "active":
        assert "<td>Archived</td>" not in listed and "<td>Released</td>" not in listed
    if key == "archived":
        assert listed.count("<td>Archived</td>") == count
    if role == 2:
        assert all(value == "A. Reed" for value in re.findall(r'<td>([^<]+)</td></tr>',listed))
