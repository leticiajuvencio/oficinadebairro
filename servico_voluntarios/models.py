from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Voluntario(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(240), nullable=False)
    especialidade = db.Column(db.String(240), nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)

    def json(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "especialidade": self.especialidade,
            "ativo": self.ativo,
        }
