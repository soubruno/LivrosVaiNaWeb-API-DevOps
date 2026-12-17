from flask import Blueprint, request, jsonify
from app.database import get_connection

bp = Blueprint("routes", __name__)


@bp.route("/")
def mensagem_inicial():
    return "<h2>Seja Bem Vindo!</h2>"


@bp.route("/doar", methods=["POST"])
def doar():
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "JSON inválido"}), 400

    titulo = dados.get("titulo")
    categoria = dados.get("categoria")
    autor = dados.get("autor")
    image_url = dados.get("image_url")

    if not titulo or not categoria or not autor or not image_url:
        return jsonify({"erro": "Todos os campos são obrigatórios"}), 400

    with get_connection() as conn:
        # Usando parâmetros para evitar SQL Injection
        conn.execute(
            """
            INSERT INTO LIVROS (titulo, categoria, autor, image_url)
            VALUES (?, ?, ?, ?)
            """,
            (titulo, categoria, autor, image_url)
        )
        conn.commit()

    return jsonify({"mensagem": "Livro cadastrado com sucesso"}), 201


@bp.route("/livros", methods=["GET"])
def listar_livros():
    with get_connection() as conn:
        livros = conn.execute("SELECT * FROM LIVROS").fetchall()

        livros_formatados = [
            {
                "id": item["id"],
                "titulo": item["titulo"],
                "categoria": item["categoria"],
                "autor": item["autor"],
                "image_url": item["image_url"]
            }
            for item in livros
        ]

    return jsonify(livros_formatados)


@bp.route("/health", methods=["GET"])
def health():
    """Endpoint de healthcheck (útil para Docker e Kubernetes)"""
    return jsonify({"status": "ok"}), 200
