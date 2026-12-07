# API da Biblioteca

API REST em Python, Flask e SQLite para gerenciar autores, livros e usuários. As rotas estão separadas em Blueprints na pasta `routes/`. O banco e suas tabelas são criados automaticamente ao iniciar a aplicação.

## Instalação e execução

Na pasta do projeto, instale as dependências e inicie a API:

```bash
pip install -r requirements.txt
python app.py
```

A API ficará disponível em `http://127.0.0.1:5000`. Mantenha o terminal aberto enquanto testa.

## Rotas

| Método | Endpoint | Acesso |
| --- | --- | --- |
| GET | `/autores` | Público: lista autores |
| GET | `/autores/<id>` | Público: consulta autor |
| POST | `/autores` | JWT: cadastra autor |
| PUT | `/autores/<id>` | JWT: atualiza autor |
| DELETE | `/autores/<id>` | JWT: exclui autor |
| GET | `/livros` | Público: lista livros com autor |
| GET | `/livros/<id>` | Público: consulta livro com autor |
| POST | `/livros` | JWT e perfil administrador |
| PUT | `/livros/<id>` | JWT: atualiza livro |
| DELETE | `/livros/<id>` | JWT: exclui livro |
| POST | `/cadastro` | Público: cadastra usuário |
| POST | `/login` | Público: autentica e retorna JWT |
| GET | `/perfil` | JWT: consulta usuário autenticado |

## Autenticação

Cadastre com `POST /cadastro`, enviando JSON com `nome`, `email` e `senha`. O campo opcional `administrador` aceita `true` ou `false` e, quando omitido, vale `false`. As senhas são armazenadas com hash. Em seguida, faça `POST /login` com `email` e `senha` para receber o token, válido por uma hora.

Nas rotas protegidas, envie o cabeçalho `Authorization: Bearer <token>`. Somente um administrador pode cadastrar livros. O campo `administrador` está disponível para facilitar os testes da atividade; em um sistema real, não se deve permitir que qualquer pessoa se cadastre como administradora.

## Exemplos de JSON

Cadastro de usuário (`POST /cadastro`):

```json
{"nome": "Ana Silva", "email": "ana@example.com", "senha": "senha123"}
```

Cadastro de administrador para testar `POST /livros`:

```json
{"nome": "Admin", "email": "admin@example.com", "senha": "senha123", "administrador": true}
```

Autor:

```json
{"nome": "Machado de Assis", "nacionalidade": "Brasileira"}
```

Livro:

```json
{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}
```
