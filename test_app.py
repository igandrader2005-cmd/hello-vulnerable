from app import app


def test_index_status_code():
    client = app.test_client()
    assert client.get("/").status_code == 200


def test_hello_status_code():
    client = app.test_client()
    assert client.get("/hello?name=TEST").status_code == 200


def test_hello_content():
    client = app.test_client()
    assert b"TEST" in client.get("/hello?name=TEST").data
