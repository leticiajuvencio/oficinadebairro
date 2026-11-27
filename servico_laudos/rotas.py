from flask import Blueprint
from comum import corpo
import regras

api = Blueprint("laudos", __name__)


@api.get("/laudos")
def listar():
    return regras.listar()


@api.get("/laudos/<int:codigo>")
def consultar(codigo):
    return regras.consultar(codigo)


@api.post("/laudos")
def criar():
    return regras.criar(corpo()), 201


@api.put("/laudos/<int:codigo>")
def editar(codigo):
    return regras.editar(codigo, corpo())


@api.delete("/laudos/<int:codigo>")
def excluir(codigo):
    regras.excluir(codigo)
    return "", 204


@api.put("/laudos/<int:codigo>/emissao")
def emitir(codigo):
    return regras.emitir(codigo)
