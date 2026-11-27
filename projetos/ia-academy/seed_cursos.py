"""
Script de seed: popula a tabela Course com os cursos iniciais da plataforma.
É idempotente: cursos cujo título já existe são ignorados.

Uso:
    python seed_cursos.py
"""
from decimal import Decimal

from main import app, db, Course

CURSOS_INICIAIS = [
    {
        "titulo": "Fundamentos de IA",
        "descricao": "Aprenda a base teórica e histórica da Inteligência Artificial, compreendendo os conceitos essenciais e impactos no mercado atual.",
        "nivel": "Iniciante",
        "carga_horaria": 20,
        "preco": Decimal("0.00"),
        "avaliacao": 4.9,
    },
    {
        "titulo": "Python para Machine Learning",
        "descricao": "Domine bibliotecas cruciais como Pandas, NumPy e Scikit-Learn para tratar dados e construir os seus primeiros modelos preditivos.",
        "nivel": "Intermediário",
        "carga_horaria": 45,
        "preco": Decimal("189.90"),
        "avaliacao": 4.8,
    },
    {
        "titulo": "Deep Learning & NLP",
        "descricao": "Construa redes neurais profundas avançadas e trabalhe com Processamento de Linguagem Natural usando arquiteturas Transformers.",
        "nivel": "Avançado",
        "carga_horaria": 60,
        "preco": Decimal("299.90"),
        "avaliacao": 5.0,
    },
]


def popular():
    inseridos = 0
    with app.app_context():
        db.create_all()
        for dados in CURSOS_INICIAIS:
            if Course.query.filter_by(titulo=dados["titulo"]).first():
                continue
            db.session.add(Course(**dados))
            inseridos += 1
        db.session.commit()
    print(f"Seed concluído: {inseridos} curso(s) inserido(s).")


if __name__ == "__main__":
    popular()
