from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import conectar_banco

auth_bp = Blueprint("auth", __name__)


def token_obrigatorio(funcao):
    @wraps(funcao)
    def verificar(*args, **kwargs):
        esquema, _, token = request.headers.get("Authorization", "").partition(" ")
        if esquema.lower() != "bearer" or not token:
            return jsonify({"erro": "Token Bearer obrigatório."}), 401
        try:
            dados = jwt.decode(token, current_app.config["JWT_SECRET_KEY"],
                               algorithms=["HS256"])
            g.usuario_id = int(dados["sub"])
        except (jwt.InvalidTokenError, KeyError, ValueError):
            return jsonify({"erro": "Token inválido ou expirado."}), 401
        return funcao(*args, **kwargs)
    return verificar


@auth_bp.post("/cadastro")
def cadastro():
    dados = request.get_json(silent=True)
    if (not isinstance(dados, dict)
            or not isinstance(dados.get("nome"), str) or not dados["nome"].strip()
            or not isinstance(dados.get("email"), str) or not dados["email"].strip()
            or not isinstance(dados.get("senha"), str) or not dados["senha"]):
        return jsonify({"erro": "Nome, e-mail e senha são obrigatórios."}), 400
    administrador = dados.get("administrador", False)
    if not isinstance(administrador, bool):
        return jsonify({"erro": "O campo 'administrador' deve ser true ou false."}), 400
    perfil = "administrador" if administrador else "usuario"

    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT id FROM usuarios WHERE email = ?", (dados["email"],)
    ).fetchone()
    if usuario is not None:
        conexao.close()
        return jsonify({"erro": "Este e-mail já está cadastrado."}), 409

    cursor = conexao.execute(
        "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
        (dados["nome"], dados["email"], generate_password_hash(dados["senha"]), perfil)
    )
    conexao.commit()
    conexao.close()
    return jsonify({"id": cursor.lastrowid, "nome": dados["nome"],
                    "email": dados["email"], "perfil": perfil}), 201


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True)
    if (not isinstance(dados, dict)
            or not isinstance(dados.get("email"), str) or not dados["email"]
            or not isinstance(dados.get("senha"), str) or not dados["senha"]):
        return jsonify({"erro": "E-mail e senha são obrigatórios."}), 400

    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT * FROM usuarios WHERE email = ?", (dados["email"],)
    ).fetchone()
    conexao.close()
    if usuario is None or not check_password_hash(usuario["senha"], dados["senha"]):
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    token = jwt.encode({
        "sub": str(usuario["id"]),
        "exp": datetime.now(timezone.utc) + timedelta(hours=1)
    }, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token}), 200


@auth_bp.get("/perfil")
@token_obrigatorio
def perfil():
    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (g.usuario_id,)
    ).fetchone()
    conexao.close()
    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404
    return jsonify(dict(usuario)), 200
