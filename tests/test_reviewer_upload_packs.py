"""Verify the distributed reviewer evidence packs through broker intake."""

from pathlib import Path
import pytest
from conftest import login
from server.reviewer_scenarios import SCENARIOS

PACKS=Path(__file__).resolve().parents[1]/"reviewers-test-preferences"


@pytest.mark.parametrize("scenario",SCENARIOS,ids=lambda scenario:scenario.name)
def test_distributed_case_pack_upload(client,scenario):
    """@main Upload a real distributed fixture and verify submission or conflict confirmation."""
    login(client,0)
    folder=PACKS/f"TF-DEMO-{scenario.number:02} - {scenario.name}"
    paths=sorted(path for path in folder.iterdir() if path.suffix in {".pdf",".xlsx",".png"})
    files=[("files",(path.name,path.read_bytes())) for path in paths]
    fields=dict(op="draft",name=scenario.name,coverage=scenario.coverage,start="2027-02-01",
                building=str(scenario.building or ""),locations=scenario.site,address=scenario.site,
                agency="Elm Insurance",operations=scenario.operations,category="New business",whatsapp="yes",
                limits="1000000" if scenario.exposure else "",aggregate="2000000" if scenario.exposure else "",
                exposure=scenario.exposure)
    saved=client.post("/",data=fields,files=files)
    assert saved.status_code==200
    assert all(path.name in saved.text for path in paths)
    submit={**fields,"op":"submit","cid":saved.url.params["case"],"version":"1"}
    if scenario.application_value:
        assert client.post("/",data=submit).status_code==422
        submit["confirmed"]=str(scenario.building)
    assert client.post("/",data=submit).status_code==200
