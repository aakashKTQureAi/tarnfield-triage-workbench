from conftest import login

def test_missing_controls(client):
    """@main Reject missing form identifiers and test the local staff onboarding session with a browser client."""
    for f in ({"op":"login"},{"op":"verify_login"},{"x":"unknown"}):
        assert client.post("/",data=f).status_code==422
    login(client,6)
    assert client.post("/",data={"op":"invite"}).status_code==422

def test_demo_blocks_bootstrap(client):
    """@main Refuse production bootstrapping in the isolated test application. No external changes."""
    from server.bootstrap import bootstrap
    from fastapi import HTTPException
    import pytest
    with pytest.raises(HTTPException):
        bootstrap()

def test_health(client):
    """@main Check the public readiness response contains no settings or private records."""
    assert client.get("/health").json()=={"status":"ready"}
