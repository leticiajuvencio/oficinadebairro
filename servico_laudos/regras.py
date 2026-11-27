from sqlalchemy.exc import IntegrityError
from comum import inteiro
from ordens_helper import consultar_ordem, encerrar_ordem
from comum import Falha, buscar, texto
from models import Laudo, db


def registro(codigo):
    return buscar(db, Laudo, codigo)


def listar():
    return [item.json() for item in db.session.scalars(db.select(Laudo).order_by(Laudo.id))]


def consultar(codigo):
    return registro(codigo).json()


def criar(dados):
    ordem_id = inteiro(dados, "ordem_id")
    parecer = texto(dados, "parecer")
    if consultar_ordem(ordem_id)["status"] != "aberta":
        raise Falha("O laudo exige uma ordem aberta.", 409)
    laudo = Laudo(ordem_id=ordem_id, parecer=parecer, status="rascunho")
    db.session.add(laudo)
    try:
        db.session.commit()
    except IntegrityError as exc:
        raise Falha("Já existe um laudo para esta ordem.", 409) from exc
    return laudo.json()


def rascunho(codigo):
    return (Laudo.id == codigo) & (Laudo.status == "rascunho")


def salvar_rascunho(comando, codigo):
    if not db.session.execute(comando).rowcount:
        registro(codigo)
        raise Falha("Somente rascunhos podem ser alterados.", 409)
    db.session.commit()


def editar(codigo, dados):
    comando = db.update(Laudo).where(rascunho(codigo)).values(parecer=texto(dados, "parecer"))
    salvar_rascunho(comando, codigo)
    return consultar(codigo)


def excluir(codigo):
    salvar_rascunho(db.delete(Laudo).where(rascunho(codigo)), codigo)


def emitir(codigo):
    # O marcador persistente permite retomar uma chamada interrompida.
    db.session.execute(db.update(Laudo).where(rascunho(codigo)).values(status="pendente"))
    db.session.commit()
    laudo = registro(codigo)
    if laudo.status == "emitido":
        return laudo.json()
    ordem_id = laudo.ordem_id
    db.session.remove()
    pendente = (Laudo.id == codigo) & (Laudo.status == "pendente")
    try:
        encerrar_ordem(ordem_id)
    except Falha as exc:
        if exc.status in (404, 409):
            db.session.execute(db.update(Laudo).where(pendente).values(status="rascunho"))
            db.session.commit()
        else:
            raise Falha("Emissão pendente. Verifique Ordens e repita a emissão deste laudo.", 503) from exc
        raise
    db.session.execute(db.update(Laudo).where(pendente).values(status="emitido"))
    db.session.commit()
    return consultar(codigo)
