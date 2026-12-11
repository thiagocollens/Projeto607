import csv
import io
import os
import re
import unicodedata
import zipfile
from datetime import datetime
from functools import wraps

from flask import (Flask, Response, flash, g, redirect, render_template,
                   request, session, url_for)
from flask_sqlalchemy import SQLAlchemy
from markupsafe import Markup
from sqlalchemy import func, inspect, text
from werkzeug.security import check_password_hash, generate_password_hash

try:  # lê o arquivo .env (se existir) para configurar o sistema
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-esta-chave")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # limite de 2 MB no upload

# Conexão com o banco. Por padrão usa SQLite (arquivo pessoas.db).
# Para usar outro banco, defina a variável DATABASE_URL, por exemplo:
#   PostgreSQL: postgresql+psycopg2://usuario:senha@localhost:5432/meubanco
#   MySQL:      mysql+pymysql://usuario:senha@localhost:3306/meubanco
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///" + os.path.join(base_dir, "pessoas.db")
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

db = SQLAlchemy(app)

CAMPOS = ("nome", "email", "telefone", "cidade")
POR_PAGINA = 10
PERFIS = ("admin", "usuario")


# ----------------------------------------------------------------- ícones
# Ícones em SVG (estilo "linha"), usados nos templates com {{ icone('nome') }}
ICONES = {
    "home": '<path d="M3 11l9-8 9 8v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "layers": '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 17l10 5 10-5M2 12l10 5 10-5"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M17 8l-5-5-5 5M12 3v12"/>',
    "edit": '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    "trash": '<path d="M3 6h18M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2m3 0v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9"/>',
    "menu": '<path d="M3 12h18M3 6h18M3 18h18"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
    "key": '<path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.78 7.78 5.5 5.5 0 0 1 7.78-7.78zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/>',
    "map": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "arrow": '<path d="M5 12h14M12 5l7 7-7 7"/>',
    "up": '<path d="M18 15l-6-6-6 6"/>',
    "down": '<path d="M6 9l6 6 6-6"/>',
}


def icone(nome, classe=""):
    return Markup(
        f'<svg class="ico {classe}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f"{ICONES[nome]}</svg>"
    )


app.jinja_env.globals["icone"] = icone


@app.template_filter("iniciais")
def filtro_iniciais(nome):
    """'Maria da Silva' -> 'MS'."""
    partes = [p for p in (nome or "").replace(".", " ").replace("_", " ").split() if p]
    if not partes:
        return "?"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


@app.template_filter("cor_avatar")
def filtro_cor_avatar(nome):
    """Matiz (0-359) estável calculado a partir do nome."""
    return sum(ord(c) for c in (nome or "")) * 37 % 360


@app.template_filter("tags_unicas")
def filtro_tags_unicas(tags):
    """Lista de tags sem repetir palavras que só diferem pelo acento."""
    vistas, saida = set(), []
    for t in (tags or "").split(","):
        t = t.strip()
        chave = sem_acento(t)
        if t and chave not in vistas:
            vistas.add(chave)
            saida.append(t)
    return saida[:4]


# ----------------------------------------------------------------- modelos
class Pessoa(db.Model):
    __tablename__ = "pessoas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefone = db.Column(db.String(20))
    cidade = db.Column(db.String(80))


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(40), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)  # nunca guardamos a senha pura
    perfil = db.Column(db.String(20), nullable=False, default="usuario")  # admin | usuario

    @property
    def eh_admin(self):
        return self.perfil == "admin"

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def conferir_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)


class Imagem(db.Model):
    __tablename__ = "imagens"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(80), nullable=False)
    tags = db.Column(db.String(200), nullable=False)  # separadas por vírgula
    arquivo = db.Column(db.String(80), nullable=False)  # dentro de static/img


