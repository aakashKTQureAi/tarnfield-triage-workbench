from conftest import login
from openpyxl import Workbook
from io import BytesIO

def test_examples(client):
    """@main Import, approve and train on one explicit example. Assert all other states are denied."""
    login(client,6)
    file=BytesIO()
    Workbook().save(file)
    data=dict(op="import",authorized="yes",reason="Test",operations="Example shop",outcome="Quote")
    assert client.post("/",data=data,files={"files":("doc.xlsx",file.getvalue())}).status_code==200
    from server.db import connect
    with connect() as db:
        ids=db.execute("select id from examples where reason='Historical' and status='Unreviewed'").fetchall()
    example=ids[-1]["id"]
    selection=dict(op="train",selected=example,category="Historical")
    assert client.post("/",data=selection).status_code==409
    assert client.post("/",data=dict(op="moderate",example=example,tags="Shop",status="Approved")).status_code==200
    page=client.get("/?dataset=1").text
    assert '<details name="dataset-review">' in page and "Original evidence and rationale" in page
    assert "Run history" in page and 'id="live-retrieval-settings"' not in page
    assert client.post("/",data={**selection,"category":"wrong"}).status_code==409
    assert "candidate" in client.post("/",data=selection).text
    assert "agreements" in client.post("/",data={**selection,"op":"evaluate"}).text
    login(client,0)
    assert client.post("/",data=selection).status_code==403
