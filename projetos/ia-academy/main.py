import os
import re
import unicodedata
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

# -------------------------------------------------------------------------
# CONFIGURAÇÃO DO BANCO DE DADOS (SQLite inicialmente)
# Para migrar futuramente para outro SGBD, basta trocar esta URI.
# -------------------------------------------------------------------------
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///iaacademy.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


def agora_utc():
    return datetime.now(timezone.utc)


# -------------------------------------------------------------------------
# MODELOS (ENTIDADES)
# -------------------------------------------------------------------------
class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    perfil = db.Column(
        db.Enum("aluno", "professor", "visitante", name="perfil_enum"),
        nullable=False,
        default="aluno",
    )
    data_criacao = db.Column(db.DateTime, nullable=False, default=agora_utc)


class Course(db.Model):
    __tablename__ = "course"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)
    nivel = db.Column(db.String(50))
    carga_horaria = db.Column(db.Integer)
    preco = db.Column(db.Numeric(10, 2))
    avaliacao = db.Column(db.Float)


class ContactMessage(db.Model):
    __tablename__ = "contact_message"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    data_envio = db.Column(db.DateTime, nullable=False, default=agora_utc)
    lida = db.Column(db.Boolean, nullable=False, default=False)


# Cria as tabelas no SQLite caso ainda não existam
with app.app_context():
    db.create_all()


# -------------------------------------------------------------------------
# CONTROLE DE ACESSO: DECORATOR @login_required
# Bloqueia o acesso de usuários não autenticados (sem "user_id" na sessão)
# e os redireciona para a página de login.
# -------------------------------------------------------------------------
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Faça login para acessar esta página.", "warning")
            return redirect(url_for('home'))
        return view(*args, **kwargs)
    return wrapper


# -------------------------------------------------------------------------
# 1. ROTA DA PÁGINA INICIAL / LOGIN
# -------------------------------------------------------------------------
@app.route('/', methods=["GET", "POST"])
def home():
    if request.method == "POST":
        email_digitado = request.form.get("email")
        senha_digitada = request.form.get("senha")
        perfil_digitado = request.form.get("perfil")

        # Busca o usuário no banco e valida a senha comparando com o hash armazenado
        usuario = User.query.filter_by(email=email_digitado).first()
        usuario_valido = bool(
            usuario
            and usuario.perfil == perfil_digitado
            and check_password_hash(usuario.password_hash, senha_digitada or "")
        )

        if usuario_valido:
            # Limpa qualquer sessão anterior e registra o usuário autenticado
            session.clear()
            session["user_id"] = usuario.id
            session["user_nome"] = usuario.nome
            session["user_perfil"] = usuario.perfil
            flash(f"Bem-vindo de volta! Login realizado como {perfil_digitado}.", "success")
            return redirect(url_for('cursos'))
        else:
            flash("Erro: E-mail, senha ou tipo de acesso incorretos!", "danger")
            return redirect(url_for('home'))

    return render_template("index.html")


# -------------------------------------------------------------------------
# ROTA DE LOGOUT: encerra a sessão ativa e volta para a página de login
# -------------------------------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Sessão encerrada com sucesso. Até logo!", "success")
    return redirect(url_for('home'))


