def test_get_me(client, auth_headers):
    """Test obtener usuario actual."""
    response = client.get("/api/v1/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"


def test_get_users_unauthorized(client):
    """Test listar usuarios sin autenticación."""
    response = client.get("/api/v1/users/")
    assert response.status_code == 401


def test_get_users(client, auth_headers):
    """Test listar usuarios autenticado."""
    response = client.get("/api/v1/users/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
