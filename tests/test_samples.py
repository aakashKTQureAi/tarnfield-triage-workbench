from conftest import login
import pytest

@pytest.mark.parametrize("name,value",[("Review a conflict","3,000,000"),("Senior referral","12,000,000"),
                                       ("Complete evidence","2,000,000"),("Guide exception","3,000,000")])
def test_sample(client,name,value):
    """@main Generate actual workbooks for each fixture, check parsed amounts, and deny non-broker access."""
    login(client,0)
    data={"op":"sample","sample":name}
    result=client.post("/",data=data)
    assert result.status_code==200 and value in result.text
    login(client,5)
    assert client.post("/",data=data).status_code==403