# -------------------------------------------------------------------------
# 2. ROTA DE CADASTRO DE USUÁRIOS
# -------------------------------------------------------------------------
@app.route('/cadastro', methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        nome_digitado = request.form.get("nome")
        email_digitado = request.form.get("email")
        senha_digitada = request.form.get("senha")
        confirmar_senha = request.form.get("confirmar_senha")

        # Validação de segurança básica para checar se as senhas coincidem
        if senha_digitada != confirmar_senha:
            flash("Erro: As senhas digitadas não são iguais!", "danger")
            return redirect(url_for('cadastro'))

        # Verificação preventiva contra e-mails duplicados
        if User.query.filter_by(email=email_digitado).first():
            flash("Erro: Este e-mail já está cadastrado no sistema!", "danger")
            return redirect(url_for('cadastro'))

        # Registra o novo usuário com perfil de aluno; a senha é salva apenas como hash
        novo_usuario = User(
            nome=nome_digitado,
            email=email_digitado,
            password_hash=generate_password_hash(senha_digitada),
            perfil="aluno",
        )
        db.session.add(novo_usuario)
        db.session.commit()

        flash("Cadastro realizado com sucesso! Faça login para continuar.", "success")
        return redirect(url_for('home'))

    return render_template("cadastro.html")


# -------------------------------------------------------------------------
# 3. ROTA DA PÁGINA DE CURSOS
# -------------------------------------------------------------------------
# Níveis aceitos no filtro (?nivel=iniciante) -> valor gravado na coluna Course.nivel
NIVEIS = {
    "iniciante": "Iniciante",
    "intermediario": "Intermediário",
    "avancado": "Avançado",
}
ICONES_NIVEL = {
    "iniciante": "bi-cpu",
    "intermediario": "bi-code-slash",
    "avancado": "bi-robot",
}


def normalizar_nivel(valor):
    """Converte 'Intermediário' / 'INTERMEDIARIO' em 'intermediario' (sem acento, minúsculo)."""
    sem_acento = unicodedata.normalize("NFKD", valor or "").encode("ascii", "ignore").decode()
    return sem_acento.strip().lower()


@app.template_filter("preco_brl")
def preco_brl(valor):
    if not valor:
        return "Gratuito"
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


@app.template_filter("icone_nivel")
def icone_nivel(nivel):
    return ICONES_NIVEL.get(normalizar_nivel(nivel), "bi-cpu")


@app.route('/cursos')
@login_required
def cursos():
    # Filtro opcional por nível via query string: /cursos?nivel=iniciante
    nivel_ativo = normalizar_nivel(request.args.get("nivel"))
    consulta = Course.query
    if nivel_ativo in NIVEIS:
        consulta = consulta.filter(Course.nivel == NIVEIS[nivel_ativo])
    else:
        nivel_ativo = None

    lista_cursos = consulta.order_by(Course.id).all()
    return render_template("cursos.html", cursos=lista_cursos, nivel_ativo=nivel_ativo)


# -------------------------------------------------------------------------
# 4. ROTA DA PÁGINA SOBRE NÓS
# -------------------------------------------------------------------------
@app.route('/sobre')
def sobre():
    return render_template("sobre.html")


# -------------------------------------------------------------------------
# 5. ROTA DA PÁGINA DE CONTATO
# -------------------------------------------------------------------------
@app.route('/contato', methods=["GET", "POST"])
def contato():
    if request.method == "POST":
        # Captura os dados submetidos pelo formulário de contato
        nome = (request.form.get("nome") or "").strip()
        email = (request.form.get("email") or "").strip()
        mensagem = (request.form.get("mensagem") or "").strip()

        # Validação dos campos
        erro = None
        if not nome or not email or not mensagem:
            erro = "Erro: Preencha todos os campos obrigatórios."
        elif len(nome) > 120 or len(email) > 120:
            erro = "Erro: Nome e e-mail devem ter no máximo 120 caracteres."
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            erro = "Erro: Informe um endereço de e-mail válido."

        if erro:
            flash(erro, "danger")
            # Reexibe o formulário mantendo o que o usuário já digitou
            return render_template("contato.html", form=request.form), 400

        # Grava a mensagem na tabela ContactMessage
        try:
            db.session.add(ContactMessage(nome=nome, email=email, mensagem=mensagem))
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            flash("Erro: Não foi possível enviar sua mensagem. Tente novamente mais tarde.", "danger")
            return render_template("contato.html", form=request.form), 500

        flash("Mensagem enviada com sucesso! Entraremos em contato em breve.", "success")
        return redirect(url_for('contato'))

    return render_template("contato.html")


# -------------------------------------------------------------------------
# 6. ROTA DA PÁGINA DADOS DO ALUNO (DASHBOARD ANALYTICS)
# -------------------------------------------------------------------------
@app.route('/aluno')
@login_required
def aluno():
    return render_template("aluno.html")


# -------------------------------------------------------------------------
# 7. API INTERNA: DADOS AGREGADOS DO DASHBOARD
# -------------------------------------------------------------------------
@app.route('/api/dashboard/stats')
def dashboard_stats():
    # API interna: exige sessão ativa e responde em JSON (sem redirecionar para HTML)
    if "user_id" not in session:
        return jsonify({"erro": "Não autenticado."}), 401

    total_alunos = User.query.filter_by(perfil="aluno").count()
    cursos_ativos = Course.query.count()

    # Distribuição de usuários por perfil (inclui perfis sem registros, com valor 0)
    por_perfil = {"aluno": 0, "professor": 0, "visitante": 0}
    for perfil, total in db.session.query(User.perfil, db.func.count(User.id)).group_by(User.perfil):
        por_perfil[perfil] = total

    # Cursos agrupados por nível
    por_nivel = {nome: 0 for nome in NIVEIS.values()}
    for nivel, total in db.session.query(Course.nivel, db.func.count(Course.id)).group_by(Course.nivel):
        if nivel in por_nivel:
            por_nivel[nivel] = total

    # Novos alunos cadastrados nos últimos 4 trimestres (incluindo o atual)
    hoje = agora_utc()
    ano, tri = hoje.year, (hoje.month - 1) // 3 + 1
    trimestres = []
    for _ in range(4):
        trimestres.append((ano, tri))
        tri -= 1
        if tri == 0:
            ano, tri = ano - 1, 4
    trimestres.reverse()

    contagem = {t: 0 for t in trimestres}
    for (data,) in db.session.query(User.data_criacao).filter_by(perfil="aluno"):
        chave = (data.year, (data.month - 1) // 3 + 1)
        if chave in contagem:
            contagem[chave] += 1

    return jsonify({
        "total_alunos": total_alunos,
        "cursos_ativos": cursos_ativos,
        "distribuicao_perfil": por_perfil,
        "cursos_por_nivel": por_nivel,
        "cadastros_por_trimestre": {
            "labels": [f"T{t}/{a}" for a, t in trimestres],
            "valores": [contagem[t] for t in trimestres],
        },
    })


# -------------------------------------------------------------------------
# INICIALIZAÇÃO DO ECOSSISTEMA FLASK
# -------------------------------------------------------------------------
if __name__ == '__main__':
    # O modo debug ativo atualiza o ambiente dinamicamente a cada modificação nos arquivos python
    app.run(debug=True)