IMAGENS_INICIAIS = [
    ("Caminhão de carga", "caminhao, carga, frete, veículo, transporte", "caminhao.svg"),
    ("Ônibus", "onibus, ônibus, passageiros, veículo, transporte", "onibus.svg"),
    ("Estrada", "estrada, rodovia, via, asfalto", "estrada.svg"),
    ("Posto de combustível", "combustível, combustivel, abastecimento, diesel, posto", "combustivel.svg"),
    ("Mapa", "mapa, localização, localizacao, gps, cidade", "mapa.svg"),
    ("Armazém", "armazém, armazem, galpão, galpao, estoque, logística", "armazem.svg"),
    ("Contêiner", "contêiner, container, carga, porto", "container.svg"),
    ("Manutenção", "manutenção, manutencao, oficina, engrenagem, reparo", "manutencao.svg"),
    ("Prazo de entrega", "relógio, relogio, prazo, horário, tempo, entrega", "relogio.svg"),
    ("Encomenda", "encomenda, pacote, caixa, entrega, volume", "encomenda.svg"),
    ("Motorista", "volante, motorista, direção, direcao, condutor", "volante.svg"),
    ("Rota", "rota, trajeto, caminho, viagem, percurso", "rota.svg"),
]


def migrar_perfil():
    """Bancos criados antes da Parte 5 não têm a coluna 'perfil'. Adiciona sem perder dados.
    Os usuários que já existiam eram administradores (só havia o admin)."""
    colunas = [c["name"] for c in inspect(db.engine).get_columns("usuarios")]
    if "perfil" not in colunas:
        db.session.execute(
            text("ALTER TABLE usuarios ADD COLUMN perfil VARCHAR(20) NOT NULL DEFAULT 'admin'")
        )
        db.session.commit()


def semear_imagens():
    """Cadastra as imagens iniciais na primeira execução."""
    if Imagem.query.count() == 0:
        for titulo, tags, arquivo in IMAGENS_INICIAIS:
            db.session.add(Imagem(titulo=titulo, tags=tags, arquivo=arquivo))
        db.session.commit()


def semear_admin():
    """Cria o primeiro usuário (administrador) se ainda não existir nenhum."""
    if Usuario.query.count() == 0:
        nome = os.environ.get("ADMIN_USUARIO", "admin")
        senha = os.environ.get("ADMIN_SENHA", "admin123")
        admin = Usuario(usuario=nome, perfil="admin")
        admin.definir_senha(senha)
        db.session.add(admin)
        db.session.commit()
        if senha == "admin123":
            print("ATENÇÃO: usando a senha padrão 'admin123'. Defina ADMIN_SENHA no .env!")


def sem_acento(texto):
    """Minúsculas e sem acentos, para a busca ignorar acentuação."""
    normal = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in normal if unicodedata.category(c) != "Mn")


# ------------------------------------------------------------------- login
PAGINAS_PUBLICAS = {"login", "saude", "static"}


@app.before_request
def exigir_login():
    """Toda página exige login, exceto as públicas. Também carrega o usuário atual."""
    g.user = None
    if request.endpoint in PAGINAS_PUBLICAS or request.endpoint is None:
        return None
    nome = session.get("usuario")
    g.user = Usuario.query.filter_by(usuario=nome).first() if nome else None
    if g.user is None:  # sem login, ou usuário removido por um administrador
        session.clear()
        return redirect(url_for("login", next=request.full_path.rstrip("?")))
    return None


@app.context_processor
def dados_para_templates():
    return {"usuario_atual": g.get("user")}


def so_admin(funcao):
    """Decorador: a rota só pode ser usada por administradores."""
    @wraps(funcao)
    def interno(*args, **kwargs):
        if not g.user.eh_admin:
            flash("Apenas administradores podem fazer isso.", "erro")
            return redirect(url_for("home"))
        return funcao(*args, **kwargs)
    return interno


