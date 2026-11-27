from comum import Falha, buscar, texto
from models import Objeto, db


def registro(codigo):
    return buscar(db, Objeto, codigo)


def listar():
    return [item.json() for item in db.session.scalars(db.select(Objeto).order_by(Objeto.id))]


def consultar(codigo):
    return registro(codigo).json()


def preencher(item, dados):
    item.nome = texto(dados, "nome")
    item.defeito = texto(dados, "defeito")
    db.session.add(item)
    db.session.commit()
    return item.json()


def criar(dados):
    return preencher(Objeto(), dados)


def editar(codigo, dados):
    item = registro(codigo)
    if not item.ativo:
        raise Falha("Cadastro arquivado.", 409)
    return preencher(item, dados)


def excluir(codigo):
    registro(codigo).ativo = False
    db.session.commit()
