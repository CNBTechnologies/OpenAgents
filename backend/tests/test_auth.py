from fastapi.testclient import TestClient

from app.main import app


def test_bootstrap_and_login_flow() -> None:
    with TestClient(app) as client:
        bootstrap = client.post('/api/auth/bootstrap')
        assert bootstrap.status_code == 200

        bad = client.post('/api/auth/login', json={'username': 'admin', 'password': 'wrong-pass'})
        assert bad.status_code == 401

        # bootstrap password derives from default JWT secret in test env
        ok = client.post('/api/auth/login', json={'username': 'admin', 'password': 'change-me-in-prod'})
        assert ok.status_code == 200
        payload = ok.json()
        assert payload['token_type'] == 'bearer'
        assert 'access_token' in payload
