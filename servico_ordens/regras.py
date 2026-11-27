from comum import inteiro
from cadastros_helper import validar_cadastros
from comum import Falha, buscar, texto
from models import Ordem, db


def registro(codigo):
    return buscar(db, Ordem, codigo)


def listar():
    return [item.json() for item in db.session.scalars(db.select(Ordem).order_by(Ordem.id))]


def consultar(codigo):
    return registro(codigo).json()


def criar(dados):
    voluntario = inteiro(dados, "voluntario_id")
    objeto = inteiro(dados, "objeto_id")
    descricao = texto(dados, "descricao")
    validar_cadastros(voluntario, objeto)
    ordem = Ordem(voluntario_id=voluntario, objeto_id=objeto, descricao=descricao, status="aberta")
    db.session.add(ordem)
    db.session.commit()
    return ordem.json()


def atualizar_aberta(codigo, **campos):
    alteracao = db.update(Ordem).where(Ordem.id == codigo, Ordem.status == "aberta")
    resultado = db.session.execute(alteracao.values(**campos))
    if not resultado.rowcount:
        atual = registro(codigo)
        if campos.get("status") != atual.status:
            raise Falha(f"A ordem está {atual.status}.", 409)
    db.session.commit()
    return consultar(codigo)


def editar(codigo, dados):
    return atualizar_aberta(codigo, descricao=texto(dados, "descricao"))


def excluir(codigo):
    atualizar_aberta(codigo, status="cancelada")


def encerrar(codigo):
    return atualizar_aberta(codigo, status="encerrada")
