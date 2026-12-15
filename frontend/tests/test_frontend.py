from app.main import app


def test_health():
    client = app.test_client()
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_page_affiche_une_erreur_si_api_absente(monkeypatch):
    monkeypatch.setattr("app.main.API_URL", "http://127.0.0.1:9")  # port fermé
    r = app.test_client().get("/")
    assert r.status_code == 200
    assert "injoignable" in r.get_data(as_text=True)