def destino_seguro(destino):
    """Só aceita endereços internos (evita redirecionar para outro site)."""
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return url_for("home")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("usuario"):
        return redirect(url_for("home"))
    if request.method == "POST":
        nome = request.form.get("usuario", "").strip()
        senha = request.form.get("senha", "")
        user = Usuario.query.filter_by(usuario=nome).first()
        if user and user.conferir_senha(senha):
            session.clear()
            session["usuario"] = user.usuario
            flash(f"Bem-vindo, {user.usuario}!", "ok")
            return redirect(destino_seguro(request.args.get("next")))
        flash("Usuário ou senha incorretos.", "erro")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Você saiu do sistema.", "ok")
    return redirect(url_for("login"))


@app.route("/conta/senha", methods=["GET", "POST"])
def trocar_senha():
    if request.method == "POST":
        atual = request.form.get("atual", "")
        nova = request.form.get("nova", "")
        if not g.user.conferir_senha(atual):
            flash("A senha atual está incorreta.", "erro")
        elif len(nova) < 6:
            flash("A nova senha precisa ter pelo menos 6 caracteres.", "erro")
        elif nova != request.form.get("confirmar", ""):
            flash("A confirmação não confere com a nova senha.", "erro")
        else:
            g.user.definir_senha(nova)
            db.session.commit()
            flash("Senha alterada com sucesso!", "ok")
            return redirect(url_for("home"))
    return render_template("senha.html")


# ------------------------------------------------------------ saúde do sistema
@app.route("/saude")
def saude():
    """Usado para verificar se o sistema e o banco estão no ar."""
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "ok", "banco": "conectado"}
    except Exception as erro:
        return {"status": "erro", "banco": str(erro.__class__.__name__)}, 503


# ----------------------------------------------------------------- páginas
@app.route("/")
def home():
    com_cidade = (Pessoa.cidade.isnot(None)) & (Pessoa.cidade != "")
    por_cidade = (
        db.session.query(Pessoa.cidade, func.count(Pessoa.id))
        .filter(com_cidade)
        .group_by(Pessoa.cidade)
        .order_by(func.count(Pessoa.id).desc(), Pessoa.cidade)
        .limit(5)
        .all()
    )
    total_cidades = (
        db.session.query(func.count(func.distinct(Pessoa.cidade))).filter(com_cidade).scalar()
    )
    return render_template(
        "home.html",
        total_pessoas=Pessoa.query.count(),
        total_cidades=total_cidades,
        total_imagens=Imagem.query.count(),
        por_cidade=por_cidade,
        maior=max([n for _, n in por_cidade], default=1),
        recentes=Pessoa.query.order_by(Pessoa.id.desc()).limit(5).all(),
        destaques=Imagem.query.limit(4).all(),
    )


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


# ----------------------------------------------------------------- pessoas
ORDENAVEIS = {"nome": Pessoa.nome, "email": Pessoa.email, "cidade": Pessoa.cidade}


def dados_do_formulario():
    return {c: request.form.get(c, "").strip() for c in CAMPOS} | {
        "email": request.form.get("email", "").strip().lower()
    }


def validar(dados, pessoa_id=None):
    if not dados["nome"] or not dados["email"]:
        return "Nome e e-mail são obrigatórios."
    existente = Pessoa.query.filter_by(email=dados["email"]).first()
    if existente and existente.id != pessoa_id:
        return "Já existe uma pessoa cadastrada com esse e-mail."
    return None


def consultar_pessoas(busca, ordem, direcao):
    """Monta a consulta usada pela lista e pela exportação (mesmo filtro e ordem)."""
    consulta = Pessoa.query
    if busca:
        consulta = consulta.filter(
            Pessoa.nome.ilike(f"%{busca}%") | Pessoa.email.ilike(f"%{busca}%")
        )
    coluna = ORDENAVEIS.get(ordem, Pessoa.nome)
    return consulta.order_by(coluna.desc() if direcao == "desc" else coluna.asc(), Pessoa.id)


def parametros_lista():
    busca = request.args.get("q", "").strip()
    ordem = request.args.get("ordem", "nome")
    direcao = "desc" if request.args.get("dir") == "desc" else "asc"
    if ordem not in ORDENAVEIS:
        ordem = "nome"
    return busca, ordem, direcao


