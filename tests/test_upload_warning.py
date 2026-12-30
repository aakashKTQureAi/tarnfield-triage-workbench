"""Verify readability warnings and versioned evidence across the upload flow."""
from io import BytesIO
import re

from pypdf import PdfWriter

from conftest import create, login


def test_unreadable_pdf_warns_before_submission(client):
    """@main Upload a synthetic image-only PDF and check the broker warning and assistant file access."""
    login(client, 0)
    draft = create(client, "3000000")
    stream = BytesIO()
    pdf = PdfWriter()
    pdf.add_blank_page(width=100, height=100)
    pdf.write(stream)
    checked = client.post(
        "/",
        data={**draft, "op": "draft"},
        files={"files": ("unclear.pdf", stream.getvalue())},
    )
    assert checked.status_code == 200
    assert "We couldn’t read all of this file" in checked.text
    assert "Choose a clearer file" in checked.text
    assert "You can still submit" in checked.text

    submitted = client.post("/", data={**draft, "version": 2})
    assert submitted.status_code == 200
    assert "Submission progress" in submitted.text
    assert "We couldn’t read all of this file" in submitted.text
    assert "Choose a clearer file" not in submitted.text

    login(client, 1)
    assistant = client.get("/?case=" + draft["cid"])
    assert assistant.status_code == 200
    assert "unclear.pdf" in assistant.text and "sheet.xlsx" in assistant.text
    assert "Verify unreadable fields" in assistant.text
    link = re.search(r'href="(/evidence/[^"]+)"[^>]*>unclear\.pdf', assistant.text)
    assert link and client.get(link.group(1)).content == stream.getvalue()
