from comum import Falha, buscar, texto
from models import Voluntario, db


def registro(codigo):
    return buscar(db, Voluntario, codigo)


def listar():
    return [item.json() for item in db.session.scalars(db.select(Voluntario).order_by(Voluntario.id))]


def consultar(codigo):
    return registro(codigo).json()


def preencher(item, dados):
    item.nome = texto(dados, "nome")
    item.especialidade = texto(dados, "especialidade")
    db.session.add(item)
    db.session.commit()
    return item.json()


def criar(dados):
    return preencher(Voluntario(), dados)


def editar(codigo, dados):
    item = registro(codigo)
    if not item.ativo:
        raise Falha("Cadastro arquivado.", 409)
    return preencher(item, dados)


def excluir(codigo):
    registro(codigo).ativo = False
    db.session.commit()
