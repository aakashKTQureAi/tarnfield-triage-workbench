"""Verify rendering of the staff case queue from its authorized view model."""

from types import SimpleNamespace

from server.views import templates


def test_staff_queue_links_and_limited_rows():
    """Render an All queue with a stage filter and check which rows can open."""
    template = templates.get_template("staff-case-queue.html")
    stage = "Under review"
    rows = [
        {"id": "TF-MINE", "stage": stage, "underwriter": "Kim Wells", "assistant": None, "can_open": True},
        {"id": "TF-TEAM", "stage": stage, "underwriter": "A. Patel", "assistant": "T. Wu", "can_open": False},
    ]
    html = template.render(staff_queue=SimpleNamespace(tab="all", stage="under-review", filters={"under-review": stage}, rows=rows))
    assert "queue=mine&amp;queue_stage=under-review" in html
    assert "queue=all&amp;queue_stage=under-review" in html
    assert 'aria-current="page">All' in html
    assert 'href="/?case=TF-MINE"' in html
    assert "TF-TEAM" in html and "?case=TF-TEAM" not in html
    assert "Kim Wells" in html and "T. Wu" in html


def test_staff_queue_empty_mine():
    """Render an unfiltered empty personal queue with a way back to All."""
    template = templates.get_template("staff-case-queue.html")
    html = template.render(staff_queue=SimpleNamespace(tab="mine", stage="", filters={}, rows=[]))
    assert "No cases assigned to you in this view." in html
    assert 'aria-current="page">Assigned to me' in html
    assert "queue=all#staff-case-queue" in html
    assert '<option value="">All stages</option>' in html
