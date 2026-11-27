from flask import Blueprint
from comum import corpo
import regras

api = Blueprint("voluntarios", __name__)


@api.get("/voluntarios")
def listar():
    return regras.listar()


@api.get("/voluntarios/<int:codigo>")
def consultar(codigo):
    return regras.consultar(codigo)


@api.post("/voluntarios")
def criar():
    return regras.criar(corpo()), 201


@api.put("/voluntarios/<int:codigo>")
def editar(codigo):
    return regras.editar(codigo, corpo())


@api.delete("/voluntarios/<int:codigo>")
def excluir(codigo):
    regras.excluir(codigo)
    return "", 204