@app.route("/pessoas")
def listar():
    busca, ordem, direcao = parametros_lista()
    pagina = request.args.get("pagina", 1, type=int)
    paginacao = consultar_pessoas(busca, ordem, direcao).paginate(
        page=pagina, per_page=POR_PAGINA, error_out=False
    )
    return render_template(
        "index.html", paginacao=paginacao, busca=busca, ordem=ordem, direcao=direcao
    )


def celula_segura(valor):
    """Evita 'injeção de fórmula': o Excel executa células que começam com = ou @."""
    valor = valor or ""
    if valor[:1] in ("=", "@", "\t", "\r"):
        return "'" + valor
    if valor[:1] in ("+", "-") and not re.fullmatch(r"[+\-\d\s()]+", valor):
        return "'" + valor
    return valor


def gerar_csv(linhas, cabecalho):
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(cabecalho)
    for linha in linhas:
        escritor.writerow([celula_segura(str(v)) if v is not None else "" for v in linha])
    return saida.getvalue()


@app.route("/pessoas/exportar.csv")
def exportar():
    busca, ordem, direcao = parametros_lista()
    pessoas = consultar_pessoas(busca, ordem, direcao).all()
    conteudo = gerar_csv(
        [(p.nome, p.email, p.telefone, p.cidade) for p in pessoas],
        CAMPOS,
    )
    arquivo = f"pessoas_{datetime.now():%Y%m%d_%H%M}.csv"
    return Response(
        "﻿" + conteudo,  # BOM: o Excel abre com os acentos corretos
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={arquivo}"},
    )


@app.route("/pessoas/nova", methods=["GET", "POST"])
def criar():
    if request.method == "POST":
        dados = dados_do_formulario()
        erro = validar(dados)
        if erro:
            flash(erro, "erro")
            return render_template("form.html", pessoa=dados, titulo="Nova pessoa")
        db.session.add(Pessoa(**dados))
        db.session.commit()
        flash("Pessoa cadastrada com sucesso!", "ok")
        return redirect(url_for("listar"))
    return render_template("form.html", pessoa={}, titulo="Nova pessoa")


@app.route("/pessoas/<int:pessoa_id>/editar", methods=["GET", "POST"])
def editar(pessoa_id):
    pessoa = db.get_or_404(Pessoa, pessoa_id)
    if request.method == "POST":
        dados = dados_do_formulario()
        erro = validar(dados, pessoa_id)
        if erro:
            flash(erro, "erro")
            return render_template("form.html", pessoa=dados, titulo="Editar pessoa")
        for campo, valor in dados.items():
            setattr(pessoa, campo, valor)
        db.session.commit()
        flash("Cadastro atualizado!", "ok")
        return redirect(url_for("listar"))
    return render_template("form.html", pessoa=pessoa, titulo="Editar pessoa")


@app.route("/pessoas/<int:pessoa_id>/excluir", methods=["POST"])
@so_admin
def excluir(pessoa_id):
    pessoa = db.get_or_404(Pessoa, pessoa_id)
    db.session.delete(pessoa)
    db.session.commit()
    flash("Pessoa excluída.", "ok")
    return redirect(url_for("listar"))


# ----------------------------------------------------------- cadastro em lote
def salvar_lote(linhas):
    """Recebe uma lista de dicts e grava as válidas.
    Retorna (quantidade_salva, erros), onde erros é uma lista de (número_da_linha, mensagem)."""
    salvos, erros = 0, []
    emails_vistos = set()
    for n, linha in enumerate(linhas, start=1):
        dados = {c: (linha.get(c) or "").strip() for c in CAMPOS}
        dados["email"] = dados["email"].lower()
        if not any(dados.values()):
            continue  # linha totalmente vazia
        if not dados["nome"] or not dados["email"]:
            erros.append((n, "nome e e-mail são obrigatórios."))
        elif dados["email"] in emails_vistos:
            erros.append((n, f"e-mail repetido no lote ({dados['email']})."))
        elif Pessoa.query.filter_by(email=dados["email"]).first():
            erros.append((n, f"e-mail já cadastrado ({dados['email']})."))
        else:
            db.session.add(Pessoa(**dados))
            emails_vistos.add(dados["email"])
            salvos += 1
    db.session.commit()
    return salvos, erros


