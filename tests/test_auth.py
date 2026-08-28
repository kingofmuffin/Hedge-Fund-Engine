def test_register_user_success(client):
    """Yeni bir kullanıcının başarıyla kaydolmasını test eder."""
    payload = {
        "email": "trader_test@boun.edu.tr",
        "password": "SuperSecretPassword123!"
    }
    response = client.post("/users/register", json=payload)
    
    assert response.status_code in [200, 201]
    data = response.json()
    assert data["email"] == payload["email"]
    assert "id" in data
    assert "password" not in data  

def test_login_and_get_jwt_token(client):
    """Kaydolan kullanıcının giriş yapıp JWT bileti almasını test eder."""
  
    user_payload = {
        "email": "jwt_trader@boun.edu.tr",
        "password": "Password123!"
    }
    client.post("/users/register", json=user_payload)


    login_data = {
        "username": "jwt_trader@boun.edu.tr",
        "password": "Password123!"
    }
    response = client.post("/login", data=login_data)

    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"

def test_login_with_wrong_password_fails(client):
    """Yanlış şifre girildiğinde 401 Unauthorized dönmesini test eder."""
    client.post("/users", json={"email": "victim@boun.edu.tr", "password": "CorrectPassword1!"})

    wrong_login = {
        "username": "victim@boun.edu.tr",
        "password": "WrongPasswordX!"
    }
    response = client.post("/login", data=wrong_login)

    assert response.status_code == 401