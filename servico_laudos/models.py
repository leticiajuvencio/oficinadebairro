from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Laudo(db.Model):
    __table_args__ = {"sqlite_autoincrement": True}
    id = db.Column(db.Integer, primary_key=True)
    ordem_id = db.Column(db.Integer, unique=True, nullable=False)
    parecer = db.Column(db.String(240), nullable=False)
    status = db.Column(db.String(240), nullable=False)

    def json(self):
        return {
            "id": self.id,
            "ordem_id": self.ordem_id,
            "parecer": self.parecer,
            "status": self.status,
        }
