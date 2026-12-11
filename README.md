# Cadastro de Pessoas (Flask + SQLAlchemy)

Aplicação simples com:

- **Início** (`/`) e **Sobre** (`/sobre`);
- CRUD de pessoas (nome, e-mail, telefone, cidade) com busca (`/pessoas`);
- **Cadastro em lote** (`/pessoas/lote`): várias linhas em tabela HTML + importação de CSV;
- **Galeria de imagens com busca** (`/galeria`): imagens SVG locais, busca por título/tags sem diferenciar acentos.

As imagens ficam em `static/img` e podem ser regeneradas com `python gerar_imagens.py`.
O CSV deve ter as colunas `nome;email;telefone;cidade` (há um modelo para baixar na página de lote).

## Como rodar

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Acesse http://127.0.0.1:5000. O arquivo `pessoas.db` (SQLite) é criado automaticamente.

## Usar outro banco

Defina a variável `DATABASE_URL` antes de rodar:

```bash
# PostgreSQL (pip install psycopg2-binary)
export DATABASE_URL="postgresql+psycopg2://usuario:senha@localhost:5432/meubanco"

# MySQL (pip install pymysql)
export DATABASE_URL="mysql+pymysql://usuario:senha@localhost:3306/meubanco"
```

As tabelas são criadas na primeira execução (`db.create_all()`).

## Parte 3 — Colocando no ar

Veja `PARTE3.md` (roteiro para os alunos). Resumo: `cp .env.example .env` e depois `python servidor.py`, ou `docker compose up -d --build` para app + PostgreSQL.

## Parte 4 — Login

Todas as páginas exigem login (exceto `/saude`). O primeiro usuário vem de `ADMIN_USUARIO` / `ADMIN_SENHA` no `.env` (padrão `admin` / `admin123` se nada for definido — troque!). A senha pode ser alterada no menu, em "👤 usuário".

## Parte 5 — Melhorias

Novo visual (com modo escuro e celular), paginação e ordenação, exportar CSV, perfis de acesso
(administrador/usuário), gestão de usuários e backup. Veja `PARTE5.md`.
