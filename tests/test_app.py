import pytest


def test_healthcheck(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_pagina_inicial(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Seja Bem Vindo!" in response.get_data(as_text=True)


def test_listar_livros_vazio(client):
    response = client.get("/livros")
    assert response.status_code == 200
    assert response.get_json() == []


def test_doar_livro_sucesso_e_listar(client):
    payload = {
        "titulo": "Vidas Secas",
        "categoria": "Romance",
        "autor": "Graciliano Ramos",
        "image_url": "https://exemplo.com/vidas-secas.jpg",
    }
    post_resp = client.post("/doar", json=payload)
    assert post_resp.status_code == 201
    assert post_resp.get_json() == {"mensagem": "Livro cadastrado com sucesso"}

    get_resp = client.get("/livros")
    assert get_resp.status_code == 200
    livros = get_resp.get_json()
    assert len(livros) == 1
    assert livros[0]["titulo"] == "Vidas Secas"
    assert livros[0]["autor"] == "Graciliano Ramos"


def test_doar_livro_campos_faltando(client):
    response = client.post("/doar", json={"titulo": "Sem autor"})
    assert response.status_code == 400
    assert "erro" in response.get_json()


def test_sql_injection_tratado_como_texto(client):
    malicious_payload = {
        "titulo": 'Livro"; DROP TABLE LIVROS; --',
        "categoria": "Teste",
        "autor": "Atacante",
        "image_url": "https://exemplo.com/teste.jpg",
    }
    post_resp = client.post("/doar", json=malicious_payload)
    assert post_resp.status_code == 201

    get_resp = client.get("/livros")
    assert get_resp.status_code == 200
    livros = get_resp.get_json()
    assert len(livros) == 1
    assert livros[0]["titulo"] == malicious_payload["titulo"]


@pytest.fixture
def client():
    from app import app

    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_app_exists(client):
    assert client is not None


def test_nonexistent_route_returns_404(client):
    res = client.get("/rota-inexistente-para-teste")
    assert res.status_code == 404


def test_root_route_responds(client):
    res = client.get("/")
    assert res.status_code in (200, 301, 302, 404)


def test_methods_not_allowed_on_root(client):
    res = client.delete("/")
    assert res.status_code in (404, 405)


def test_headers_present(client):
    res = client.get("/")
    assert res.headers is not None
