"""Run integrations against a dedicated disposable Postgres database only."""
import os
import pytest
os.environ.update(LOCAL_DEMO="1",ENABLE_AI="0",ENABLE_EMBEDDINGS="0")
from fastapi.testclient import TestClient

@pytest.fixture(scope="session")
def client():
    """@helper Start a test lifespan with explicit test database and all outbound services disabled. Yield HTTP client."""
    assert os.environ.get("TEST_DATABASE_URL"),"Set TEST_DATABASE_URL to an isolated database"
    os.environ.update(LOCAL_DEMO="1",DATABASE_URL=os.environ["TEST_DATABASE_URL"],ENABLE_AI="0")
    from asyncio import Event
    from server import main
    from server.db import connect

    async def idle_delivery():
        """@helper Leave worker attempts to the tests that control job execution."""
        await Event().wait()

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(main,"worker",idle_delivery)
        with TestClient(main.app,headers={"origin":"http://testserver"}) as browser:
            with connect() as db:
                db.execute("delete from challenges where attempts=5 and email=any(%s)",
                           ([f"user{i}@example.test" for i in range(9)],))
            yield browser

def login(client,index):
    """@helper Replace test client session using the selected fixture account and one-time local challenge. Return token."""
    import re
    response=client.post("/",data={"op":"login","email":f"user{index}@example.test","phone":f"+1202555014{index}"})
    assert response.status_code==200,response.text
    fields=dict(re.findall('name="(challenge|code)"[^>]*?value="([^"]+)"',response.text))
    response=client.post("/",data=dict(op="verify_login",**fields))
    assert response.status_code==200,response.text
    return client.cookies["session"]

def create(client,amount="12000000"):
    """@helper Create a synthetic draft with evidence in the active broker session. Return reusable form fields."""
    from io import BytesIO
    from openpyxl import Workbook
    book=Workbook()
    book.active.append(["Building value",int(amount)])
    file=BytesIO()
    book.save(file)
    fields=dict(op="draft",coverage="Property",name="Quartz Paper",building=amount,locations="Mill",address="MA",
                start="2027-10-01",agency="Elm",operations="Printer",whatsapp="yes")
    result=client.post("/",data=fields,files={"files":("sheet.xlsx",file.getvalue())})
    assert result.status_code==200,result.text
    return dict(fields,cid=result.url.params["case"],version="1",op="submit")
