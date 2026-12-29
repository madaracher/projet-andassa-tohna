"""Application setup: health check, CORS, and no public access to the database."""


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_old_test_routes_are_removed(client):
    assert client.get("/api/items").status_code == 404
    assert client.post("/api/items", json={"content": "x"}).status_code == 404


def test_cors_accepts_only_the_frontend(client):
    ok = client.get("/api/health", headers={"Origin": "http://localhost:3000"})
    other = client.get("/api/health", headers={"Origin": "https://example.com"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert "access-control-allow-origin" not in other.headers
