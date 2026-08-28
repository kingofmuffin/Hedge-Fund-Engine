def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200

def test_not_found_endpoint(client):
    response = client.get("/bu-adres-yok")
    assert response.status_code == 404