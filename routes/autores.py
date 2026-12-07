from flask import Blueprint, jsonify, request

from database import conectar_banco
from routes.auth import token_obrigatorio

autores_bp = Blueprint("autores", __name__)


@autores_bp.get("/autores")
def listar_autores():
    conexao = conectar_banco()
    autores = conexao.execute("SELECT * FROM autores ORDER BY id").fetchall()
    conexao.close()
    return jsonify([dict(autor) for autor in autores]), 200


@autores_bp.get("/autores/<int:autor_id>")
def obter_autor(autor_id):
    conexao = conectar_banco()
    autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    conexao.close()
    if autor is None:
        return jsonify({"erro": "Autor não encontrado."}), 404
    return jsonify(dict(autor)), 200


@autores_bp.post("/autores")
@token_obrigatorio
def criar_autor():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not isinstance(dados.get("nome"), str) or not dados["nome"].strip():
        return jsonify({"erro": "O nome do autor é obrigatório."}), 400
    if dados.get("nacionalidade") is not None and not isinstance(dados["nacionalidade"], str):
        return jsonify({"erro": "Nacionalidade deve ser um texto."}), 400
    conexao = conectar_banco()
    cursor = conexao.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (dados["nome"], dados.get("nacionalidade"))
    )
    conexao.commit()
    conexao.close()
    return jsonify({"id": cursor.lastrowid, "nome": dados["nome"],
                    "nacionalidade": dados.get("nacionalidade")}), 201


@autores_bp.put("/autores/<int:autor_id>")
@token_obrigatorio
def atualizar_autor(autor_id):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not isinstance(dados.get("nome"), str) or not dados["nome"].strip():
        return jsonify({"erro": "O nome do autor é obrigatório."}), 400
    if dados.get("nacionalidade") is not None and not isinstance(dados["nacionalidade"], str):
        return jsonify({"erro": "Nacionalidade deve ser um texto."}), 400
    conexao = conectar_banco()
    cursor = conexao.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (dados["nome"], dados.get("nacionalidade"), autor_id)
    )
    conexao.commit()
    conexao.close()
    if cursor.rowcount == 0:
        return jsonify({"erro": "Autor não encontrado."}), 404
    return jsonify({"mensagem": "Autor atualizado."}), 200


@autores_bp.delete("/autores/<int:autor_id>")
@token_obrigatorio
def excluir_autor(autor_id):
    conexao = conectar_banco()
    autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        conexao.close()
        return jsonify({"erro": "Autor não encontrado."}), 404
    livros = conexao.execute("SELECT id FROM livros WHERE autor_id = ?", (autor_id,)).fetchone()
    if livros is not None:
        conexao.close()
        return jsonify({"erro": "O autor possui livros cadastrados."}), 409
    conexao.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
    conexao.commit()
    conexao.close()
    return jsonify({"mensagem": "Autor excluído."}), 200