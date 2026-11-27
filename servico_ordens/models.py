from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Ordem(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}
    id = db.Column(db.Integer, primary_key=True)
    voluntario_id = db.Column(db.Integer, nullable=False)
    objeto_id = db.Column(db.Integer, nullable=False)
    descricao = db.Column(db.String(240), nullable=False)
    status = db.Column(db.String(240), nullable=False)

    def json(self):
        return {
            "id": self.id,
            "voluntario_id": self.voluntario_id,
            "objeto_id": self.objeto_id,
            "descricao": self.descricao,
            "status": self.status,
        }