def avisar_resultado(salvos, erros, mostrar_erros=True):
    if salvos:
        flash(f"{salvos} pessoa(s) cadastrada(s) com sucesso.", "ok")
    if mostrar_erros:
        for n, msg in erros[:10]:
            flash(f"Linha {n}: {msg}", "erro")
        if len(erros) > 10:
            flash(f"... e mais {len(erros) - 10} linha(s) com problema.", "erro")
    if not salvos and not erros:
        flash("Nenhum dado para cadastrar.", "erro")


@app.route("/pessoas/lote", methods=["GET", "POST"])
def lote():
    linhas = []
    if request.method == "POST":
        listas = [request.form.getlist(c) for c in CAMPOS]
        enviadas = [dict(zip(CAMPOS, valores)) for valores in zip(*listas)]
        salvos, erros = salvar_lote(enviadas)
        avisar_resultado(salvos, erros, mostrar_erros=False)
        if not erros:
            return redirect(url_for("listar")) if salvos else redirect(url_for("lote"))
        # Mostra de volta apenas as linhas com problema, cada uma com o seu motivo
        linhas = [dict(enviadas[n - 1], erro=msg) for n, msg in erros]
    return render_template("lote.html", linhas=linhas)


@app.route("/pessoas/importar", methods=["POST"])
def importar():
    arquivo = request.files.get("arquivo")
    if not arquivo or not arquivo.filename:
        flash("Selecione um arquivo CSV.", "erro")
        return redirect(url_for("lote"))
    try:
        texto = arquivo.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        flash("Não foi possível ler o arquivo. Salve-o como CSV em UTF-8.", "erro")
        return redirect(url_for("lote"))

    try:
        dialeto = csv.Sniffer().sniff(texto[:2048], delimiters=",;\t")
    except csv.Error:
        dialeto = csv.excel
    leitor = csv.DictReader(io.StringIO(texto), dialect=dialeto)
    if not leitor.fieldnames:
        flash("O arquivo está vazio.", "erro")
        return redirect(url_for("lote"))
    leitor.fieldnames = [sem_acento(c).strip() for c in leitor.fieldnames]
    if "nome" not in leitor.fieldnames or "email" not in leitor.fieldnames:
        flash("O CSV precisa ter as colunas: nome, email (e opcionalmente telefone, cidade).", "erro")
        return redirect(url_for("lote"))

    salvos, erros = salvar_lote(list(leitor))
    avisar_resultado(salvos, erros)
    return redirect(url_for("listar") if salvos and not erros else url_for("lote"))


@app.route("/pessoas/modelo.csv")
def modelo_csv():
    conteudo = "nome;email;telefone;cidade\nMaria Silva;maria@exemplo.com;98999990000;São Luís\n"
    return Response(
        "﻿" + conteudo,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=modelo_pessoas.csv"},
    )


# ----------------------------------------------------------------- galeria
@app.route("/galeria")
def galeria():
    busca = request.args.get("q", "").strip()
    imagens = Imagem.query.order_by(Imagem.titulo).all()
    if busca:
        termos = sem_acento(busca).split()
        imagens = [
            i for i in imagens
            if all(t in sem_acento(f"{i.titulo} {i.tags}") for t in termos)
        ]
    return render_template("galeria.html", imagens=imagens, busca=busca)


# ------------------------------------------------- administração (só admin)
def total_admins():
    return Usuario.query.filter_by(perfil="admin").count()


@app.route("/usuarios")
@so_admin
def usuarios():
    lista = Usuario.query.order_by(Usuario.usuario).all()
    return render_template("usuarios.html", lista=lista)


