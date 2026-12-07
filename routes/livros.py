from flask import Blueprint, g, jsonify, request

from database import conectar_banco
from routes.auth import token_obrigatorio

livros_bp = Blueprint("livros", __name__)
CONSULTA = """
    SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
           autores.nome AS autor, autores.nacionalidade
    FROM livros JOIN autores ON livros.autor_id = autores.id
"""


@livros_bp.get("/livros")
def listar_livros():
    conexao = conectar_banco()
    livros = conexao.execute(CONSULTA + " ORDER BY livros.id").fetchall()
    conexao.close()
    return jsonify([dict(livro) for livro in livros]), 200


@livros_bp.get("/livros/<int:livro_id>")
def obter_livro(livro_id):
    conexao = conectar_banco()
    livro = conexao.execute(CONSULTA + " WHERE livros.id = ?", (livro_id,)).fetchone()
    conexao.close()
    if livro is None:
        return jsonify({"erro": "Livro não encontrado."}), 404
    return jsonify(dict(livro)), 200


@livros_bp.post("/livros")
@token_obrigatorio
def criar_livro():
    dados = request.get_json(silent=True)
    if (not isinstance(dados, dict)
            or not isinstance(dados.get("titulo"), str) or not dados["titulo"].strip()
            or not isinstance(dados.get("autor_id"), int)):
        return jsonify({"erro": "Título e autor_id são obrigatórios."}), 400
    if dados.get("ano") is not None and not isinstance(dados["ano"], int):
        return jsonify({"erro": "Ano deve ser um número inteiro."}), 400
    conexao = conectar_banco()
    usuario = conexao.execute(
        "SELECT perfil FROM usuarios WHERE id = ?", (g.usuario_id,)
    ).fetchone()
    if usuario is None or usuario["perfil"] != "administrador":
        conexao.close()
        return jsonify({"erro": "Apenas administradores podem cadastrar livros."}), 403
    autor = conexao.execute(
        "SELECT id FROM autores WHERE id = ?", (dados["autor_id"],)
    ).fetchone()
    if autor is None:
        conexao.close()
        return jsonify({"erro": "Autor não encontrado."}), 404
    cursor = conexao.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (dados["titulo"], dados.get("ano"), dados["autor_id"])
    )
    conexao.commit()
    conexao.close()
    return jsonify({"id": cursor.lastrowid, "titulo": dados["titulo"],
                    "ano": dados.get("ano"), "autor_id": dados["autor_id"]}), 201


@livros_bp.put("/livros/<int:livro_id>")
@token_obrigatorio
def atualizar_livro(livro_id):
    dados = request.get_json(silent=True)
    if (not isinstance(dados, dict)
            or not isinstance(dados.get("titulo"), str) or not dados["titulo"].strip()
            or not isinstance(dados.get("autor_id"), int)):
        return jsonify({"erro": "Título e autor_id são obrigatórios."}), 400
    if dados.get("ano") is not None and not isinstance(dados["ano"], int):
        return jsonify({"erro": "Ano deve ser um número inteiro."}), 400
    conexao = conectar_banco()
    livro = conexao.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone()
    if livro is None:
        conexao.close()
        return jsonify({"erro": "Livro não encontrado."}), 404
    autor = conexao.execute(
        "SELECT id FROM autores WHERE id = ?", (dados["autor_id"],)
    ).fetchone()
    if autor is None:
        conexao.close()
        return jsonify({"erro": "Autor não encontrado."}), 404
    conexao.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (dados["titulo"], dados.get("ano"), dados["autor_id"], livro_id)
    )
    conexao.commit()
    conexao.close()
    return jsonify({"mensagem": "Livro atualizado."}), 200


@livros_bp.delete("/livros/<int:livro_id>")
@token_obrigatorio
def excluir_livro(livro_id):
    conexao = conectar_banco()
    cursor = conexao.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conexao.commit()
    conexao.close()
    if cursor.rowcount == 0:
        return jsonify({"erro": "Livro não encontrado."}), 404
    return jsonify({"mensagem": "Livro excluído."}), 200