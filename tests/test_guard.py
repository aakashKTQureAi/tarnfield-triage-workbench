from conftest import login

def test_missing_controls(client):
    """@main Reject missing form identifiers and test the local staff onboarding session with a browser client."""
    for f in ({"op":"login"},{"op":"verify_login"},{"x":"unknown"}):
        assert client.post("/",data=f).status_code==422
    login(client,6)
    assert client.post("/",data={"op":"invite"}).status_code==422
