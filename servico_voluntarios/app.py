import logging
import os
import time

from flask import Flask, g, request
from werkzeug.exceptions import HTTPException

from comum import Falha
from models import db
from rotas import api

NOME = "voluntarios"
PORTA = 5001


def criar_app():
    nome = NOME
    app = Flask(nome, instance_path=os.getenv("PASTA_BANCO", os.path.join(os.path.dirname(__file__), "instance")))
    os.makedirs(app.instance_path, exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{nome}.db"
    db.init_app(app)
    app.register_blueprint(api)
    with app.app_context():
        db.create_all()

    @app.get("/api/health")
    def saude():
        return {"servico": nome, "status": "no ar"}

    @app.errorhandler(Falha)
    def falha(exc):
        db.session.rollback()
        return {"erro": str(exc)}, exc.status

    @app.errorhandler(HTTPException)
    def http(exc):
        return {"erro": exc.description}, exc.code

    @app.before_request
    def inicio():
        g.inicio = time.monotonic()

    @app.after_request
    def registrar(resposta):
        app.logger.info("servico=%s metodo=%s rota=%s status=%s duracao_ms=%.1f",
                        nome, request.method, request.path, resposta.status_code,
                        (time.monotonic() - g.inicio) * 1000)
        return resposta

    app.logger.setLevel(logging.INFO)
    return app


app = criar_app()

if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", PORTA)))
