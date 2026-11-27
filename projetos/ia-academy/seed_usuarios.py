"""
Script de seed/migração: importa os usuários do arquivo legado usuarios.txt
para a tabela User, aplicando hash às senhas, e remove o arquivo em seguida.

Formato esperado de cada linha do arquivo legado:
    Perfil: aluno | Email: fulano@exemplo.com | Senha: minhasenha

Uso:
    python seed_usuarios.py
"""
import os
import sys

from werkzeug.security import generate_password_hash

from main import app, db, User

ARQUIVO_LEGADO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usuarios.txt")
PERFIS_VALIDOS = {"aluno", "professor", "visitante"}


def interpretar_linha(linha):
    """Converte uma linha do legado em (perfil, email, senha) ou None se inválida."""
    campos = {}
    for parte in linha.split("|"):
        chave, sep, valor = parte.partition(":")
        if not sep:
            return None
        campos[chave.strip().lower()] = valor.strip()

    perfil = campos.get("perfil")
    email = campos.get("email")
    senha = campos.get("senha")
    if perfil not in PERFIS_VALIDOS or not email or not senha:
        return None
    return perfil, email, senha


def migrar():
    if not os.path.exists(ARQUIVO_LEGADO):
        print("Arquivo usuarios.txt não encontrado. Nada a migrar.")
        return 0

    inseridos, duplicados, invalidos = 0, 0, 0

    with app.app_context():
        db.create_all()

        with open(ARQUIVO_LEGADO, "r", encoding="utf-8") as arquivo:
            linhas = [l.strip() for l in arquivo if l.strip()]

        for numero, linha in enumerate(linhas, start=1):
            dados = interpretar_linha(linha)
            if dados is None:
                print(f"[linha {numero}] formato inválido, ignorada.")
                invalidos += 1
                continue

            perfil, email, senha = dados

            if User.query.filter_by(email=email).first():
                print(f"[linha {numero}] {email} já existe na tabela User, ignorado.")
                duplicados += 1
                continue

            db.session.add(User(
                # O formato legado não guardava o nome: usa a parte local do e-mail
                nome=email.split("@")[0][:120],
                email=email,
                password_hash=generate_password_hash(senha),
                perfil=perfil,
            ))
            inseridos += 1

        db.session.commit()

    print(f"Migração concluída: {inseridos} inserido(s), {duplicados} duplicado(s), {invalidos} inválido(s).")

    # Só apaga o arquivo se nenhuma linha foi perdida, evitando perda de dados
    if invalidos:
        print("usuarios.txt NÃO foi removido porque há linhas inválidas. Corrija-as e rode novamente.")
        return 1

    os.remove(ARQUIVO_LEGADO)
    print("usuarios.txt removido.")
    return 0


if __name__ == "__main__":
    sys.exit(migrar())
