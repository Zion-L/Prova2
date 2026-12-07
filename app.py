import os

from flask import Flask, jsonify
from database import tabelas
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-dev-biblioteca-jwt-2026-segura"
)
tabelas()

app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)

@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"mensagem": "API de Biblioteca", "rotas": [
        "/autores", "/livros", "/cadastro", "/login", "/perfil"
    ]}), 200

@app.errorhandler(404)
def erro(erro):
    return jsonify({"erro": "Rota não encontrada"}), 404


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")