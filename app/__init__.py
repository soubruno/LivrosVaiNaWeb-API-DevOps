from flask import Flask
from flask_cors import CORS
from app.database import init_db
from app.routes import bp


def create_app():
    app = Flask(__name__)
    CORS(app)

    # Inicializa o banco de dados
    init_db()

    # Registra as rotas
    app.register_blueprint(bp)

    return app


app = create_app()