@app.route("/usuarios/novo", methods=["POST"])
@so_admin
def usuario_novo():
    nome = request.form.get("usuario", "").strip()
    senha = request.form.get("senha", "")
    perfil = request.form.get("perfil", "usuario")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,40}", nome):
        flash("O usuário deve ter de 3 a 40 caracteres (letras, números, ponto, traço ou _).", "erro")
    elif len(senha) < 6:
        flash("A senha precisa ter pelo menos 6 caracteres.", "erro")
    elif perfil not in PERFIS:
        flash("Perfil inválido.", "erro")
    elif Usuario.query.filter(func.lower(Usuario.usuario) == nome.lower()).first():
        flash("Já existe um usuário com esse nome.", "erro")
    else:
        novo = Usuario(usuario=nome, perfil=perfil)
        novo.definir_senha(senha)
        db.session.add(novo)
        db.session.commit()
        flash(f"Usuário {nome} criado.", "ok")
    return redirect(url_for("usuarios"))


@app.route("/usuarios/<int:user_id>/perfil", methods=["POST"])
@so_admin
def usuario_perfil(user_id):
    alvo = db.get_or_404(Usuario, user_id)
    perfil = request.form.get("perfil")
    if perfil not in PERFIS:
        flash("Perfil inválido.", "erro")
    elif alvo.eh_admin and perfil != "admin" and total_admins() <= 1:
        flash("O sistema precisa ter pelo menos um administrador.", "erro")
    else:
        alvo.perfil = perfil
        db.session.commit()
        flash(f"Perfil de {alvo.usuario} alterado para {perfil}.", "ok")
    return redirect(url_for("usuarios"))


@app.route("/usuarios/<int:user_id>/excluir", methods=["POST"])
@so_admin
def usuario_excluir(user_id):
    alvo = db.get_or_404(Usuario, user_id)
    if alvo.id == g.user.id:
        flash("Você não pode excluir o seu próprio usuário.", "erro")
    elif alvo.eh_admin and total_admins() <= 1:
        flash("O sistema precisa ter pelo menos um administrador.", "erro")
    else:
        db.session.delete(alvo)
        db.session.commit()
        flash(f"Usuário {alvo.usuario} removido.", "ok")
    return redirect(url_for("usuarios"))


@app.route("/backup")
@so_admin
def backup():
    return render_template(
        "backup.html",
        total_pessoas=Pessoa.query.count(),
        total_imagens=Imagem.query.count(),
    )


@app.route("/backup/baixar", methods=["POST"])
@so_admin
def backup_baixar():
    """Gera um .zip com os dados em CSV (funciona com qualquer banco)."""
    agora = datetime.now()
    pessoas = Pessoa.query.order_by(Pessoa.id).all()
    imagens = Imagem.query.order_by(Imagem.id).all()
    leia_me = (
        "Backup do sistema Cadastro de Pessoas\n"
        f"Gerado em {agora:%d/%m/%Y %H:%M} por {g.user.usuario}\n\n"
        f"pessoas.csv: {len(pessoas)} registro(s)\n"
        f"imagens.csv: {len(imagens)} registro(s)\n\n"
        "Para restaurar as pessoas, use 'Cadastro em lote > Importar CSV' com o pessoas.csv.\n"
        "As senhas dos usuários NÃO entram no backup, por segurança.\n"
    )
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("pessoas.csv", "﻿" + gerar_csv(
            [(p.nome, p.email, p.telefone, p.cidade) for p in pessoas], CAMPOS))
        z.writestr("imagens.csv", "﻿" + gerar_csv(
            [(i.titulo, i.tags, i.arquivo) for i in imagens], ("titulo", "tags", "arquivo")))
        z.writestr("LEIA-ME.txt", leia_me)
    return Response(
        memoria.getvalue(),
        mimetype="application/zip",
        headers={"Content-Disposition": f"attachment; filename=backup_{agora:%Y%m%d_%H%M}.zip"},
    )


# Cria as tabelas na primeira execução
with app.app_context():
    db.create_all()
    migrar_perfil()
    semear_imagens()
    semear_admin()

if __name__ == "__main__":
    # Só para desenvolvimento. Em produção use: python servidor.py
    app.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
