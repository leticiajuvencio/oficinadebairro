from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Objeto(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(240), nullable=False)
    defeito = db.Column(db.String(240), nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)

    def json(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "defeito": self.defeito,
            "ativo": self.ativo,
        }
