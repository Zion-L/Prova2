# API da Biblioteca

API REST feita com Flask e SQLite. Ao iniciar o `app.py`, o banco e as tabelas são criados. As rotas ficam separadas em Blueprints dentro de `routes/`.

## Executar

Instale as bibliotecas listadas em `requirements.txt` e execute `python app.py` neste diretório. A chave usada para assinar os JWTs vem da variável `JWT_SECRET_KEY`; defina uma chave própria antes de disponibilizar a API fora do ambiente local.

## Rotas

- `GET /autores` e `GET /autores/<id>`: consultas públicas.
- `POST /autores`, `PUT /autores/<id>`, `DELETE /autores/<id>`: requerem JWT.
- `GET /livros` e `GET /livros/<id>`: consultas públicas com dados do autor.
- `POST /livros`: requer JWT e perfil `administrador`.
- `PUT /livros/<id>` e `DELETE /livros/<id>`: requerem JWT.
- `POST /cadastro`: cria usuário; senha armazenada com hash.
- `POST /login`: recebe e-mail e senha, retorna um JWT válido por uma hora.
- `GET /perfil`: requer JWT.

Envie o token nas rotas protegidas pelo cabeçalho `Authorization: Bearer <token>`. Cadastros recebem o perfil `usuario`; o perfil não pode ser escolhido no JSON.

Somente usuários com perfil `administrador` podem cadastrar livros. Para preparar um usuário administrador para a demonstração, cadastre-o normalmente e depois altere seu perfil no SQLite (por exemplo, pelo DB Browser for SQLite), executando `UPDATE usuarios SET perfil = 'administrador' WHERE email = 'admin@biblioteca.com';`. O usuário comum que permanecer com perfil `usuario` receberá HTTP 403 ao tentar cadastrar um livro.

Exemplos: autor `{"nome": "Machado de Assis", "nacionalidade": "Brasileira"}`; livro `{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}`.
