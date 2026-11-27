# IA Academy

Portal educativo desenvolvido em grupo com Python, Flask, SQLAlchemy, HTML e CSS. Possui cadastro, login, catálogo de cursos, área do aluno e formulário de contato.

## Execução local

1. Crie um ambiente virtual com python -m venv .venv e ative-o.
2. Instale as dependências com pip install -r requirements.txt.
3. Gere uma chave local com python -c "import secrets; print(secrets.token_hex(32))".
4. Configure SECRET_KEY no ambiente com o valor gerado. Não publique a chave.
5. Opcionalmente configure DATABASE_URL; na ausência, o projeto usa SQLite local.
6. Execute python seed_cursos.py para criar as tabelas e os cursos de exemplo.
7. Execute python main.py e abra o endereço informado no terminal.
8. Crie uma nova conta pelo cadastro do site.

O arquivo legado de usuários não é distribuído. A chave fixa foi removida desta cópia pública; SECRET_KEY é obrigatória. O script seed_usuarios.py fica disponível apenas para quem tiver seus próprios dados locais para migrar.

Os arquivos foram fornecidos para compor o portfólio escolar de Kauã Leônidas. A cópia original recebida foi preservada separadamente.
